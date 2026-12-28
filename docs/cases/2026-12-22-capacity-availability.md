# 22 December 2026 — Spain standalone-storage capacity availability

## Selection and evidence checkpoint

Selected the newly published [P.O.17](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-26905): resolution signed 27 November, published 22 December, effective 23 December. Its standalone-storage availability verification makes a distinct annual regulatory-model audit feasible. The existing Brazilian auction case reconciles a locational price index; the SECI case treats buyer/month delivery penalties. Neither implements this annual declared-availability rule. No trending claim.

Read P.O.17 sections 3, 4.1, 12 and 13 and [Order TED/966/2026](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-19329) Articles 20, 24 and 27 (order dated 15 September, published 17 September). Retrieved both PDFs; URLs and hashes are pinned in `data/capacity/evidence.json`. Only the identified partitions are complete. Full legal applicability, amendments, auction-specific terms, actual awards and operational data remain unverified. Publication of a procedure is not a capacity award. Firmness coefficients are supplied before an auction under the stated process; none is invented here.

Compared fresh candidates:

| Candidate | Verified evidence and dates | Decision |
| --- | --- | --- |
| Spain P.O.17 | BOE publication 22 December; resolution 27 November | Selected: explicit availability basis and existing annual payment formula enable a bounded, reproducible interpretation audit. |
| [Eco Wave Jaffa upgrade](https://www.ecowavepower.com/eco-wave-power-reports-17-3-increase-in-electricity-generation-at-jaffa-port-following-technology-upgrades-supporting-commercial-scale-expansion/) | Company release 21 December; compares storms 6–8 December and 20–22 March | Company reports 17.3% improvement across 163 matched intervals, explicitly not annual production uplift. Raw paired intervals, upgrade costs and tariffs unavailable in reviewed evidence; no causal annual ROI constructed. |
| [VEO/Prime Capital four Finnish BESS](https://veo.fi/news/prime-capital-and-veo-expand-cooperation-with-four-bess-projects-in-finland/) | Release 21 December; awards in Q3; expected completion end 2027 | 435 MW/1,740 MWh across four projects; electrical/civil balance-of-plant scope. No awarded prices or milestone cash flows; generic completion-budget work overlaps existing capability. |
| [Egypt Energy Valley AfDB](https://www.afdb.org/en/news-and-events/press-releases/egypt-african-development-bank-approves-us100-99457) and [EBRD project 57439](https://www.ebrd.com/home/work-with-us/projects/psd/57439.html) | AfDB approval release 16 December, repeated by 22 December coverage; EBRD board approved 16 December | AfDB 1.7 GW versus EBRD 1.95 GW solar basis/scope unresolved; both cite 3,935 MWh storage. Do not infer AC/DC reconciliation or project ROI. Retain reconciliation gap. |

Prior source checkpoints and unfinished source partitions remain for retry; no inference that this selection completes them. This run advances the narrow P.O.17/Order source and implementation partitions only. Wave interval data, Egypt capacity reconciliation and other pending regulatory/operational gaps remain open.

## Repository and capability reuse

Base energy-agents main `93aca7194007fde19afef86ab2a8c6f9b76568c4`; EDI main `f4751cccf55ce444e965657841b8e10d517d6436`, unchanged at refresh. No AGENTS.md found. Reused the verified architecture, finance RoleSpec, orchestrator, digest, gallery and validation workflow. Professional-role/EDI-awareness status remains resolved: #2/#21/#22 merged into main; #3 merged into the earlier professional-role branch. Seven existing case PRs #39–#45 are unchanged with five successful validation checks each and no submitted reviews; no branch is edited here. The morning tolling case #45 is distinct and remains open.

An isolated task branch starts at main. Git HTTPS refresh hit a certificate-chain error; the authorized GitHub connector verified the exact current main SHA, already present locally. No TLS verification was disabled. Publication uses authorized connector Git objects and one branch publication after local validation.

Refreshed EDI's source-derived reliability catalogue entry at the pinned commit: `methods/src/energy_methods/reliability_algorithms.py`, blob `13ddd480e6f3f4b86b93cf10aa6193b51b850c05`. Its `repairable_availability` uses a two-state Markov expectation, calendar-hour failure/repair rates and kW energy at risk. Those outputs cannot certify declared unavailability in MW. The explicit `edi_context()` metadata adapter records this boundary, versions, dependencies and licensing. No EDI prediction is executed, no scientific method is copied, and no new agent is introduced.

## Business decision and economics

Potential payer: standalone BESS developer, lender or project-finance adviser buying a documented regulatory-model audit. Decision: whether a proposed capacity-exposure calculation uses the correct evidence, aggregation and price basis before financial-model acceptance. Commercial fees, delivery costs and willingness to pay are unknown.

Baseline errors: substitute dispatched MW for available MW, or average clipped hourly shortfalls. Intervention: calculate annual mean net capacity less declared unavailability in the stipulated stress hours, then apply `min(0, Pdisp - Psub) * PrecioMS * 1.2`. Own award price sets gross remuneration; auction mean price sets this signed obligation. No implicit deduction cap is added. No claim of physical operating improvement or actual recovered money.

Synthetic full-year 2027 example: net capacity 25 MW; assumed awarded firm capacity 20 MW; own price EUR60,000/firm-MW/year; auction mean EUR50,000/firm-MW/year. The complete hypothetical histogram has 380 hours at 22 MW available/5 MW dispatched plus 58 hours at zero, totalling 438 hours (5% of the year). These are not measurements, published awards, an official stress calendar or an inferred firmness coefficient.

| Modelled quantity | Result |
| --- | ---: |
| Mean available MW | 19.086758 |
| Mean dispatched MW | 4.337900 |
| Annual gross remuneration | EUR1,200,000.00 |
| Signed availability obligation | EUR−54,794.52 |
| Gross less availability deduction only | EUR1,145,205.48 |
| Incorrect dispatch-based deduction | EUR939,726.03 |
| Dispatch-basis overstatement | EUR884,931.51 |
| Incorrect hourly-clipped deduction | EUR158,904.11 |
| Hourly-clipping overstatement | EUR104,109.59 |

Units/currency/horizon are explicit; calculations use Decimal and round only displayed monetary results. The gallery varies fully unavailable stress hours from 0 to 100 out of 438, holding 22 MW availability in the remaining hours. This is scenario sensitivity, not quantified forecast uncertainty. No probabilities are fabricated.

Only Article 27(a) is implemented. Activation, tests, disqualification, guarantees, other obligations, tax, costs, financing and actual payment timing are excluded. Results are not total settlement, profit or a cash forecast. No dispatch/state-of-charge model, hybrid/demand treatment, partial service year or actual eligibility certification. Human technical/legal review remains necessary. The source's test-penalty provisions were inspected but not silently added to this narrow calculation.

## Reusable workflow and reproduction

`data/capacity/skill.json` saves the actual user request, role mandates, schemas, permitted tools, evidence requirements, handoffs, output contract and acceptance criteria. Evidence validation -> existing project-finance role -> exact recomputation against frozen inputs. Invalid evidence blocks finance; stale/modified reports fail. Recomputation is consistency checking, not independent review. There is no authority for trades, physical controls, contracts, settlement approval or third-party messages.

The workflow is scripted, offline and key-free. Direct deterministic/workflow parity is verified, not an agent-benefit benchmark. No LLM executed; token use, LLM cost and latency remain unknown. Inputs, reports, workflow trace, prompts and EDI metadata export to JSON; gallery adds a comparison chart and sensitivity curve.

```bash
python -m pip install -e '.[dev,docs,quantum,mcp]' pandas
python -m pip install --no-deps --require-hashes -r requirements/operations.txt
energy-agents-capacity --output outputs/capacity
python -m pytest tests/test_capacity.py
ruff check .
python -m pytest -q -rs
python -m build
MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html
```

Full optional backend validation additionally needs the quantum-hybrid dependencies and CPU Torch. Core audit requires only Python's standard library. Optional live work is manual source/amendment verification; no live account or operational actions are supported. `--case path.json` accepts only explicitly synthetic inputs under the documented contract.

## Validation and publication

Validation results are finalized below before the single branch publication. [Focused case PR lookup](https://github.com/julianascencio/energy-agents/pulls?q=is%3Apr+head%3Ascheduled%2Fcapacity-availability-20261222-pm) resolves the new PR. Its numbered link and exact-head hosted status are recorded in the PR body/provider result, avoiding a second source push just to insert the PR number. No current authorized integration claim or independent approval was found. Missing gates are not treated as passes. No merge or deployment is claimed.

Executed local validation on 22 December: **892 tests passed, zero skipped**, including all 48 new calculation, evidence, input, permission and handoff tests. Ruff and whitespace checks passed. Wheel and sdist built; a fresh isolated wheel installation ran the key-free CLI outside the checkout and exactly matched the source report (input SHA-256 `70ae51c44a9320fb8b30f3b350e95c7ab309cd94f1763d23471ced2508083bd0`). Strict full Sphinx/gallery build succeeded without warnings. Inspected the comparison/sensitivity chart and generated numeric output. One unrelated installed AnyIO/pytest deprecation warning appeared in the test run; no skipped tests or failed checks were counted as passes.

Prepublication refresh confirmed unchanged main and all seven existing PR heads. GitHub rulesets returned an empty list; branch-protection access returned HTTP 403 (integration lacks access), so protection requirements are not asserted known. Hosted checks on the new exact head remain to be verified after publication and are recorded separately in the provider result/PR body. No current integration claim or submitted independent approval was found. This source checkpoint does not advance merge or deployment.
