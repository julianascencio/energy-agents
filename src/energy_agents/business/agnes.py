"""AgNes standalone-storage evidence triage and financing-fee allowance.

Synthetic advisory scenarios only. No exemption, investment or dispatch approval.
"""

import argparse
import json
from copy import deepcopy
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from importlib.resources import files
from pathlib import Path

from ..orchestrator import AgentTask, run_orchestrator
from .bess import ROLE
from .tandem import digest


def data_file(name):
    return json.loads(files("energy_agents").joinpath(f"data/agnes/{name}.json").read_text())


def reference_case():
    return data_file("case")


def edi_context():
    return data_file("edi_capabilities")


def quantity(value):
    if not isinstance(value, str) or len(value) > 24:
        raise ValueError("Use bounded decimal strings")
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("Invalid decimal") from exc
    if not number.is_finite() or not 0 <= number <= 1000000000:
        raise ValueError("Quantity outside finite supported range")
    if number.as_tuple().exponent < -6:
        raise ValueError("At most six decimal places")
    return number


def validate(c):
    template = reference_case()
    if not isinstance(c, dict) or set(c) != set(template):
        raise ValueError("Exact versioned input schema required")
    for key in ("version", "classification", "currency", "topology", "cash_basis"):
        if c[key] != template[key]:
            raise ValueError("Only synthetic standalone-storage EUR scenarios supported")
    if c["exemption_verified"] is not False or c["evidence"] != data_file("evidence"):
        raise ValueError("Pinned evidence and unverified exemption required")
    if not isinstance(c["case_id"], str) or not c["case_id"].strip():
        raise ValueError("Case ID required")
    for k in ("valuation_year", "first_fee_year", "years"):
        if type(c[k]) is not int:
            raise ValueError("Integer calendar years required")
    if not 2028 <= c["valuation_year"] < c["first_fee_year"] <= 2100:
        raise ValueError("Future year-end fees from 2029 or later required")
    if not 1 <= c["years"] <= 40 or quantity(c["discount_rate"]) > 1:
        raise ValueError("Bounded horizon and discount rate required")
    for k in ("contracted_withdrawal_mw", "contracted_feed_in_mw"):
        if not 0 < quantity(c[k]) <= 100000:
            raise ValueError("Positive contracted MW required")
    rates = c["assumed_rates_eur_kw_year"]
    if not isinstance(rates, list) or not 1 <= len(rates) <= 20:
        raise ValueError("Supply 1..20 assumed tariffs")
    numbers = [quantity(r) for r in rates]
    if len(set(numbers)) != len(numbers) or any(r > 10000 for r in numbers):
        raise ValueError("Distinct bounded tariffs required")
    i = c["investment"]
    if not isinstance(i, dict) or set(i) != set(template["investment"]):
        raise ValueError("Exact investment schema required")
    total = quantity(i["component_investment_eur"])
    if total <= 0 or any(quantity(i[k]) > total for k in ("binding_orders_eur", "exit_loss_eur")):
        raise ValueError("Component cost denominator must cover orders and assessed exit loss")
    d = i["binding_orders_date"]
    if not isinstance(d, str) or date.fromisoformat(d).isoformat() != d:
        raise ValueError("Use ISO date YYYY-MM-DD")
    refs = i["evidence_refs"]
    if not isinstance(refs, dict) or set(refs) != {"orders", "cost_basis", "loss"}:
        raise ValueError("Require three documentary references")
    if any(not isinstance(v, str) or not v.startswith("synthetic:") or len(v) <= 10
           for v in refs.values()):
        raise ValueError("Synthetic document references required; not verified contracts")
    t = c["trading_assumptions"]
    if not isinstance(t, dict) or set(t) != set(template["trading_assumptions"]):
        raise ValueError("Exact optional EDI scenario required")
    for k, v in t.items():
        q = quantity(v)
        if q <= 0 or q > (1000000 if k == "grid_charge_mwh_per_cycle" else
                          10 if k == "equivalent_cycles_per_day" else 1):
            raise ValueError("Positive bounded trading assumptions required")


def evidence_screen(c):
    """Triage ordinary component orders, excluding auction and pumped-storage routes."""
    validate(c)
    i = c["investment"]
    total = quantity(i["component_investment_eur"])
    orders = quantity(i["binding_orders_eur"]) / total
    loss = quantity(i["exit_loss_eur"]) / total
    if date.fromisoformat(i["binding_orders_date"]) >= date(2027, 1, 1):
        status = "orders_after_cutoff"
    elif orders < Decimal("0.5"):
        status = "insufficient_component_orders"
    elif loss < Decimal("0.25"):
        status = "case_by_case_loss_review"
    else:
        status = "threshold_evidence_for_review"
    return {
        "status": status,
        "binding_order_share": str(orders),
        "exit_loss_share": str(loss),
        "cutoff_exclusive": "2027-01-01",
        "evidence_submission_deadline": "2027-03-31",
        "exemption_granted": False,
        "other_statutory_conditions_verified": False,
        "review_note": "Below 25% loss is not automatic rejection. Network-operator assessment "
                       "and remaining statutory conditions are outside this screen.",
    }


