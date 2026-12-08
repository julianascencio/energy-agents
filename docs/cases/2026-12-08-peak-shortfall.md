# 8 December 2026 — SECI monthly peak-shortfall exposure

## Selection and evidence checkpoint

Resumed the 7 December checkpoint: RfS retrieval/identity already completed, substantive penalty partition still pending. Selected the [SECI tender published 7 December](https://www.seci.co.in/tender-details/Y2J2), following its 5 December NIT. Reviewed RfS section 8.2 and Annexure G and retrieved the 83-page standard PPA, reviewing article 4.4.1(b) and adjacent performance provisions. Source URLs, PDF hashes and dates are in `src/energy_agents/data/peak_shortfall/evidence.json`. Only this narrow penalty partition is complete. Full PPA/PSA, amendments, exclusions, signed terms and portal-precedence verification remain pending. A downloaded document is not a complete legal review.

Fresh comparisons: 7 December reporting on China's grid-connection deadlines and Panama's renewable/storage auction lacked verified operative primary rules in this run; keep those as research candidates. 8 December Remixpoint battery coverage describes a 3 December event and provides no verified new settlement inputs. RWE Thor installation and R.Power/Statkraft cases from the prior checkpoint still overlap existing capabilities or lack commercial terms. No trending claim. SECI's explicit worked illustration provides the strongest reproducible numerical acceptance target and distinct contract-audit capability.

Main remains `02130676bf97949840b9bb716457cf6686b097bc`; EDI remains `c0b71c24cce5cb9244b7d7295cdd40643078c0e4`. Reused unchanged professional-role and EDI-awareness checkpoint (#2/#21/#22 merged; #3 merged into prior role branch). No AGENTS.md found. Open PR35/36/37 heads remain unchanged; this case is distinct and based on main, without importing their unfinished code. Reused project-finance role, orchestrator and digest. Existing firm-supply method handles physical deficits, not this monthly contractual threshold. EDI hybrid-dispatch metadata is reused at its verified commit; the adapter is explicitly metadata-only, with no EDI execution or new agent.

## Business decision and economics

Customer/payer: solar+BESS developer, lender or project-finance adviser auditing proposed penalty reserves. Decision: does annual aggregation understate exposure that must be calculated per billing month and buying entity? Intervention: replace the incorrect period-pooling baseline with the scoped monthly calculation and provide an auditable handoff. Commercial offering: contract-exposure review; willingness to pay, delivery cost and fee are unknown. No commercial ROI or avoided cash loss is claimed.

The published Annexure G illustration uses 100 MW, four hours/day, a non-leap year and an assumed INR2.75/kWh tariff. These are hypothetical published inputs, not observations or an awarded price. Reproduced penalties: January INR1,402,500; March INR577,500; June INR825,000; October INR1,402,500. Total INR4,207,500 (42.075 lakh). Incorrect annual pooling gives zero, understating the illustrated obligation by INR4,207,500. This is accounting exposure, not revenue uplift or realised savings. Other fees, taxes and penalties are excluded. Tariff sensitivity is synthetic, fixed deliveries, and linear; it does not quantify actual operational uncertainty.

## Capability, prompts and boundaries

`business/peak_shortfall.py` validates buyer/month uniqueness, finite bounded decimal quantities, pinned source provenance, delivery basis and unverified settlement status. Changed illustrations must be synthetic. It computes each buyer/month separately, preserving surplus isolation. It accepts preclassified monthly peak deliveries, not hourly time-series or generation forecasts. Full contractual applicability and completeness remain human-review inputs.

`data/peak_shortfall/skill.json` saves the reusable request, mandates, schema, tools, evidence gates, handoffs, output contract and acceptance. Evidence -> finance -> recomputation binds the report to original inputs. Recomputation is not independent review. Permissions do not include bids, trades, settlement approval, contacts or physical controls. No LLM executed; tokens, latency and cost unknown. Direct deterministic/workflow parity is verified, not agent superiority. Gallery includes monthly penalty bars, a numerical table through CLI output, and tariff sensitivity.

## Reproduction

```bash
python -m pip install -e '.[dev,docs,quantum,mcp]' pandas
python -m pip install --no-deps --require-hashes -r requirements/operations.txt
energy-agents-peak-shortfall --output outputs/peak_shortfall
python -m pytest tests/test_peak_shortfall.py
ruff check .
python -m pytest -q -rs
python -m build
MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html
```

Core path is offline, key-free and standard-library-only. Optional Qiskit/Torch tests require those extras; dedicated hosted backend CI remains expected. Inputs, workflow and metadata export to JSON. No live execution implied.

Publication: [focused PR lookup](https://github.com/julianascencio/energy-agents/pulls?q=is%3Apr+head%3Acase%2F20261208-peak-shortfall-audit). Numbered PR link and exact-head CI evidence are recorded in its body and provider result after the single source push. No merge without current integration claim and independent evidence gates. Prior Synergy incorporated-terms/customer evidence and Philippine ESS gaps remain pending.

## Validation

728 local tests passed, including 27 focused cases; five optional Qiskit/Torch tests skipped locally. Ruff, sdist/wheel and the clean strict full documentation/gallery build passed. Initial title-underlining warnings and stale prior-branch generated output were corrected before publication. Inspected the rendered monthly bars and sensitivity chart; reran the installed CLI and verified INR4,207,500 exposure and zero incorrect pooled baseline. Built wheel module bytes match validated source. Dedicated hosted backend validation remains required; final exact-head status is recorded after publication. No authorised integration claim or independent approval was found; branch-protection access returns HTTP 403. No merge or deployment.

## 8 December evening — applicability partition

GitHub now confirms PR #38 merged at 11:36:32 UTC, merge commit `93aca7194007fde19afef86ab2a8c6f9b76568c4`; PR #37 merged at 11:33:53 UTC, merge commit `2cb1cc9acf31de1f0ec39173950b0d41e6192227`. These are observed external merge events, not merges executed by this run; deployment is unverified. No open PRs remained at inspection. This follow-up starts from current main in an isolated task branch, not from an assumed unfinished PR.

Reviewed the previously unprocessed applicability partition of the pinned standard PPA: article 4.4.4 and articles 11.3–11.5. Qualifying force-majeure relief can disapply penalties, with qualification, exclusions and notice provisions. No factual claim is adjudicated here. Version 1.1 therefore requires an explicit no-relief modelling assumption and blocks missing, pending or claimed relief before finance executes. The report now marks liability as undetermined. This prevents a model result being mistaken for an unconditional obligation; it does not calculate exemption amounts. Existing 1.0 custom inputs require explicit migration. The reference economic result remains INR4,207,500 versus zero incorrect annual pooling, using the published hypothetical tariff and deliveries. The buyer, commercial offering, cost uncertainty and no-realised-benefit limitations above remain applicable.

Fresh comparisons: [H2Datacenter primary project description](https://www.exportinitiative-umweltschutz.de/en/projects/h2datacenter/) and [UCSC's 2 December announcement](https://ucsc.cl/medios-ucsc/noticias/2026/12/ucsc-participa-en-piloto-en-chile-que-evaluara-hidrogeno-verde-para-descarbonizar-data-centers/) describe an October 2026–September 2029 pilot, not newly measured economic results. The 8 December press coverage is not a new project start or demonstrated diesel-replacement benefit. The [8 December Solarworld exchange filing](https://nsearchives.nseindia.in/corporate/SUNSHINE123_08122026130305_IntimationReceiptofWOEPC200MW.pdf) concerns an up-to-200-MW EPC work order; no verified margin or cost baseline is used here. Reviewed the [one-page pre-bid notice posted 8 December](https://www.seci.co.in/uploads/tenders/corrigendums/Pre-Bid_meeting_notification56.pdf): it concerns meeting logistics and submission dates, not a revision to the scoped penalty calculation. No separate speculative case selected; this run completes a material evidence boundary in the recent SECI case.

EDI main advanced to `f4751cccf55ce444e965657841b8e10d517d6436`. Re-read its `methods/src/energy_methods/hybrid_dispatch.py`: it still provides illustrative energy balancing, not contractual relief or verified buyer deliveries. Refreshed the bounded metadata catalogue at that commit; no method execution, connector duplication or new agent. No AGENTS.md found. Existing role/awareness status is unchanged. Current company state shows no authorized integration claim for this task.

Prompts/schema, evidence section list, reference input, report contract, gallery annotation and tests now carry the applicability boundary. Only this narrow partition advances; complete contract/PSA/portal precedence, amendments, signed-customer facts, Synergy incorporated terms and Philippine ESS evidence remain unresolved. Reproduction commands above remain valid. Follow-up [PR lookup](https://github.com/julianascencio/energy-agents/pulls?q=is%3Apr+head%3Acase%2F20261208-peak-applicability); numbered PR and exact-head checks follow in the PR body/provider record after one source publication.

Evening validation: 847 tests passed (35 focused), five optional Qiskit/Torch tests skipped locally. Ruff, sdist/wheel and strict full Sphinx/gallery builds passed after correcting a title underline. Inspected rendered applicability notes and CLI output; verified built wheel module bytes. The arithmetic result is unchanged and the output explicitly denies determined liability. Hosted checks on the final commit are recorded in the PR/provider record. One source push; no merge or deployment by this run.
