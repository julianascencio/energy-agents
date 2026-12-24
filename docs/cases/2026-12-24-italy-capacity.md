# Italian battery CDP and fixed-premium audit — 24 December 2026

## News, selection and evidence checkpoint

Terna's [primary announcement](https://www.terna.it/en/media/press-releases/detail/2028-capacity-market-auction-results) is dated 22 December 2026, 18:03; the auction took place on 21–22 December for delivery in 2028. The [results](https://download.terna.it/terna/Terna_capacity_market_esiti_asta_2028_8df60565531cb86.pdf) distinguish CDP from installed power and quote area-specific premiums. This case resumes the prior source checkpoint rather than repeating the auction discovery. It does not claim the story is trending.

The material new verification is the operative DTF2 and standard contract, found through Terna's live [6 August 2026 discipline index](https://www.terna.it/it/sistema-elettrico/mercato-capacita/disciplina). The index records publication on 19 October 2026. Reviewed: DTF2 section 4.2 (maximum available energy / maximum deliverable power and operator-reported E/P); Disciplina 14.3, 15.3 and 50.1; contract 4.2 and 5.1. Previously verified Appendix 4 section 8.3/Table 11 and auction rows were reused and their files hashed. These are bounded reviews, not claims to have reviewed the whole 96-page discipline or settled every legal condition. Exact URLs, review scope and SHA-256 are in `src/energy_agents/data/italy_capacity/evidence.json`.

