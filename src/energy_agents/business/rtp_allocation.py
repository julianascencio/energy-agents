"""Synthetic monthly RTP fuel-credit reconciliation, never a tariff or journal poster."""

import argparse
import json
import re
from copy import deepcopy
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation, localcontext
from importlib.resources import files
from pathlib import Path

from ..orchestrator import AgentTask, run_orchestrator
from .bess import ROLE
from .tandem import digest

ACTUAL_CATEGORIES = {
    "existing_ft", "existing_storage", "gas_resale_gain_loss", "coal_quality",
    "rail_leases", "rail_shortfall", "ppa_startup", "renewables_expenses", "overhead_labor",
}
PROJECTED_CATEGORIES = {"new_ft", "new_storage"}


def data_file(name):
    return json.loads(files("energy_agents").joinpath(f"data/rtp_allocation/{name}.json").read_text())


def reference_case():
    return data_file("case")


def edi_context():
    """Return inspected capability metadata; no EDI financial method is executed."""
    return data_file("edi_capabilities")


def number(value, *, signed=False):
    if not isinstance(value, str) or not re.fullmatch(r"-?\d{1,10}(?:\.\d{1,3})?", value):
        raise ValueError("Require bounded decimal strings, at most three decimal places")
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("Invalid decimal") from exc
    if abs(result) > 1000000000 or (result < 0 and not signed):
        raise ValueError("Quantity outside supported range")
    return result


def money(value):
    return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def booked_money(value, *, signed=False):
    result = number(value, signed=signed)
    if result != result.quantize(Decimal("0.01")):
        raise ValueError("Booked amounts and fees must be whole cents")
    return result


def validate(c):
    if c["version"] != "1.0" or c["currency"] != "USD" or c["classification"] != "synthetic":
        raise ValueError("Only synthetic USD v1 scenarios are supported")
    if c["evidence"] != data_file("evidence") or c["final_order_verified"] is not False:
        raise ValueError("Preserve evidence snapshot and unverified final-order status")
    if c["scope"] != "listed_fixed_costs_only" or c["action"] != "advisory_audit":
        raise ValueError("No complete tariff calculation or external action is supported")
    if c["denominator_basis"] != "assumed_total_eligible_mwh_including_rtp":
        raise ValueError("Explicit synthetic denominator convention required")
    if not isinstance(c["case_id"], str) or not c["case_id"].strip():
        raise ValueError("Identify the case")
    booked_money(c["assumed_review_fee_usd"])
    months = c["months"]
    if not isinstance(months, list) or not 1 <= len(months) <= 36:
        raise ValueError("Require 1..36 monthly ledgers")
    seen = set()
    for row in months:
        month = row["month"]
        if not isinstance(month, str) or not re.fullmatch(r"20\d\d-(0[1-9]|1[0-2])", month):
            raise ValueError("Use ISO year-month")
        if month in seen or month < "2027-01":
            raise ValueError("Unique scenario months from January 2027 required")
        seen.add(month)
        for basis in ("actual", "projected"):
            load = row[basis]
            total, rtp = number(load["total_eligible_mwh"]), number(load["rtp_mwh"])
            if total <= 0 or rtp > total:
                raise ValueError("Positive total load must include RTP load")
        booked_money(row["previously_booked_incremental_credit_usd"], signed=True)
        costs = row["costs"]
        if not isinstance(costs, list) or not 1 <= len(costs) <= 11:
            raise ValueError("Require supported, nonduplicated cost categories")
        categories = set()
        for cost in costs:
            category = cost["category"]
            if category not in ACTUAL_CATEGORIES | PROJECTED_CATEGORIES or category in categories:
                raise ValueError("Unknown or duplicate category; review classification explicitly")
            categories.add(category)
            number(cost["incurred_usd"], signed=category == "gas_resale_gain_loss")


