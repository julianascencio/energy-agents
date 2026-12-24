"""Synthetic Italian battery CDP and fixed-premium audit; no market actions."""

import argparse
import json
from copy import deepcopy
from dataclasses import asdict
from decimal import Decimal, InvalidOperation, localcontext
from hashlib import sha256
from importlib.resources import files
from pathlib import Path

from ..orchestrator import AgentTask, run_orchestrator
from .bess import ROLE
from .tandem import digest


def data_file(name):
    return json.loads(
        files("energy_agents").joinpath(f"data/italy_capacity/{name}.json").read_text()
    )


def reference_case():
    return data_file("case")


def edi_context():
    return data_file("edi_capabilities")


def quantity(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 24:
        raise ValueError("Require bounded decimal strings")
    try:
        n = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("Invalid decimal") from exc
    if not n.is_finite() or not 0 <= n <= Decimal("1e9") or n.as_tuple().exponent < -6:
        raise ValueError("Require finite nonnegative quantities with <=6 decimal places")
    return n


def validate(c):
    """Validate declared assumptions, never authenticate awards or eligibility."""
    if set(c) != set(reference_case()):
        raise ValueError("Unexpected or missing input fields")
    required = {
        "version": "1.0",
        "classification": "synthetic",
        "currency": "EUR",
        "delivery_year": 2028,
        "asset_type": "standalone_electrochemical",
        "capacity_class": "new_authorised",
    }
    if any(c[k] != v for k, v in required.items()) or type(c["delivery_year"]) is not int:
        raise ValueError("Only synthetic standalone battery EUR 2028 supported")
    if not isinstance(c["case_id"], str) or not c["case_id"].strip():
        raise ValueError("Case identity required")
    if c["evidence"] != data_file("evidence"):
        raise ValueError("Evidence differs from reviewed source snapshot")
    if c["cohort"] not in {"not_in_2027_offer_curve", "offered_not_selected_2027"}:
        raise ValueError("Legacy, previously committed and MACSE cohorts require separate rules")
    if c["previously_committed"] is not False or c["macse_contracted"] is not False:
        raise ValueError("Previously committed or MACSE capacity excluded")
    if c["ep_reported_to_terna"] is not True:
        raise ValueError("Explicit E/P reporting assumption required")
    h = c["duration_hours"]
    if type(h) is not int or not 1 <= h <= 8:
        raise ValueError("Only integer Table 11 durations 1..8; no interpolation")
    if c["area"] not in c["evidence"]["areas"]:
        raise ValueError("Unsupported market area")
    power, energy = (
        quantity(c["maximum_deliverable_mw"]),
        quantity(c["maximum_available_energy_mwh"]),
    )
    if power == 0 or energy != power * h:
        raise ValueError("E/P must use maximum available energy and maximum deliverable power")
    rating = Decimal(c["evidence"]["areas"][c["area"]]["cdp_percent"][h - 1]) / 100
    if quantity(c["assumed_accepted_cdp_mw"]) > power * rating:
        raise ValueError("Assumed accepted CDP exceeds screening CDP")
    ref = c["accepted_capacity_ref"]
    if not isinstance(ref, str) or not ref.startswith("synthetic:") or len(ref) <= 10:
        raise ValueError("Explicit synthetic award reference required")
    charges = c["monthly_variable_charges_eur"]
    if not isinstance(charges, list) or not 1 <= len(charges) <= 20:
        raise ValueError("Supply 1..20 monthly variable-charge scenarios")
    values = [quantity(v) for v in charges]
    if len(set(values)) != len(values):
        raise ValueError("Duplicate variable-charge scenarios")
    s = c["service"]
    if not isinstance(s, dict) or set(s) != set(reference_case()["service"]):
        raise ValueError("Exact physical input schema required")
    q = {k: quantity(v) for k, v in s.items()}
    if not 0 <= q["reserve_soc_fraction"] <= q["initial_soc_fraction"] <= 1:
        raise ValueError("Invalid SOC window")
    if not 0 < q["discharge_efficiency"] <= 1 or not 0 < q["usable_capacity_fraction"] <= 1:
        raise ValueError("Invalid efficiency or usable fraction")
    if q["declared_dc_energy_mwh"] == 0:
        raise ValueError("Positive DC energy required")


def audit(c):
    validate(c)
    with localcontext() as ctx:
        ctx.prec = 40
        area = c["evidence"]["areas"][c["area"]]
        retained = Decimal(area["cdp_percent"][c["duration_hours"] - 1]) / 100
        power = quantity(c["maximum_deliverable_mw"])
        screened = power * retained
        accepted = quantity(c["assumed_accepted_cdp_mw"])
        premium = Decimal(area["premium_eur_mw_year"])
        annual = accepted * premium
        monthly = annual / 12
        scenarios = [
            {
                "assumed_variable_eur_month": v,
                "fixed_minus_variable_eur_month": str(monthly - quantity(v)),
                "annualised_fixed_minus_variable_eur": str(annual - 12 * quantity(v)),
            }
            for v in c["monthly_variable_charges_eur"]
        ]
        return {
            "input_sha256": digest(c),
            "classification": "synthetic",
            "currency": "EUR",
            "delivery_year": 2028,
            "area": c["area"],
            "retained_cdp_fraction": str(retained),
            "screening_cdp_mw": str(screened),
            "assumed_accepted_cdp_mw": str(accepted),
            "premium_eur_per_mw_cdp_year": str(premium),
            "annual_fixed_component_eur": str(annual),
            "monthly_fixed_component_eur": str(monthly),
            "nameplate_baseline_eur_year": str(power * premium),
            "nameplate_overstatement_eur_year": str((power - accepted) * premium),
            "all_screened_baseline_eur_year": str(screened * premium),
            "all_screened_overstatement_eur_year": str((screened - accepted) * premium),
            "scenarios": scenarios,
            "award_verified": False,
            "cdp_certified": False,
            "investment_authorized": False,
            "dispatch_authorized": False,
            "llm_executed": False,
            "llm_tokens": None,
            "llm_cost": None,
            "llm_latency_seconds": None,
            "limitations": [
                "Synthetic award assumptions; no access to the Terna award portal or actual contracts.",
                "Screening CDP is not an entitlement or an accepted market quantity.",
                "Table 11 percentages are retained CDP, not losses; no interpolation or extrapolation.",
                "One unchanged sell award for all twelve months; no buybacks, transfers or adjustments.",
                "Variable charges are assumed constant monthly totals, not a strike-price calculation.",
                "Fixed minus variable is not net profit or receipts; penalties, costs, tax and other revenues excluded.",
                "No forecast, award guarantee, optimal location, field validation or agent-benefit claim.",
                "Recomputation is arithmetic assurance, not independent review.",
            ],
        }


def edi_service_screen(c):
    """Separate opt-in physical upper bound; does not modify regulatory assumptions."""
    validate(c)
    from energy_methods import bess_service_envelope as backend

    meta = edi_context()
    actual = sha256(Path(backend.__file__).read_bytes()).hexdigest()
    if actual != meta["module_sha256"]:
        raise ValueError("EDI source differs; review before execution")
    s = {k: float(quantity(v)) for k, v in c["service"].items()}
    energy = s.pop("declared_dc_energy_mwh")
    result = backend.screen_bess_service(
        float(quantity(c["maximum_deliverable_mw"])),
        energy,
        c["duration_hours"],
        target_power_mw=float(quantity(c["maximum_deliverable_mw"])),
        **s,
    )
    return {
        "execution": True,
        "input_sha256": digest(c),
        "source_commit": meta["commit"],
        "module_sha256": actual,
        "physical_screen": asdict(result),
        "cdp_certified": False,
        "boundary": "Assumed DC-to-AC upper bound without recharge. No auxiliaries, grid constraints, "
        "availability obligations or qualification. Never substitutes sustainable MW for CDP.",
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
        upstream = ctx["upstream"]["evidence"]["case"]
        if upstream != frozen:
            raise ValueError("Altered evidence handoff")
        return {"success": True, "report": audit(upstream)}

    def check(ctx):
        return verify_handoff(frozen, ctx["upstream"]["finance"]["report"])

    return run_orchestrator(
        [
            AgentTask("evidence", "evidence_contract", payload={"case": deepcopy(frozen)}),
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
    p.add_argument("--edi", action="store_true")
    p.add_argument("--output", type=Path, default=Path("outputs/italy_capacity"))
    args = p.parse_args(argv)
    c = json.loads(args.case.read_text()) if args.case else reference_case()
    run = run_workflow(c)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, result in [("inputs", c), ("workflow", run), ("edi_capabilities", edi_context())]:
        (args.output / f"{name}.json").write_text(json.dumps(result, indent=2) + "\n")
    if not run["success"]:
        raise SystemExit("Validation failed; inspect workflow.json")
    report = run["results"]["check"]["report"]
    (args.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    if args.edi:
        (args.output / "edi_execution.json").write_text(
            json.dumps(edi_service_screen(c), indent=2) + "\n"
        )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
