"""Historical forced-outage allowance screen; no dispatch or investment approval."""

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
    return json.loads(files("energy_agents").joinpath(f"data/availability/{name}.json").read_text())


def reference_case():
    return data_file("case")


def quantity(value, lower, upper):
    if not isinstance(value, str) or len(value) > 24:
        raise ValueError("Require bounded decimal strings")
    try:
        v = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("Invalid decimal") from exc
    if not v.is_finite() or not Decimal(lower) <= v <= Decimal(upper):
        raise ValueError("Quantity outside supported range")
    if v.as_tuple().exponent < -4:
        raise ValueError("At most four decimal places")
    return v


def validate(c):
    if not isinstance(c, dict) or set(c) != set(reference_case()):
        raise ValueError("Exact case schema required")
    for key in ["version", "classification", "technology", "evidence", "permissions"]:
        if c[key] != reference_case()[key]:
            raise ValueError(f"Unsupported or altered {key}")
    if c["field_validated"] is not False or c["independent_exposure_assumption"] is not True:
        raise ValueError("Require unvalidated homogeneous independent-exposure scenario")
    if any(v is not False for v in c["permissions"].values()):
        raise ValueError("External actions are forbidden")
    if c["country"] not in {"DE", "ES", "FR"}:
        raise ValueError("No pinned country benchmark")
    for key, lo, hi in [
        ("capacity_mw", "100", "2000"),
        ("horizon_hours", "1", "8760"),
        ("margin_eur_mwh", "0", "1000"),
        ("dispatch_fraction", "0", "1"),
        ("review_cost_eur", "0", "1000000"),
        ("factor_multiplier", "0", "2"),
    ]:
        quantity(c[key], lo, hi)


def edi_compatibility():
    return {"compatible": False, "executed": False, "context": data_file("edi_capabilities")}


def audit(c):
    validate(c)
    b = next(r for r in data_file("benchmarks") if r["country"] == c["country"])

    def q(k):
        return Decimal(c[k])

    exposure = q("capacity_mw") * q("horizon_hours") * q("dispatch_fraction")
    full = Decimal(b["wFOF"]) * q("factor_multiplier")
    equivalent = Decimal(b["wEFOF"]) * q("factor_multiplier")
    full_eur = exposure * full * q("margin_eur_mwh")
    equivalent_eur = exposure * equivalent * q("margin_eur_mwh")
    return {
        "input_sha256": digest(c),
        "classification": "modelled_scenario",
        "currency": "EUR",
        "country": c["country"],
        "horizon_hours": c["horizon_hours"],
        "benchmark": b,
        "full_only_allowance_eur": str(full_eur),
        "equivalent_allowance_eur": str(equivalent_eur),
        "incremental_budget_exposure_eur": str(equivalent_eur - full_eur),
        "equivalent_exposure_mwh": str(exposure * equivalent),
        "review_cost_eur": c["review_cost_eur"],
        "mean_full_forced_event_hours": str(Decimal(b["TOT_FO_h"]) / Decimal(b["N_FO"])),
        "evidence": c["evidence"],
        "edi": edi_compatibility(),
        "permissions": deepcopy(c["permissions"]),
        "field_validated": False,
        "llm_executed": False,
        "llm_tokens": None,
        "llm_cost": None,
        "llm_latency_seconds": None,
        "limitations": [
            "Historical aggregate transfer is an assumption, not a plant forecast.",
            "Uniform margin and dispatch fraction assumed independent of outages.",
            "Forced categories exclude maintenance; this is not total availability loss.",
            "No chronology, price correlation, confidence interval or causal savings.",
            "Rounded published factors; event duration uses unrounded count/hour tallies.",
            "No small backup generators, solar, wind or BESS extrapolation.",
            "Review cost is separate: incremental allowance is not a recoverable benefit.",
            "Deterministic recomputation is not independent review or measured agent advantage.",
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
    parser.add_argument("--output", type=Path, default=Path("outputs/availability"))
    args = parser.parse_args(argv)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "report.json").unlink(missing_ok=True)
    c = json.loads(args.case.read_text()) if args.case else reference_case()
    run = run_workflow(c)
    for name, value in [("inputs", c), ("workflow", run), ("skill", data_file("skill"))]:
        (args.output / f"{name}.json").write_text(json.dumps(value, indent=2) + "\n")
    if not run["success"]:
        raise SystemExit("Validation failed; inspect workflow.json")
    report = run["results"]["check"]["report"]
    (args.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
