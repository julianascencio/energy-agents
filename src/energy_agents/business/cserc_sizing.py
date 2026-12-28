"""Conditional CSERC battery-sizing budget audit; no compliance or procurement approval."""

import argparse
import hashlib
import json
import re
from copy import deepcopy
from dataclasses import asdict
from datetime import date
from decimal import Decimal
from importlib.resources import files
from pathlib import Path

from ..orchestrator import AgentTask, run_orchestrator
from .bess import ROLE
from .tandem import digest


def data_file(name):
    return json.loads(files("energy_agents").joinpath(f"data/cserc_sizing/{name}.json").read_text())


def reference_case():
    return data_file("case")


def quantity(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{1,9}(?:\.\d{1,3})?", value):
        raise ValueError("Use nonnegative plain decimal strings with <=3 decimal places")
    return Decimal(value)


def validate(c):
    if not isinstance(c, dict) or set(c) != set(reference_case()):
        raise ValueError("Require the documented case keys only")
    if c["version"] != "1.0" or c["classification"] != "modelled_synthetic":
        raise ValueError("Only version 1.0 synthetic budget scenarios are supported")
    if c["currency"] != "INR" or c["horizon"] != "one-time indicative equipment budget":
        raise ValueError("Require INR and one-time equipment budget basis")
    if c["evidence"] != data_file("evidence") or c["compliance_verified"] is not False:
        raise ValueError("Require pinned evidence and unresolved compliance")
    if c["connection"] != "licensee_network":
        raise ValueError("Only the licensee-network connection scenario is supported")
    if c["technology"] != "solar" or c["project_kind"] != "new_captive":
        raise ValueError("Only new captive solar is supported; no hydro or expansions")
    if not isinstance(c["cod"], str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", c["cod"]):
        raise ValueError("Require ISO COD date")
    if date.fromisoformat(c["cod"]) < date(2027, 7, 1):
        raise ValueError("Earlier COD is outside this conditional scenario")
    for key in ("case_id", "demand_basis"):
        if not isinstance(c[key], str) or not c[key].strip() or len(c[key]) > 300:
            raise ValueError("Identify case and explicit MW demand basis")
    solar = quantity(c["solar_mw_ac"])
    demand = quantity(c["contract_demand_equivalent_mw"])
    if not 5 <= solar <= 10000 or not 0 < demand <= 10000:
        raise ValueError("Require solar 5..10000 MW and positive demand <=10000 MW")
    if not 0 < quantity(c["unit_cost_inr_per_kwh"]) <= 1000000:
        raise ValueError("Positive bounded assumed cost required")
    quantity(c["review_cost_inr"])
    if c["demand_basis"] == "published_illustration_2_10_MW_not_automatic_MVA_conversion":
        if demand != 10:
            raise ValueError("Changed demand requires a new explicit assumption basis")


def audit(c):
    validate(c)
    solar = quantity(c["solar_mw_ac"])
    demand = quantity(c["contract_demand_equivalent_mw"])
    extra = max(Decimal(0), solar - demand)
    flat = solar * Decimal(".2")
    worked = min(solar, demand) * Decimal(".2") + extra * Decimal(".5")
    additive = flat + extra * Decimal(".5")
    cost = quantity(c["unit_cost_inr_per_kwh"])
    rows = []
    for name, power in [("flat_20pct_quote", flat), ("worked_example_recipe", worked),
                        ("additive_clause_reading", additive)]:
        energy = power * 2
        rows.append({"scenario": name, "bess_mw": str(power), "bess_mwh": str(energy),
                     "equipment_budget_inr": str(energy * 1000 * cost)})
    return {
        "input_sha256": digest(c), "classification": "modelled_synthetic", "currency": "INR",
        "horizon": c["horizon"], "scenarios": rows,
        "worked_minus_flat_mwh": str((worked - flat) * 2),
        "worked_minus_flat_budget_inr": str((worked - flat) * 2 * 1000 * cost),
        "additive_minus_worked_budget_inr": str((additive - worked) * 2 * 1000 * cost),
        "review_cost_inr": c["review_cost_inr"],
        "interpretation_gap": additive != worked,
        "evidence_gaps": data_file("evidence")["unresolved"],
        "compliance_verified": False, "procurement_authorized": False, "dispatch_authorized": False,
        "llm": {"executed": False, "tokens": None, "cost": None, "latency_seconds": None},
        "limitations": [
            "Conditional budget arithmetic, not legal determination, savings or realised revenue.",
            "Worked example and additive clause reading are separate; neither is selected as law.",
            "Demand MW is supplied explicitly; 10.5 MVA is not silently treated as 10.5 MW.",
            "Cost is synthetic per declared kWh; excludes land, grid, tax, finance and replacement.",
            "Two-hour arithmetic does not establish deliverable AC energy or equipment design.",
            "Review cost is separate; no quantified benefit, commercial ROI or avoided loss.",
            "Recomputation is not independent review; source status needs manual refresh.",
        ],
    }


def verify_handoff(c, report):
    if report != audit(c):
        raise ValueError("Stale or altered finance handoff")
    return {"success": True, "report": report}


def run_workflow(c, planner=None):
    frozen = deepcopy(c)

    def evidence(ctx):
        case = ctx["payload"]["case"]
        validate(case)
        return {"success": True, "case": case}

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


def edi_crosscheck(c):
    """Optional synthetic service diagnostic, never regulatory certification."""
    import energy_methods.bess_service_envelope as method

    row = audit(c)["scenarios"][1]
    metadata = data_file("edi_capabilities")
    actual = hashlib.sha256(Path(method.__file__).read_bytes()).hexdigest()
    if actual != metadata["source_sha256"]:
        raise ValueError("Installed EDI source differs from inspected method")
    power, energy = float(row["bess_mw"]), float(row["bess_mwh"])
    result = method.screen_bess_service(
        power, energy, 2, target_power_mw=power,
        initial_soc_fraction=1, reserve_soc_fraction=.1, discharge_efficiency=.95,
    )
    return {"executed": True, "source_sha256": actual, "catalogue_commit": metadata["commit"],
            "input_sha256": digest(c), "scenario": row["scenario"],
            "classification": "synthetic_physical_diagnostic", "compliance_verified": False,
            "assumptions": {"energy_basis": "DC nameplate", "initial_soc": 1,
                            "reserve_soc": .1, "discharge_efficiency": .95, "hours": 2},
            "result": asdict(result)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=Path)
    parser.add_argument("--output", type=Path, default=Path("outputs/cserc_sizing"))
    parser.add_argument("--edi", action="store_true")
    args = parser.parse_args(argv)
    c = json.loads(args.case.read_text()) if args.case else reference_case()
    run = run_workflow(c)
    if not run["success"]:
        raise SystemExit("Validation failed: " + json.dumps(run))
    report = run["results"]["check"]["report"]
    edi = edi_crosscheck(c) if args.edi else {"executed": False}
    args.output.mkdir(parents=True, exist_ok=True)
    for name, value in [("inputs", c), ("report", report), ("workflow", run),
                        ("edi_execution", edi), ("prompts", data_file("skill")),
                        ("edi_capabilities", data_file("edi_capabilities"))]:
        (args.output / f"{name}.json").write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
