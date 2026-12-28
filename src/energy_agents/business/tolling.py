"""Synthetic partial BESS day-ahead swap screening; no trading or settlement approval."""

import argparse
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
    return json.loads(files("energy_agents").joinpath(f"data/tolling/{name}.json").read_text())


def reference_case():
    return data_file("case")


def edi_context():
    """Bounded metadata adapter: inspection only, no EDI financial model execution."""
    return data_file("edi_capabilities")


def number(value, *, signed=False):
    if not isinstance(value, str) or not re.fullmatch(r"-?\d{1,10}(\.\d{1,3})?", value):
        raise ValueError("Require plain finite decimal strings with at most three places")
    n = Decimal(value)
    if not (-1000000000 if signed else 0) <= n <= 1000000000:
        raise ValueError("Number outside supported range")
    return n


def money(value):
    return str(value.quantize(Decimal(".01"), rounding=ROUND_HALF_UP))


def validate(c):
    if (c["version"], c["classification"], c["currency"], c["cash_basis"]) != (
        "1.0", "synthetic", "EUR", "nominal_undiscounted_before_tax_and_debt"
    ):
        raise ValueError("Require v1 synthetic nominal EUR scenario")
    if c["source"] != data_file("source") or c["actual_contract_verified"] is not False:
        raise ValueError("Require pinned announcement and unverified actual contract")
    if c["settlement_basis"] != "explicit_whole_asset_net_da_reference_scaled_by_mw_share":
        raise ValueError("Reference must be whole-asset net day-ahead contribution")
    if c["other_revenue_rights"] != "assumed_retained_excluding_da":
        raise ValueError("Explicit non-overlapping retained revenue assumption required")
    if not isinstance(c["case_id"], str) or not c["case_id"].strip():
        raise ValueError("Identify scenario")
    power, contracted = number(c["asset_mw"]), number(c["contracted_mw"])
    if not 0 < contracted <= power <= 10000:
        raise ValueError("Require positive contracted MW no greater than asset MW")
    number(c["fixed_eur_per_mw_month"])
    for key in ("assumptions", "limitations"):
        if not isinstance(c[key], list) or not c[key] or not all(
            isinstance(v, str) and v.strip() for v in c[key]
        ):
            raise ValueError("Explicit assumptions and limitations required")
    rows = c["months"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 84:
        raise ValueError("Require 1..84 contiguous full months")
    previous = None
    for r in rows:
        month = r["month"]
        if not isinstance(month, str) or not re.fullmatch(r"20\d\d-(0[1-9]|1[0-2])", month):
            raise ValueError("Month must be YYYY-MM in 2000..2099")
        index = int(month[:4]) * 12 + int(month[5:])
        if previous is not None and index != previous + 1:
            raise ValueError("Months must be ordered, contiguous and unique")
        previous = index
        if number(r["fixed_payment_factor"]) > 1:
            raise ValueError("Payment factor must be 0..1; not inferred availability")
        for key in ("actual_net_da_eur", "reference_net_da_eur", "retained_other_net_eur"):
            number(r[key], signed=True)
        for key in ("operating_cost_eur", "contract_deduction_eur", "incremental_cost_eur"):
            number(r[key])


def audit(c):
    """Reconcile a stipulated swap, with positive reference paid by the asset owner.

    Reference is an explicit scenario, not inferred contract wording. Both day-ahead
    amounts are net of charging purchases and market fees. Costs below exclude
    those purchases/fees and any costs already netted in other contribution.
    Full precision is retained until presentation; totals round only once.
    """
    validate(c)
    with localcontext() as ctx:
        ctx.prec = 40
        power, contracted = number(c["asset_mw"]), number(c["contracted_mw"])
        share = contracted / power
        rate = number(c["fixed_eur_per_mw_month"])
        rows, totals = [], {}
        exposure = Decimal(0)
        for r in c["months"]:
            actual, reference, other = (number(r[k], signed=True) for k in (
                "actual_net_da_eur", "reference_net_da_eur", "retained_other_net_eur"
            ))
            cost, deduction, extra = (number(r[k]) for k in (
                "operating_cost_eur", "contract_deduction_eur", "incremental_cost_eur"
            ))
            weighted_mw = contracted * number(r["fixed_payment_factor"])
            exposure += weighted_mw
            fixed = weighted_mw * rate
            reference_leg = share * reference
            swap = fixed - reference_leg - deduction
            baseline = actual + other - cost
            screened = baseline + swap - extra
            uncontracted = (1 - share) * actual
            basis = share * (actual - reference)
            naive = baseline + fixed - deduction - extra
            full_hedge = fixed + other - cost - deduction - extra
            values = {
                "fixed_payment_eur": fixed,
                "reference_leg_eur": reference_leg,
                "contract_deduction_eur": deduction,
                "incremental_cost_eur": extra,
                "net_swap_eur": swap,
                "merchant_margin_eur": baseline,
                "screened_margin_eur": screened,
                "change_vs_merchant_eur": screened - baseline,
                "uncontracted_da_eur": uncontracted,
                "contracted_basis_eur": basis,
                "naive_add_fixed_margin_eur": naive,
                "naive_minus_screened_eur": naive - screened,
                "incorrect_full_hedge_margin_eur": full_hedge,
                "full_hedge_minus_screened_eur": full_hedge - screened,
            }
            for k, v in values.items():
                totals[k] = totals.get(k, Decimal(0)) + v
            rows.append({"month": r["month"], **{k: money(v) for k, v in values.items()}})
        threshold = (totals["reference_leg_eur"] + totals["contract_deduction_eur"]
                     + totals["incremental_cost_eur"])
        break_even = threshold / exposure if exposure else None
        return {
            "input_sha256": digest(c), "classification": "modelled_synthetic",
            "currency": "EUR", "cash_basis": c["cash_basis"],
            "start_month": c["months"][0]["month"], "end_month": c["months"][-1]["month"],
            "contracted_fraction": str(share), "payment_weighted_mw_months": str(exposure),
            "rows": rows, "totals": {k: money(v) for k, v in totals.items()},
            "algebraic_break_even_fixed_eur_per_mw_month":
                None if break_even is None else str(break_even.quantize(Decimal(".0001"))),
            "break_even_scope": "Equal aggregate margin to merchant baseline, holding all other inputs fixed; no probability or recommendation",
            "rounding": "Decimal, half-up cents at display; aggregate totals round once",
            "actual_contract_verified": False, "settlement_approved": False,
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
    parser.add_argument("--output", type=Path, default=Path("outputs/tolling"))
    args = parser.parse_args(argv)
    args.output.mkdir(parents=True, exist_ok=True)
    # Remove stale successful outputs even when JSON parsing or validation fails.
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
    print(json.dumps({"totals": report["totals"], "scripted_parity": report == audit(c)}, indent=2))


if __name__ == "__main__":
    main()
