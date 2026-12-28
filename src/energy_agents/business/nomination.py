"""Synthetic advance-nomination exposure review; never a settlement instruction."""

import argparse
import json
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from importlib.resources import files
from pathlib import Path
from zoneinfo import ZoneInfo

from ..orchestrator import AgentTask, run_orchestrator
from .bess import ROLE
from .tandem import digest
from .vppa import reconcile_vppa
from .vppa import reference_case as vppa_case

ZONE = ZoneInfo("Europe/Podgorica")


def data_file(name):
    return json.loads(files("energy_agents").joinpath(f"data/nomination/{name}.json").read_text())


def quantity(value, signed=False):
    if not isinstance(value, str) or not 1 <= len(value) <= 24:
        raise ValueError("Require bounded decimal strings")
    try:
        x = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("Invalid decimal") from exc
    if not x.is_finite() or not (-10000 if signed else 0) <= x <= 10000:
        raise ValueError("Value outside supported finite range")
    if x.as_tuple().exponent < -3:
        raise ValueError("At most three decimal places")
    return x


def instant(value):
    if not isinstance(value, str):
        raise ValueError("Require canonical UTC timestamp")
    t = datetime.fromisoformat(value)
    if t.tzinfo is None or t.utcoffset() != timedelta(0) or t.isoformat() != value:
        raise ValueError("Require canonical UTC timestamp with +00:00")
    return t


def deadline(start):
    """Conservative screen: local delivery-day midnight minus 15 calendar days."""
    return (
        start.astimezone(ZONE).replace(hour=0, minute=0, second=0, microsecond=0)
        - timedelta(days=15)
    ).astimezone(timezone.utc)


def reference_case():
    c = data_file("case")
    start = datetime(2033, 1, 1, tzinfo=ZONE).astimezone(timezone.utc)
    c["intervals"] = []
    # Four invented six-hour blocks repeated for 31 days; no forecast skill claim.
    for i in range(744):
        t = start + timedelta(hours=i)
        block = (i % 24) // 6
        market = ["50", "140", "110", "60"][block]
        cutoff = deadline(t)
        c["intervals"].append(
            {
                "start_utc": t.isoformat(),
                "forecast_at": (cutoff - timedelta(hours=1)).isoformat(),
                "nominated_at": cutoff.isoformat(),
                "forecast_market_eur_mwh": ["55", "130", "100", "100"][block],
                "forecast_load_mwh": "90",
                "nominated_mwh": ["0", "90", "90", "90"][block],
                "load_mwh": ["80", "100", "60", "80"][block],
                "market_all_in_eur_mwh": market,
                "wholesale_eur_mwh": str(Decimal(market) - 5),
                "other_supply_cost_eur_mwh": "5",
            }
        )
    return c