Compared candidates: the [23 December Zelestra/Edison 100 MW / 400 MWh tolling announcement](https://zelestra.energy/en/news/edison-zelestra-bess-tolling-agreement-campania) has undisclosed pricing and would overlap the unfinished tolling case PR45. German AgNes follow-on coverage repeats the primary decision already implemented in PR47. New 24 December ContourGlobal auction coverage remains secondary-only in this run; no project award or allocation is inferred from it. The Italian primary rules close an actionable source gap and support a bounded, reproducible quantity-basis audit. Prior China regional settlement-rate and technical-attachment gaps, and other unresolved source partitions, remain pending; this case does not claim to resolve them.

## Business decision and economics

Customer: a battery developer, lender or investment committee. Existing professional role: project finance analyst. Decision: which capacity quantity and fixed component can enter a scenario model, and what remains unsupported. A plausible paid offering is a model-review/evidence-reconciliation service. No willingness-to-pay, service price, customer adoption or realised savings is measured. EDI commercial use needs appropriate upstream rights.

The fixture is **entirely synthetic at project level**: a new authorised standalone northern battery, maximum deliverable power 100 MW, maximum available energy 400 MWh, E/P reported to Terna, no previous commitment or MACSE contract, and a hypothetical unchanged 30 MW-CDP sell award for twelve months in 2028. Table 11 gives a 40% retained-CDP factor at four hours in NORD: the screen is 40 MW-CDP. It is not a qualification certificate or an award. The observed new-authorised premium is EUR86,000/MW-CDP/year.

| Model quantity | Fixed component EUR/year | Difference from assumed award |
|---|---:|---:|
| Incorrect nameplate baseline: 100 MW | 8,600,000 | +6,020,000 |
| All screening CDP: 40 MW | 3,440,000 | +860,000 |
| Assumed accepted CDP: 30 MW | 2,580,000 | 0 |

The economic KPI is modelled annual fixed-component overstatement, not avoided loss or realised revenue. Article 50.1 uses accepted quantities and premiums; the simplified monthly component is EUR215,000. Constant assumed variable charges of EUR0 / EUR100,000 / EUR250,000 per month produce fixed-minus-variable values EUR215,000 / EUR115,000 / **-EUR35,000** per month, or EUR2.58m / EUR1.38m / **-EUR0.42m** annualised. These inputs are sensitivities, not a strike-price simulation. No clipping hides negative results.

This is one delivery year, no discounting, and EUR nominal arithmetic before operating costs, capex, financing, tax, penalties, other adjustments and merchant revenues. No buybacks, transfers, changes in award quantity or commissioning delays are modelled. No profit, receipt, project NPV, optimal location or guaranteed future premium is implied. Portal evidence, real eligibility, contracts and hourly settlement remain necessary for real-project use. Legacy/MACSE cohorts, hybrid plants and fractional-duration interpolation are rejected rather than approximated.

## Reusable capability and EDI adapter

The new module `business/italy_capacity.py` reuses the existing project-finance role, dependency-aware orchestrator and input digest. `data/italy_capacity/skill.json` saves the actual reusable user request, mandates, schema, permitted tools, evidence requirements, handoffs, output contract and acceptance criteria. No new professional role or personal ChatGPT skill is created. Evidence -> finance -> complete-report recomputation binds outputs to original inputs and blocks downstream work after invalid evidence. This is deterministic arithmetic assurance, not independent review or a measured agent advantage. LLM runs, model tokens/cost/latency and field validation are unknown/not performed.

EDI default commit inspected: `f4751cccf55ce444e965657841b8e10d517d6436`. The existing `methods/src/energy_methods/bess_service_envelope.py` has unchanged blob `c3d2936e718bb7f30546aa5a15910c92230f1b54`, SHA-256 `0653d403fe530320e2d8f517d055ba1fb3c81ad86343e16222a707fa29cec2dd`. Its source and installed wheel were inspected. The bounded opt-in adapter checks these bytes and executes `screen_bess_service`; it does not duplicate that method or feed sustainable MW back into regulatory CDP. Default discovery metadata has `execution: false`; actual execution gets a separate receipt.

The actual optional local run used synthetic 480 DC MWh, a 90% SOC window and 95% discharge efficiency. The upper bound is 410.4 AC MWh and 100 MW over four hours. Reducing usable capacity to 80% yields 328.32 AC MWh and 82.08 MW, failing the assumed 100 MW target. Neither result certifies Terna qualification. No auxiliaries, recharge, grid constraints or service availability are represented. Dependencies are Python >=3.11 for the key-free core and Python >=3.12 plus the existing hash-pinned energy-methods 0.1.1 wheel for optional execution. Upstream declares LicenseRef-ASVA-Noncommercial-1.0; no upstream code is vendored.

## Reproduction and publication

```bash
python -m pip install -e '.[dev,docs,quantum,mcp]' pandas
python -m pip install --no-deps --require-hashes -r requirements/operations.txt
energy-agents-italy-capacity --output outputs/italy_capacity
energy-agents-italy-capacity --edi --output outputs/italy_capacity_edi
python -m pytest
ruff check .
python -m build
MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html
```

Full optional quantum tests additionally use the repository quantum-hybrid extra and CPU torch. No live market/account run is needed. A source refresh should retrieve the pinned URLs, compare hashes and review any changes before editing fixtures. Real-customer use requires a separately reviewed input/evidence adapter.

EA main inspected: `93aca7194007fde19afef86ab2a8c6f9b76568c4`. No AGENTS.md is present in the inspected target tree. Unchanged professional-role/EDI awareness work was reused: PR2/21/22 merged into main and PR3 merged into its professional-role branch. Open PR39–47 heads were refreshed unchanged; none is this case. No active competing worker or authorized integration claim was observed in current company state. GitHub rulesets returned no entries; branch-protection visibility remains a separate access limitation. No merge is authorized by local green tests alone.

The focused non-draft PR is discoverable through this [stable case-branch PR link](https://github.com/julianascencio/energy-agents/pulls?q=is%3Apr+head%3Ascheduled%2Fitaly-capacity-20261224-pm). Its numbered URL, final head and hosted check status are recorded in the PR body/provider result after the single source push. No merge or deployment is claimed. The completed source partitions above advance; actual project awards, full settlement logic, independent review and integration authorization remain pending.

Local validation completed: **902 tests passed, zero skips**, including 58 new focused tests and actual optional EDI execution. Ruff and sdist/wheel builds passed. A clean `sphinx-build -E -a -W --keep-going` passed after fixing initial short-title underline warnings. Both plots and the rendered economic table were inspected. Installed-wheel module/data bytes match the source, and an isolated Python `-S` run without site packages reproduced the default report exactly. Input SHA-256: `56ca78aea6995d245c5d82176b07183d9661bc5ac8e41899c93ba04e7595b040`.

Immediately before publication, main, EDI and all nine other PR heads remained unchanged; no duplicate Italian case or active integration claim appeared. Main protection returned HTTP 403 `Resource not accessible by integration`; unknown administrative requirements are not treated as passing. Hosted checks on the final head must be verified after publication and recorded in the PR body/provider result. Independent approval and an authorized integration claim remain merge blockers.
