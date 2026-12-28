# Fixed storage tariff: annual cash and equity hurdles

Run date: 26 December 2026. Research reviewed on that date; numerical scenario is synthetic.

## Selection and evidence

Selected [IEEFA's 23 December research](https://ieefa.org/resources/economics-indias-standalone-battery-storage-projects): a timely financing question with an auditable, offline example. Report sections 2 and 3.5 were consulted for context, not copied into a project forecast. The implementation is not a reproduction of IEEFA's model, thresholds or individual-project IRRs. Publication is the news event; the underlying research studies earlier tenders.

Compared with:
- [DGEC letter dated 20 December](https://tecsol-quotidien.fr/wp-content/uploads/2026/12/Lettre-DGEC.pdf), publicized 23 December: expressly conditional on constitutional review and promulgation. Current final legal effect and plant-specific economics remain unverified; not used as a termination fact.
- [Bundesnetzagentur AgNes announcement, 23 December](https://www.bundesnetzagentur.de/SharedDocs/Pressemitteilungen/DE/2026/20261223_Agnes.html): already covered by [PR #47](https://github.com/julianascencio/energy-agents/pull/47), so no duplicate.
- [Qualitas Tarapacá announcement, 22 December](https://qualitasenergy.com/news/qualitas-energy-acquires-168-mwp-solar-pv-and-1-34-gwh-bess-project-in-chile/): acquisition and expected commissioning, without enough price/offtake detail for an observed-return case.

No trending claim is made. The normal 72-hour window was extended to seven days to compare the 22 December alternative. Reuse unchanged verified repository and source checkpoints; this case addresses a new financing question rather than relabelling the earlier bid-preparation or partial-swap workflows.

## Business and capability

Customer: battery developer or financing team. Role: existing project finance analyst. Decision: which constant capacity tariff clears an assumed annual funding target and pre-tax equity hurdle. Plausible offering: a reproducible pre-bid financing review, subject to commercial rights for any EDI use. Willingness to pay and realised benefit are unmeasured.

Added `business/storage_tariff.py`, a versioned packaged case, actual reusable prompts and handoff contract in `data/storage_tariff/skill.json`, an input-bound evidence audit, CLI, gallery plot/tables and focused tests. Reuses the orchestrator, finance role and input digest; creates no new agent. No network, bids, physical controls or third-party communications are exposed by the runners.

Baseline: deterministic average-year coverage plus the same equity hurdle. Intervention: maximum annual cash tariff floor plus equity floor. Economic KPI: tariff gap and largest annual funding shortfall identified. These are scenario indicators, not revenue earned or savings realised.

## Executed scenario

All project figures are assumed: 100 MW, INR 2,000m CAPEX, 300m time-zero grant, 1,200m debt, 500m equity; 12 years, 10-year annual debt at 9%, 12% equity hurdle, 1.25 cash-cover target. Costs are 40m/year with an extra 100m in year six. Billable factors are explicit in the input; no physical degradation model is inferred.

- INR 200,000/MW/month bid: equity NPV -426.70m; worst target shortfall 157.73m.
- Average-year baseline INR 259,751.05: equity NPV approximately zero but year-six shortfall 93.20m.
- All-year floor INR 346,046.42: zero target shortfall; conditional equity NPV 616.25m.
- 11% debt rate: floor INR 365,464.95. Excluding year-six augmentation: INR 253,453.83. Higher equity hurdle or no grant can remain nonbinding under this cash-constrained scenario.

These are not actual Indian project cash flows, an audited lender DSCR, IEEFA replication, or bankability certification. Taxes, reserve accounts, working capital, terminal value, financing fees and within-year liquidity are excluded. Grant timing, costs, physical feasibility and payment rules require project-specific review. Merchant revenues are not admitted by this model.

## EDI provenance and execution

EA base: `93aca7194007fde19afef86ab2a8c6f9b76568c4`.
EDI inspected commit: `f4751cccf55ce444e965657841b8e10d517d6436`.
Source file `methods/src/energy_methods/wind_project_finance.py`, Git blob `df867d3fcbcb12d7a597a141bb6a36e1731f26f0`, SHA256 `cac41a69ecb6e29ca8ada167e358f975d7aa1260ca4f0bfb8388529860461da3`.

The optional adapter actually executed the unit-principal annual amortization factor from the pinned 0.1.1 wheel: 0.15582008990903382, agreeing with the local annual-debt computation. No FX conversion, wind-generation or merchant model was executed. `bess_merchant_finance.py` was inspected and excluded because its currency and monthly debt timing differ. Dependency, license and hash details are in the packaged capability snapshot. EDI source is not redistributed; commercial use requires separate written rights.

## Reproduction and acceptance

Commands and full assumptions: `docs/sphinx/source/storage_tariff.rst`.
Core: `PYTHONPATH=src python -m energy_agents.business.storage_tariff --output outputs/storage_tariff`.
EDI: add `--edi` after installing the hash-pinned `requirements/operations.txt` on Python 3.12+.
Focused tests: `PYTHONPATH=src python -m pytest tests/test_storage_tariff.py`.
Strict docs: `PYTHONPATH=src MPLBACKEND=Agg sphinx-build -E -a -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html`.

48 focused tests passed, including analytic examples, threshold minimality, zero-debt/infeasible-year cases, input rejection, failed evidence, altered handoffs, planner permissions and EDI parity/source guard. Direct and scripted workflow outputs match. No LLM executed; tokens, latency and cost unknown. Full local validation: 892 tests passed, zero skipped (including optional quantum and operations backends); repository Ruff and whitespace checks passed; wheel and sdist built; clean strict Sphinx/gallery build passed after correcting heading lengths. The generated plot and numerical HTML tables were inspected. An isolated installed-wheel CLI reproduced the source report without optional dependencies. Exact-head hosted check evidence is recorded separately in the PR after publication.

PR: [storage tariff case](https://github.com/julianascencio/energy-agents/pulls?q=is%3Apr+head%3Ascheduled%2Fstorage-tariff-20261226-am).
This exact branch query is a stable case-specific link before a PR number is allocated. The PR contains the final head/check evidence. No merge or deployment is claimed. Independent review and an authorized integration claim remain mandatory for merge.