def audit(c):
    """Incremental fixed-cost credit only; assumes numerator/denominator definitions."""
    validate(c)
    rows = []
    with localcontext() as context:
        context.prec = 40
        for row in sorted(c["months"], key=lambda x: x["month"]):
            shares = {
                k: number(row[k]["rtp_mwh"]) / number(row[k]["total_eligible_mwh"])
                for k in ("actual", "projected")
            }
            details = []
            for cost in row["costs"]:
                basis = "projected" if cost["category"] in PROJECTED_CATEGORIES else "actual"
                incurred = number(cost["incurred_usd"], signed=True)
                details.append({
                    "category": cost["category"], "load_basis": basis,
                    "credit_usd": money(incurred * shares[basis]),
                    "all_actual_comparator_usd": money(incurred * shares["actual"]),
                })
            credit = sum((Decimal(x["credit_usd"]) for x in details), Decimal(0))
            comparator = sum((Decimal(x["all_actual_comparator_usd"]) for x in details), Decimal(0))
            booked = number(row["previously_booked_incremental_credit_usd"], signed=True)
            rows.append({
                "month": row["month"], "categories": details,
                "incremental_fuel_credit_usd": money(credit),
                "all_actual_comparator_usd": money(comparator),
                "signed_allocation_difference_usd": money(credit - comparator),
                "previously_booked_incremental_credit_usd": money(booked),
                "true_up_usd": money(credit - booked),
                "base_revenue_change_usd": money(-credit),
                "modelled_regulatory_balance_change_usd": money(credit),
            })
        fields = (
            "incremental_fuel_credit_usd", "all_actual_comparator_usd",
            "signed_allocation_difference_usd", "previously_booked_incremental_credit_usd",
            "true_up_usd", "base_revenue_change_usd", "modelled_regulatory_balance_change_usd",
        )
        totals = {k: money(sum((Decimal(r[k]) for r in rows), Decimal(0))) for k in fields}
    return {
        "input_sha256": digest(c), "classification": "synthetic", "currency": "USD",
        "months": rows, "totals": totals, "assumed_review_fee_usd": c["assumed_review_fee_usd"],
        "unmodified_fixed_cost_credit_usd": "0.00",
        "customer_bill_savings_usd": None, "commercial_roi": None,
        "final_order_verified": False, "journal_posting_authorized": False,
        "llm_executed": False, "llm_tokens": None, "llm_cost_usd": None,
        "llm_latency_seconds": None,
        "limitations": data_file("evidence")["limitations"],
    }


def verify_handoff(c, report):
    if report != audit(c):
        raise ValueError("Stale or altered handoff")
    return {"success": True, "report": report}


def run_workflow(c, planner=None):
    frozen = deepcopy(c)

    def evidence(ctx):
        case = ctx["payload"]["case"]
        validate(case)
        return {"success": True, "case": case, "input_sha256": digest(case)}

    def finance(ctx):
        upstream = ctx["upstream"]["evidence"]
        if upstream["case"] != frozen or upstream["input_sha256"] != digest(frozen):
            raise ValueError("Changed evidence handoff")
        return {"success": True, "report": audit(upstream["case"])}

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
    parser.add_argument("--output", type=Path, default=Path("outputs/rtp_allocation"))
    args = parser.parse_args(argv)
    c = json.loads(args.case.read_text()) if args.case else reference_case()
    workflow = run_workflow(c)
    args.output.mkdir(parents=True, exist_ok=True)
    artifacts = {"inputs": c, "workflow": workflow, "skill": data_file("skill"),
                 "edi_capabilities": edi_context()}
    if workflow["success"]:
        artifacts["report"] = workflow["results"]["check"]["report"]
    elif (args.output / "report.json").exists():
        (args.output / "report.json").unlink()  # Never leave a stale success beside a failed run.
    for name, value in artifacts.items():
        (args.output / f"{name}.json").write_text(json.dumps(value, indent=2) + "\n")
    if not workflow["success"]:
        raise SystemExit("Validation failed; inspect workflow.json")
    print(json.dumps(artifacts["report"]["totals"], indent=2))


if __name__ == "__main__":
    main()