def audit(c):
    screen = evidence_screen(c)
    mw, feed = quantity(c["contracted_withdrawal_mw"]), quantity(c["contracted_feed_in_mw"])
    discount = quantity(c["discount_rate"])
    scenarios = []
    for rate in c["assumed_rates_eur_kw_year"]:
        fee = mw * 1000 * quantity(rate)
        wrong = (mw + feed) * 1000 * quantity(rate)
        rows = [
            {"year": y, "financing_fee_eur": str(fee),
             "discounted_eur": str(fee / (1 + discount) ** (y - c["valuation_year"]))}
            for y in range(c["first_fee_year"], c["first_fee_year"] + c["years"])
        ]
        pv = sum((Decimal(r["discounted_eur"]) for r in rows), Decimal(0))
        scenarios.append({
            "assumed_rate_eur_kw_year": rate, "annual_fee_eur": str(fee),
            "undiscounted_fee_eur": str(fee * c["years"]),
            "present_value_eur": str(pv.quantize(Decimal("0.01"))),
            "zero_fee_baseline_eur": "0", "omitted_allowance_pv_eur": str(pv.quantize(Decimal("0.01"))),
            "incorrect_two_direction_fee_eur_year": str(wrong),
            "two_direction_overstatement_eur_year": str(wrong - fee), "annual": rows,
        })
    return {
        "input_sha256": digest(c), "classification": "synthetic", "currency": "EUR",
        "valuation_year_end": c["valuation_year"], "screen": screen, "scenarios": scenarios,
        "tariff_verified": False, "exemption_verified": False, "investment_authorized": False,
        "dispatch_authorized": False, "llm_executed": False, "llm_tokens": None,
        "llm_cost": None, "llm_latency_seconds": None,
        "limitations": [
            "Flat nominal assumed rates, year-end payments; not an invoice, savings or project NPV.",
            "No exemption deducted, even when threshold evidence is present.",
            "Only financing fees under 10.1; excludes dynamic fees, taxes, connection costs and other charges.",
            "No co-location, low-voltage household, auction or pumped-storage expansion eligibility.",
            "No recommendation to accelerate orders or create exit penalties.",
            "Recomputation is not independent review; actual contracts and financial losses unverified.",
        ],
    }


def edi_margin_bridge(c):
    """Optional pinned EDI execution: extra captured margin to fund undiscounted fees."""
    report = audit(c)
    from energy_methods import bess_merchant_finance as backend

    meta = edi_context()
    actual = sha256(Path(backend.__file__).read_bytes()).hexdigest()
    if actual != meta["module_sha256"]:
        raise ValueError("EDI module differs from inspected source; refresh and review before execution")
    trading = backend.BatteryTradingScenario(
        **{k: float(quantity(v)) for k, v in c["trading_assumptions"].items()},
        captured_margin_eur_per_mwh=0,
    )
    return {
        "input_sha256": digest(c), "execution": True, "module_sha256": actual,
        "source_commit": meta["commit"], "classification": "synthetic_edi_execution",
        "annual_discharge_mwh": [backend.discharged_energy_mwh(trading, y)
                                 for y in range(c["years"])],
        "scenarios": [
            {"assumed_rate_eur_kw_year": r["assumed_rate_eur_kw_year"],
             "extra_captured_margin_eur_mwh": backend.required_captured_margin_eur_per_mwh(
                 float(r["undiscounted_fee_eur"]), trading, c["years"])}
            for r in report["scenarios"]
        ],
        "boundary": "Undiscounted fee funding hurdle, not a price forecast, dispatch plan or DSCR. "
                    "365-day years and assumed degradation; incremental fee not already in margin.",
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
        [AgentTask("evidence", "evidence_contract", payload={"case": frozen}),
         AgentTask("finance", ROLE.id, dependencies=("evidence",)),
         AgentTask("check", "arithmetic_check", dependencies=("finance",))],
        {"evidence_contract": evidence, ROLE.id: finance, "arithmetic_check": check},
        planner, max_calls=5,
    )


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--case", type=Path)
    p.add_argument("--edi", action="store_true")
    p.add_argument("--output", type=Path, default=Path("outputs/agnes"))
    args = p.parse_args(argv)
    c = json.loads(args.case.read_text()) if args.case else reference_case()
    run = run_workflow(c)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, value in [("inputs", c), ("workflow", run), ("edi_capabilities", edi_context())]:
        (args.output / f"{name}.json").write_text(json.dumps(value, indent=2) + "\n")
    if not run["success"]:
        raise SystemExit("Validation failed; inspect workflow.json")
    if args.edi:
        (args.output / "edi_execution.json").write_text(json.dumps(edi_margin_bridge(c), indent=2) + "\n")
    print(json.dumps(run["results"]["check"]["report"], indent=2))


if __name__ == "__main__":
    main()
