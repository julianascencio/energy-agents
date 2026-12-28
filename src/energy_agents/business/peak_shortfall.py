"""Offline SECI peak-shortfall audit; no settlement approval or dispatch."""

import argparse
import json
from copy import deepcopy
from decimal import Decimal, InvalidOperation
from importlib.resources import files
from pathlib import Path

from ..orchestrator import AgentTask, run_orchestrator
from .bess import ROLE
from .tandem import digest


def data_file(name):
    return json.loads(
        files("energy_agents").joinpath(f"data/peak_shortfall/{name}.json").read_text()
    )


def reference_case():
    return data_file("case")


def edi_context():
    return data_file("edi_capabilities")


def quantity(value):
    if not isinstance(value, str) or len(value) > 24:
        raise ValueError("Use bounded decimal strings for MWh and INR")
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("Invalid decimal") from exc
    if not number.is_finite() or not 0 <= number <= 1000000000:
        raise ValueError("Quantity outside supported finite range")
    if number.as_tuple().exponent < -3:
        raise ValueError("At most three decimal places")
    return number


def validate(c):
    if c["classification"] == "published_illustration" and c != reference_case():
        raise ValueError("Modified illustrations must be labelled synthetic")
    if c["version"] != "1.1" or c["currency"] != "INR":
        raise ValueError("Require version 1.1 and INR")
    if c["classification"] not in {"published_illustration", "synthetic"}:
        raise ValueError("Live settlement not supported")
    if c["evidence"] != data_file("evidence") or c["settlement_verified"] is not False:
        raise ValueError("Require pinned evidence and unverified settlement")
    if not c["case_id"] or not c["horizon"]:
        raise ValueError("Identify case and horizon")
    if quantity(c["tariff_inr_kwh"]) <= 0:
        raise ValueError("Positive tariff required")
    if c.get("relief_basis") != "assume_no_relief_for_illustration":
        raise ValueError("Relief claims or unresolved applicability require human review")
    rows = c["months"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 1200:
        raise ValueError("Require monthly buyer rows")
    seen = set()
    for r in rows:
        key = (r["buyer"], r["month"])
        if any(not isinstance(k, str) or not k.strip() for k in key) or key in seen:
            raise ValueError("Unique nonempty buyer/month required")
        seen.add(key)
        if r["basis"] != "supplied_peak_energy_not_generation":
            raise ValueError("Require peak delivery basis")
        if quantity(r["required_mwh"]) <= 0:
            raise ValueError("Positive monthly requirement required")
        quantity(r["supplied_mwh"])


def audit(c):
    validate(c)
    tariff = quantity(c["tariff_inr_kwh"])
    rows, totals = [], {}
    for r in c["months"]:
        required, supplied = quantity(r["required_mwh"]), quantity(r["supplied_mwh"])
        short = max(Decimal(0), Decimal(".9") * required - supplied)
        rows.append(
            {
                "buyer": r["buyer"],
                "month": r["month"],
                "chargeable_mwh": str(short),
                "penalty_inr": str(short * 1000 * tariff * Decimal("1.5")),
            }
        )
        a, b = totals.get(r["buyer"], (Decimal(0), Decimal(0)))
        totals[r["buyer"]] = (a + required, b + supplied)
    exact = sum((Decimal(r["penalty_inr"]) for r in rows), Decimal(0))
    pooled = sum((max(Decimal(0), Decimal(".9") * a - b) for a, b in totals.values()), Decimal(0))
    pooled *= 1000 * tariff * Decimal("1.5")
    return {
        "input_sha256": digest(c),
        "classification": c["classification"],
        "currency": "INR",
        "horizon": c["horizon"],
        "rows": rows,
        "penalty_inr": str(exact),
        "incorrect_period_pooling_inr": str(pooled),
        "pooling_understatement_inr": str(exact - pooled),
        "relief_basis": c["relief_basis"],
        "liability_determined": False,
        "settlement_verified": False,
        "dispatch_authorized": False,
        "llm_executed": False,
        "llm_tokens": None,
        "llm_cost": None,
        "llm_latency_seconds": None,
        "limitations": [
            "Illustrative arithmetic before any contractual relief; not determined liability.",
            "PPA 4.4.4 relief and article 11 eligibility/notice are not adjudicated.",
            "No hourly schedule, metering, exclusions, tax or other penalties verified.",
            "Tariff is an assumption, not an auction award.",
            "Recomputation is not independent review.",
        ],
    }


def verify_handoff(c, report):
    if report != audit(c):
        raise ValueError("Stale or altered finance handoff")
    return {"success": True, "report": report}


def run_workflow(c, planner=None):
    frozen = deepcopy(c)

    def evidence(ctx):
        validate(ctx["payload"]["case"])
        return {"success": True, "case": ctx["payload"]["case"]}

    def finance(ctx):
        case = ctx["upstream"]["evidence"]["case"]
        if case != frozen:
            raise ValueError("Changed evidence handoff")
        return {"success": True, "report": audit(case)}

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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=Path)
    parser.add_argument("--output", type=Path, default=Path("outputs/peak_shortfall"))
    args = parser.parse_args(argv)
    c = json.loads(args.case.read_text()) if args.case else reference_case()
    run = run_workflow(c)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, value in [("inputs", c), ("workflow", run), ("edi_capabilities", edi_context())]:
        (args.output / f"{name}.json").write_text(json.dumps(value, indent=2) + "\n")
    if not run["success"]:
        raise SystemExit("Validation failed; inspect workflow.json")
    print(json.dumps(run["results"]["check"]["report"], indent=2))


if __name__ == "__main__":
    main()
