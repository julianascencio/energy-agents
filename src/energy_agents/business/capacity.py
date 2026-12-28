"""Synthetic Spanish standalone-storage annual availability deduction audit."""

import argparse
import calendar
import json
import re
from copy import deepcopy
from decimal import ROUND_HALF_UP, Decimal, localcontext
from importlib.resources import files
from pathlib import Path

from ..orchestrator import AgentTask, run_orchestrator
from .bess import ROLE
from .tandem import digest


def data_file(name):
    return json.loads(files("energy_agents").joinpath(f"data/capacity/{name}.json").read_text())


def reference_case():
    return data_file("case")


def edi_context():
    """Return bounded capability metadata, without invoking an upstream predictor."""
    return data_file("edi_capabilities")


def number(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{1,9}(\.\d{1,3})?", value):
        raise ValueError("Require nonnegative finite decimal strings, at most three places")
    return Decimal(value)


def money(value):
    return str(value.quantize(Decimal(".01"), rounding=ROUND_HALF_UP))


def validate(c):
    if (c["version"], c["classification"], c["currency"], c["asset_type"], c["basis"]) != (
        "1.0", "synthetic", "EUR", "standalone_storage",
        "complete_annual_stress_hour_histogram_net_power_minus_declared_unavailability",
    ):
        raise ValueError("Require v1 synthetic standalone-storage annual stress histogram")
    if c["evidence"] != data_file("evidence") or c["actual_award_verified"] is not False:
        raise ValueError("Require pinned evidence and hypothetical award")
    if c["other_obligations_included"] is not False:
        raise ValueError("Only Article 27(a) is supported; other obligations excluded")
    year = c["year"]
    if type(year) is not int or not 2027 <= year <= 2099:
        raise ValueError("Require a full future service year 2027..2099")
    if not isinstance(c["case_id"], str) or not c["case_id"].strip():
        raise ValueError("Identify scenario")
    net, award = number(c["net_capacity_mw"]), number(c["awarded_firm_mw"])
    if not 0 < award <= net <= 10000:
        raise ValueError("Require 0 < awarded firm MW <= net MW <= 10000")
    for key in ("own_award_eur_per_firm_mw_year", "auction_mean_eur_per_firm_mw_year"):
        if not 0 < number(c[key]) <= 1000000:
            raise ValueError("Require explicit positive own and auction-mean prices <= 1m")
    for key in ("assumptions", "limitations"):
        if not isinstance(c[key], list) or not c[key] or not all(
            isinstance(v, str) and v.strip() for v in c[key]
        ):
            raise ValueError("Explicit assumptions and limitations required")
    rows = c["stress_bins"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 878:
        raise ValueError("Require nonempty bounded stress histogram")
    hours, ids = 0, set()
    for row in rows:
        ident = row["id"]
        if not isinstance(ident, str) or not ident.strip() or ident in ids:
            raise ValueError("Require unique nonempty bin IDs")
        ids.add(ident)
        if type(row["hours"]) is not int or not 1 <= row["hours"] <= 878:
            raise ValueError("Bin hours must be positive bounded whole hours")
        hours += row["hours"]
        unavailable = number(row["declared_unavailable_mw"])
        dispatched = number(row["dispatched_mw"])
        if not 0 <= dispatched <= net - unavailable <= net:
            raise ValueError("Require dispatch <= available net MW and valid unavailability")
    annual_hours = 8784 if calendar.isleap(year) else 8760
    if not Decimal(annual_hours) * Decimal(".05") <= hours <= Decimal(annual_hours) / 10:
        raise ValueError("Stress-hour total must be 5..10 percent of the calendar year")


def audit(c):
    """Apply Article 27(a), preserving its nonpositive payment-obligation sign.

    This is annual mean availability, not mean clipped hourly shortfall. No cap at
    each hour's awarded MW is inserted. Own award price sets gross remuneration;
    auction mean price sets this obligation. No other penalties or actual award.
    """
    validate(c)
    with localcontext() as ctx:
        ctx.prec = 40
        net, award = number(c["net_capacity_mw"]), number(c["awarded_firm_mw"])
        own = number(c["own_award_eur_per_firm_mw_year"])
        mean = number(c["auction_mean_eur_per_firm_mw_year"])
        hours = sum(r["hours"] for r in c["stress_bins"])
        available_sum = sum((net - number(r["declared_unavailable_mw"])) * r["hours"]
                            for r in c["stress_bins"])
        dispatched_sum = sum(number(r["dispatched_mw"]) * r["hours"]
                             for r in c["stress_bins"])
        available, dispatched = available_sum / hours, dispatched_sum / hours
        delta = min(Decimal(0), available - award)
        obligation = delta * mean * Decimal("1.2")
        incorrect_dispatch = min(Decimal(0), dispatched - award) * mean * Decimal("1.2")
        incorrect_hourly = sum(
            min(Decimal(0), net - number(r["declared_unavailable_mw"]) - award) * r["hours"]
            for r in c["stress_bins"]
        ) / hours * mean * Decimal("1.2")
        gross = award * own
        return {
            "input_sha256": digest(c), "classification": "modelled_synthetic",
            "year": c["year"], "currency": "EUR", "stress_hours": hours,
            "mean_available_mw": str(available), "mean_dispatched_mw": str(dispatched),
            "signed_shortfall_mw": str(delta),
            "monthly_gross_eur": money(gross / 12), "annual_gross_eur": money(gross),
            "signed_availability_obligation_eur": money(obligation),
            "availability_deduction_eur": money(-obligation),
            "gross_less_availability_only_eur": money(gross + obligation),
            "incorrect_dispatch_deduction_eur": money(-incorrect_dispatch),
            "dispatch_overstatement_eur": money(obligation - incorrect_dispatch),
            "incorrect_hourly_clipping_deduction_eur": money(-incorrect_hourly),
            "hourly_clipping_overstatement_eur": money(obligation - incorrect_hourly),
            "price_basis": "own award for gross; auction mean for Article 27(a)",
            "scope": "Full-year Article 27(a) availability only; not total settlement, profit or cash forecast",
            "rounding": "Decimal; half-up cents only at display; no intermediate monetary rounding",
            "actual_award_verified": False, "settlement_approved": False,
            "external_action_authorized": False, "human_review_required": True,
            "realised_benefit_eur": None, "assumptions": list(c["assumptions"]),
            "limitations": list(c["limitations"]),
            "llm": {"executed": False, "tokens": None, "cost": None, "latency_seconds": None},
        }


def verify_handoff(c, report):
    if report != audit(c):
        raise ValueError("Stale or altered handoff")
    return {"success": True, "report": report}


def run_workflow(c, planner=None):
    frozen = deepcopy(c)

    def evidence(ctx):
        validate(ctx["payload"]["case"])
        return {"success": True, "case": ctx["payload"]["case"]}

    def finance(ctx):
        case = ctx["upstream"]["evidence"]["case"]
        if case != frozen:
            raise ValueError("Evidence handoff changed")
        return {"success": True, "report": audit(case)}

    def check(ctx):
        return verify_handoff(frozen, ctx["upstream"]["finance"]["report"])

    return run_orchestrator(
        [AgentTask("evidence", "evidence_contract", payload={"case": frozen}),
         AgentTask("finance", ROLE.id, dependencies=("evidence",)),
         AgentTask("check", "arithmetic_check", dependencies=("finance",))],
        {"evidence_contract": evidence, ROLE.id: finance, "arithmetic_check": check},
        planner, max_calls=5,
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=Path)
    parser.add_argument("--output", type=Path, default=Path("outputs/capacity"))
    args = parser.parse_args(argv)
    args.output.mkdir(parents=True, exist_ok=True)
    for name in ("inputs", "report", "workflow", "skill", "edi_capabilities"):
        (args.output / f"{name}.json").unlink(missing_ok=True)
    c = json.loads(args.case.read_text()) if args.case else reference_case()
    run = run_workflow(c)
    (args.output / "workflow.json").write_text(json.dumps(run, indent=2) + "\n")
    if not run["success"]:
        raise SystemExit("Validation failed; inspect workflow.json")
    report = run["results"]["check"]["report"]
    for name, value in (("inputs", c), ("report", report), ("skill", data_file("skill")),
                        ("edi_capabilities", edi_context())):
        (args.output / f"{name}.json").write_text(json.dumps(value, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
