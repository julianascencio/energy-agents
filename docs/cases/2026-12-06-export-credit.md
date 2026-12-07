# 6 December 2026 — Solar export bill-credit audit

## Selection and checkpoints

Selected the [WA Government Solar Export Rewards announcement](https://www.wa.gov.au/government/media-statements/Cook%20Labor%20Government/WA-households-to-benefit-from-new-Solar-Export-Rewards-program--20261201), published 1 December, with a [State of Energy republication on 3 December](https://stateofenergy.wa.gov.au/news/wa-households-to-benefit-from-new-solar-export-rewards-program) and new secondary coverage on 6 December. The event is not relabelled 6 December. Expanded to the permitted seven-day window: this provides public rates and a small, distinct customer-benefit audit, rather than another generic storage project announcement. No trending claim.

The published rates are 5 cents/kWh peak and 1.5 cents/kWh off-peak. Only the rate facts and phased pilot description are used. Direct retrieval of https://www.synergy.net.au/solarexportrewards failed; retailer terms, clock windows, eligibility and connection permissions are not verified. The input contract explicitly keeps these unresolved, accepts user-classified bins and cannot authorize customer enrolment. No guessed tariff clock is implemented.

Compared the [Ofgem 4 December final LDES decision](https://consult.ofgem.gov.uk/energy-generation/ldes-window-1-minded-to-decision/supporting_documents/window-1-ldes-final-decisionpdf): substantive hydro/battery/grid investment news, but the prior inspection found conditional awards and subsequent project-specific implementation/financing requirements; do not model them as guaranteed revenues. The Philippine Resolution 41/2026 source checkpoint still needs complete operative-rule/effectivity verification. The 6 December AI/solar research-review coverage offers no new directly tested customer economics. DSX and TGREDCO remain unimplemented; their previous discovery is not counted as execution.

## Repository and upstream reuse

Refreshed energy-agents main `02130676bf97949840b9bb716457cf6686b097bc` and EDI main `c0b71c24cce5cb9244b7d7295cdd40643078c0e4`; both unchanged. Existing professional-role/EDI-awareness status from the verified checkpoint is reused (#2/#21/#22 merged into main; #3 merged into the professional-role branch). No AGENTS.md found in the fresh checkout. Inspected existing finance/nonfirm tools, orchestrator, case history, gallery and CI; PR35 and PR36 are different unfinished cases and their heads remain unchanged. No duplicate PR is created for either.

Fetched current `methods/src/energy_methods/hybrid_dispatch.py`: `simulate_hybrid` performs MW/MWh balancing, renewable-only charging, and served/curtailed/unserved energy. It cannot certify payable exports. The new bounded `edi_context` adapter exposes only versioned capability metadata; no upstream code or scientific method is copied and no EDI execution claimed. Reuses existing project-finance role, input digest and dependency-aware orchestrator. No new agent.

## Business case and actual reusable capability

Potential buyer: solar installation business or household-energy adviser offering an evidence-backed benefit estimate and bill-credit review. Decision: whether a quoted export-credit benefit reconciles with the rate mix and assumed incremental cost. Commercial willingness to pay, delivery cost and actual customer benefit are unknown. This is a proposed advisory offering, not an enrolment or equipment-sales recommendation.

The reference inputs are synthetic: one year, 800 peak exported kWh and 3,200 off-peak exported kWh, AUD60 incremental monitoring/participation cost (an assumption, not a published fee). Baseline: zero export credit. Correct conditional gross credit: AUD88. An all-peak-rate quote would produce AUD200, an AUD112 overstatement. Conditional net increment: AUD28; break-even incremental cost: AUD88. No annualisation, physical shifting, battery arbitrage, import-bill savings, tax or investment return is inferred. Rates are observed announcement facts; quantities/costs are assumptions; outputs are calculations, not realised savings.

Sensitivity keeps total exports at 4,000 kWh and varies assumed peak share from 0 to 1. Gross credit spans AUD60–200/year and conditional net spans AUD0–140 after the assumed cost. A separate zero-export test demonstrates negative net value. No claim that these allocations are physically achievable.

`data/export_credit/skill.json` version 1.0.0 saves the actual user request, mandates, input contract, allowed/prohibited tools, evidence requirements, handoffs, outputs and acceptance. Evidence -> finance -> full recomputation preserves original input identity. Invalid evidence blocks downstream work. This arithmetic gate is not independent review. Default execution is deterministic and key-free; parity with direct calculation is tested, not claimed as agent superiority. No LLM executed; tokens/model cost/latency unknown.

## Reproduction and publication

```bash
python -m pip install -e '.[dev,docs,quantum,mcp]' pandas
python -m pip install --no-deps --require-hashes -r requirements/operations.txt
energy-agents-export-credit --output outputs/export_credit
python -m pytest
ruff check .
python -m build
MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html
```

The core CLI has no third-party dependency. Optional backend tests additionally require the quantum-hybrid extra and CPU torch. Inputs, complete workflow/report, input hash and EDI metadata are exported. Source refresh is manual; no live account, credentials, controls, purchases, contracts or third-party communications are used.

Stable [focused PR lookup](https://github.com/julianascencio/energy-agents/pulls?q=is%3Apr+head%3Acase%2F20261206-export-credit-audit). The numbered PR URL and exact-head hosted check status are recorded in the PR body/provider result after the single source publication. No merge or deployment is implied by validation.

## Local validation

735 tests passed with optional backends installed; no skips (29 new focused tests). Ruff, sdist/wheel build and strict full Sphinx/gallery build passed. Inspected the rendered rate-mix sensitivity plot and generated economic output. Rebuilt the final wheel after the lint correction, verified its module bytes match source, then installed it in an isolated environment without dependencies and reproduced AUD88 gross/AUD28 conditional net. No LLM or field run was performed. Hosted checks remain subject to exact-head verification after publication; no current authorized integration claim or independent approval exists.

## 7 December 2026 evidence refresh

Continued [PR #37](https://github.com/julianascencio/energy-agents/pull/37) at unchanged head `e09cb91d3c19376c10ab3278c41311011e269eac`; no competing edit or active company claim was observed. Default branches and upstream capability commit remain unchanged. This batch updates documentation only; previous economic outputs and code validation remain applicable.

The [Synergy public program page](https://www.synergy.net.au/Your-home/Solar-battery-and-EV/Solar-Export-Rewards) became retrievable on 7 December. It confirms the advertised 3pm–9pm peak window and provides eligibility guidance. These are retrieval-date facts, not a newly dated announcement. The linked [full terms PDF](https://www.synergy.net.au/-/media/Documents/Terms-and-conditions/Synergy-Solar-Export-Rewards-terms-and-conditions.pdf) still failed retrieval. Public guidance review is complete; full terms review, customer eligibility and timestamp validation remain incomplete. No model or permission boundary changed.

New-source comparison: [SECI's 5 December NIT](https://www.seci.co.in/uploads/news/1796492998_NIT.pdf) announces a planned 6 GW/four-hour procurement and says the detailed RfS will be published on 7 December. Reviewed all five pages; the detailed document was not located in the inspected official listing/search. Retain final RfS, amendments and PPA interpretation for retry; do not borrow deadlines from the different 4 GW tender page hosting the notice. Existing bid-budget/guarantee capabilities are adjacent. [InCommodities' 3 December hybrid-PPA release](https://incommodities.com/news/maxsolar-signs-long-term-hybrid-ppa-incommodities-grossenwiehe-energy-infrastructure) confirms a positive-day-ahead-price delivery condition but omits pricing; the shared-connection case already covers adjacent settlement analysis. Energy Vault's 3 December R2 milestone overlaps commissioning capabilities and provides no quantified delay economics. No separate case or duplicate PR selected.

Checkpoint advances only for the public-page review and this documentation update. Full terms, Philippine ESS Annex A/effectivity evidence, and SECI final bidding documents remain pending. No new LLM run, realised benefit, merge or deployment.

Validation for this documentation batch: 730 tests passed; five optional Qiskit/Torch tests skipped locally (retained dedicated hosted backend check required). Ruff, sdist/wheel and strict full Sphinx/gallery build passed; generated evidence text and unchanged CLI results inspected. No new arithmetic test needed for documentation-only changes. Exact-head hosted status follows publication in PR #37.


## 7 December 2026 evening source checkpoint

Resumed PR #37 at `b155cb974798de03ea167b4c1714df3143df778a`. Main and EDI commits above remain unchanged; open PR35/36 remain distinct. No active competing worker or integration claim was observed in current company state. This documentation batch supersedes the earlier PDF-access failure without treating retrieval as customer validation.

Downloaded and reviewed the 17-page [Synergy terms PDF](https://www.synergy.net.au/-/media/Documents/Terms-and-conditions/Synergy-Solar-Export-Rewards-terms-and-conditions.pdf), version 1 dated 26 November 2026, on 7 December. SHA-256: `fef5fabc4d34c865fd275bc32349bd15a50340f28622a029f03dc20baa643912`. Product Details items 2–5 confirm the time windows and GST-exclusive rates; General Conditions 2.2 incorporates separate DEBS provisions including GST. Those incorporated documents and customer-specific eligibility remain unreviewed. The overview is not the operative contract. No timestamp classifier, tax calculation, enrolment or control capability is added. The AUD88 gross/AUD28 conditional net scenario uses the published rates without GST adjustments; the assumed AUD60 cost remains hypothetical. Final invoiced amounts are not established.

New-source comparison and retained partitions:

- [SECI tender SECI000301](https://www.seci.co.in/tender-details/Y2J2) now lists the detailed 24,000 MWh peak-supply procurement documents. Downloaded the [152-page RfS](https://www.seci.co.in/uploads/tenders/RfS_for_24000_MWh_Peak_Supply.pdf), SHA-256 `5ec7f91c33894621720a3a30aa75c8e417da20a8264cd91c2226f4a3321a8527`; verified its cover identifier `SECI/C&P/IPP/13/0015/26-27`, date 7 December 2026 and search code `SECI-2026-TN000039`. Retrieval and identification are complete; substantive RfS/PPA/PSA, precedence and amendment review remains pending. Do not substitute the earlier NIT or the different 4 GW tender's dates. No bid economics implemented from this discovery.
- RWE's [7 December Thor announcement](https://www.rwe.com/en/press/rwe-offshore-wind-gmbh/2026-12-07-thor-all-turbines-installed-at-denmarks-largest-offshore-wind-farm/) reports the final turbine installation on 6 December, with commissioning continuing. It overlaps existing commissioning capabilities and provides no verified incremental delay-cost inputs; no new case selected.
- Secondary reporting of new R.Power/Statkraft solar and battery agreements lacks verified contract pricing in this run. Retain primary commercial terms as a gap; no revenue assumptions promoted to observed evidence.

The selected business opportunity remains the existing benefit-quote audit for solar installers/advisers. Only the retailer-PDF retrieval/review and documentation partitions advance; incorporated terms, customer eligibility, meter/time-zone validation, Philippine ESS Annex A/effectivity, and substantive SECI documents remain pending. No new LLM run, agent-benefit claim or field validation. The reusable prompts, deterministic calculations, EDI metadata adapter and permission boundaries are unchanged.

Validation: Ruff passed; 730 tests passed and five optional Qiskit/Torch tests skipped locally. The sdist/wheel and strict full Sphinx/gallery builds passed. Inspected rendered GST/evidence notes and reran the CLI: AUD88 gross, AUD112 quote overstatement, AUD28 conditional net. The dedicated hosted quantum-backends check remains required. Publication uses one guarded non-force source update; final exact-head hosted checks are recorded in PR #37 and the provider result. No merge or deployment is implied.
