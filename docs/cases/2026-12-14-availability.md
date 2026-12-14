# Forced-outage margin allowance: 14 December 2026

## Decision and commercial offering

An asset-manager/finance analyst screens whether a large CCGT's annual forced-outage margin allowance includes partial derating. The paying customer is a generator owner or portfolio diligence team; the plausible offering is an auditable budgeting review, not dispatch advice or a reliability guarantee. Reuse the finance role and deterministic orchestrator; no new agent.

News trigger: Jahnke, Ardone and Fichtner, [Scientific Data, 13 December 2026](https://www.nature.com/articles/s41597-026-08727-6). Publication is new; the [dataset record 22077639](https://doi.org/10.5281/zenodo.22077639) dates to 24 August. Compare candidates carried from the previous checkpoint: CINEA 11 December grants lack payment conditions; Flower–Uniper 11 December virtual toll lacks price/settlement terms and overlaps existing storage economics; Boxberg coverage traces to LEAG 4 December, outside seven days. The availability case adds a typed benchmark-to-budget handoff and a rate-clock compatibility refusal. No claim of trending news.

## Evidence and economics

Observed inputs: checksum-verified DE/ES/FR CCGT rows from `kpis_tech_ALL.csv`, aggregated historical 2016–2025 statistics. `wFOF` is capacity-weighted full forced-outage factor; `wEFOF` additionally captures equivalent partial derating. Both exclude maintenance. They are fractions, not percentages or event rates. Dataset dictionary defines `RR_fo_h` as inverse hours despite the suffix: use `TOT_FO_h/N_FO` for mean duration, not the rounded rate itself.

Synthetic Spain reference: 400 MW, 8,760 calendar hours, 50% uniform counterfactual dispatch, EUR30/MWh contribution margin after variable costs. Assume exposure independent of outages. Review cost EUR5,000 is reported separately. Historical factors 0.0748 and 0.0807 produce EUR3,931,488 full-only versus EUR4,241,592 equivalent allowance, a EUR310,104 budget difference and 141,386.4 MWh equivalent exposure. This is neither recoverable revenue nor avoided losses; subtracting review cost would not establish ROI.

Formula: capacity × calendar hours × assumed dispatch fraction × historical factor × assumed margin. The baseline uses wFOF; intervention uses wEFOF. This homogeneous-exposure sensitivity is not a forecast or hourly dispatch reconstruction. A 0.5/1/1.5 factor multiplier gives EUR155,052/310,104/465,156 extra allowance at EUR30/MWh. Margins EUR15/30/45 scale results proportionally. These are assumptions, not statistical confidence intervals. No use for small backup generators, solar, wind or batteries. No chronological prices, planned maintenance loss, common-cause model, ageing model or causal intervention effect.

## Reproduction and workflow

```sh
python -m pip install -e '.[dev,docs]'
energy-agents-availability --output outputs/availability
python scripts/verify_availability_source.py  # optional public online refresh, no key
pytest -q tests/test_availability.py
ruff check .
python -m build
MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html
```

CLI writes inputs, workflow, reusable skill prompts and checked report JSON. Gallery `examples/business/plot_availability.py` prints the country table and plots baseline/intervention and sensitivities. Core offline path uses Python >=3.11 stdlib only. Packaged `data/availability/skill.json` defines actual user request, mandates, schemas, permitted tools, handoffs and acceptance. Exact pinned evidence and permissions are required; modified source facts cannot masquerade as observations. External actions are forbidden. Evidence → finance → full-report recomputation binds the frozen case and digest. A failed CLI removes stale report output.

EDI source catalogue scoped to commit `f4751cccf55ce444e965657841b8e10d517d6436`: `methods/src/energy_methods/reliability_algorithms.py`, blob `13ddd480e6f3f4b86b93cf10aa6193b51b850c05`, inspected 14 December. `repairable_availability` uses calendar-up-hour failure rates, exponential restoration, binary full outage and independent counterfactual power. Published failure rates use service hours and these factors include partial derating. `edi_compatibility()` explicitly returns incompatible and executed=false. No EDI code copied or run. Upstream imports numpy/pandas/failure_rates; this screen has no dependency on that module. Reuse existing orchestrator, finance role and digest instead of duplicating a Markov simulator.

Observed dataset subset `benchmarks.json` is adapted under **CC BY-SA 4.0**, attributed to Eric Jahnke, Armin Ardone and Wolf Fichtner, with the same licence applying to that subset (not repository MIT). Changes: selected nine columns and three rows, converted to JSON, numeric values unchanged. See `evidence.json` for attribution, licence link and original-file MD5s. No third-party implementation copied. Repository code remains MIT.

Upstream code inspected previously at `df85c4f30d100d12692224e46b947c1b7533eb19`; no reproduction of its entire pipeline is claimed. Only selected data, units and calculations are validated here. LLM runs, tokens, cost and latency are unknown/unmeasured; scripted workflow equals direct calculation and does not demonstrate agent superiority. Recomputation is not independent review.

Publication: [focused branch PR lookup](https://github.com/julianascencio/energy-agents/pulls?q=is%3Apr+head%3Ascheduled%2Favailability-exposure-20261214). Final exact-head CI and merge status are recorded in the PR and provider result; no deployment authorized.

Validation on 14 December: Ruff passed; 857 tests passed and five optional Qiskit/Torch backend tests skipped locally (their hosted job remains required); source verifier passed both checksums and subset/unit comparisons; wheel and sdist built; strict Sphinx gallery build passed. Generated country table, scenario JSON and two-panel plot inspected. Hosted CI and independent review remain separate publication gates.