def validate(c):
    keys = set(data_file("case")) | {"intervals"}
    if not isinstance(c, dict) or set(c) != keys:
        raise ValueError("Unknown or missing case field")
    for k in ("version", "classification", "currency", "scope", "evidence", "permissions"):
        if c[k] != data_file("case")[k]:
            raise ValueError(f"Require pinned {k}; synthetic advisory use only")
    if any(v is not False for v in c["permissions"].values()):
        raise ValueError("Every action permission must be the boolean false")
    capacity = quantity(c["capacity_mw"])
    if not 0 < capacity <= 100:
        raise ValueError("Single phase: capacity in (0,100] MW")
    quantity(c["fixed_all_in_eur_mwh"], True)
    quantity(c["review_cost_eur"])
    rows = c["intervals"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 8784:
        raise ValueError("Require 1..8784 hourly rows")
    row_keys = {
        "start_utc",
        "forecast_at",
        "nominated_at",
        "forecast_market_eur_mwh",
        "forecast_load_mwh",
        "nominated_mwh",
        "load_mwh",
        "market_all_in_eur_mwh",
        "wholesale_eur_mwh",
        "other_supply_cost_eur_mwh",
    }
    previous = None
    for r in rows:
        if not isinstance(r, dict) or set(r) != row_keys:
            raise ValueError("Unknown or missing interval field")
        t = instant(r["start_utc"])
        if (
            t.minute
            or t.second
            or t.microsecond
            or (previous and t != previous + timedelta(hours=1))
        ):
            raise ValueError("Require contiguous unique full hours")
        if not 2033 <= t.astimezone(ZONE).year <= 2037:
            raise ValueError("Only pre-2038 fixed-price period supported")
        if not instant(r["forecast_at"]) <= instant(r["nominated_at"]) <= deadline(t):
            raise ValueError("Late nomination or look-ahead forecast")
        previous = t
        for k in ("forecast_load_mwh", "nominated_mwh", "load_mwh"):
            if quantity(r[k]) > capacity:
                raise ValueError("Hourly MWh exceeds MW times one hour")
        for k in ("forecast_market_eur_mwh", "market_all_in_eur_mwh", "wholesale_eur_mwh"):
            quantity(r[k], True)
        quantity(r["other_supply_cost_eur_mwh"])
    if sum(quantity(r["load_mwh"]) for r in rows) <= 0:
        raise ValueError("Positive delivered load required")


def audit(c):
    validate(c)
    k = quantity(c["fixed_all_in_eur_mwh"], True)
    rows = []
    for r in c["intervals"]:
        n, load = quantity(r["nominated_mwh"]), quantity(r["load_mwh"])
        m = quantity(r["market_all_in_eur_mwh"], True)
        cost = load * (
            quantity(r["wholesale_eur_mwh"], True) + quantity(r["other_supply_cost_eur_mwh"])
        )
        deviation = load - n
        bill = n * k + deviation * m
        rows.append(
            {
                "start_utc": r["start_utc"],
                "nominated_mwh": str(n),
                "load_mwh": str(load),
                "signed_deviation_mwh": str(deviation),
                "deviation_settlement_eur": str(deviation * m),
                "revenue_eur": str(bill),
                "supply_cost_eur": str(cost),
                "contribution_eur": str(bill - cost),
                "fixed_load_baseline_contribution_eur": str(load * k - cost),
                "clipped_deviation_error_eur": str((max(Decimal(0), deviation) - deviation) * m),
                "all_market_contribution_eur": str(load * m - cost),
                "hindsight_load_only_contribution_eur": str(load * min(k, m) - cost),
            }
        )

    def total(key):
        return sum((Decimal(r[key]) for r in rows), Decimal(0))

    contribution = total("contribution_eur")
    baseline = total("fixed_load_baseline_contribution_eur")
    fee = quantity(c["review_cost_eur"])
    delivered = total("load_mwh")
    return {
        "input_sha256": digest(c),
        "classification": "synthetic_scenario_not_actual_losses",
        "currency": "EUR",
        "hours": len(rows),
        "rows": rows,
        "load_mwh": str(delivered),
        "revenue_eur": str(total("revenue_eur")),
        "supply_cost_eur": str(total("supply_cost_eur")),
        "contribution_eur": str(contribution),
        "fixed_load_baseline_contribution_eur": str(baseline),
        "baseline_overstatement_eur": str(baseline - contribution),
        "clipped_deviation_error_eur": str(total("clipped_deviation_error_eur")),
        "all_market_contribution_eur": str(total("all_market_contribution_eur")),
        "hindsight_load_only_contribution_eur": str(total("hindsight_load_only_contribution_eur")),
        "hindsight_comparator_is_feasible_strategy": False,
        "review_cost_eur": str(fee),
        "after_review_contribution_eur": str(contribution - fee),
        "conditional_zero_contribution_premium_eur_mwh": str(
            max(Decimal(0), fee - contribution) / delivered
        ),
        "permissions": deepcopy(c["permissions"]),
        "legal_status_verified": False,
        "llm": {"executed": False, "tokens": None, "cost": None, "latency_seconds": None},
    }


def vppa_crosscheck(c):
    """Reuse existing cash reconciliation as algebra only, not a physical VPPA claim."""
    validate(c)
    if not any(quantity(r["nominated_mwh"]) > 0 for r in c["intervals"]):
        return {"executed": False, "reason": "VPPA API requires positive contracted energy"}
    v = vppa_case()
    v.update(
        strike_eur_mwh=float(c["fixed_all_in_eur_mwh"]),
        fee_eur_mwh=0,
        budget_eur=0,
        mixes={"nomination_algebra": 1},
    )
    v["intervals"] = [
        {
            "start_utc": r["start_utc"],
            "hours": 1,
            "load_mwh": float(r["load_mwh"]),
            "solar_mwh": float(r["nominated_mwh"]),
            "wind_mwh": float(r["nominated_mwh"]),
            "load_price_eur_mwh": float(r["market_all_in_eur_mwh"]),
            "reference_price_eur_mwh": float(r["market_all_in_eur_mwh"]),
        }
        for r in c["intervals"]
    ]
    result = reconcile_vppa(v)["alternatives"]["nomination_algebra"]["net_cost_eur"]
    if abs(Decimal(str(result)) - Decimal(audit(c)["revenue_eur"])) > Decimal("0.01"):
        raise ValueError("VPPA algebra cross-check mismatch")
    return {"executed": True, "revenue_eur": result, "scope": "algebra_only_not_independent_review"}


def verify_handoff(c, report):
    if report != audit(c):
        raise ValueError("Changed or stale finance handoff")
    return {"success": True, "report": report, "crosscheck": vppa_crosscheck(c)}


def run_workflow(c, planner=None):
    frozen = deepcopy(c)

    def evidence(ctx):
        supplied = ctx["payload"]["case"]
        validate(supplied)
        return {"success": True, "case": supplied}

    def finance(ctx):
        supplied = ctx["upstream"]["evidence"]["case"]
        if supplied != frozen:
            raise ValueError("Changed evidence handoff")
        return {"success": True, "report": audit(supplied)}

    def check(ctx):
        return verify_handoff(frozen, ctx["upstream"]["finance"]["report"])

    return run_orchestrator(
        [
            AgentTask("evidence", "evidence_contract", payload={"case": frozen}),
            AgentTask("finance", ROLE.id, dependencies=("evidence",)),
            AgentTask("check", "arithmetic_check", dependencies=("finance",)),
        ],
        {"evidence_contract": evidence, ROLE.id: finance, "arithmetic_check": check},
        planner,
        max_calls=5,
    )


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--case", type=Path)
    p.add_argument("--output", type=Path, default=Path("outputs/nomination"))
    args = p.parse_args(argv)
    c = json.loads(args.case.read_text()) if args.case else reference_case()
    run = run_workflow(c)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, value in [
        ("inputs", c),
        ("workflow", run),
        ("edi_capabilities", data_file("edi_capabilities")),
    ]:
        (args.output / f"{name}.json").write_text(json.dumps(value, indent=2) + "\n")
    if not run["success"]:
        # Replace any prior successful report so a reused directory cannot expose stale totals.
        (args.output / "report.json").write_text(
            json.dumps({"success": False, "error": "Validation failed; inspect workflow.json"}) + "\n"
        )
        raise SystemExit("Validation failed; inspect workflow.json")
    report = run["results"]["check"]["report"]
    (args.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
