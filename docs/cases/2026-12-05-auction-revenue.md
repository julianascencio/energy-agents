# 5 December 2026 — Brazilian battery auction fixed-revenue interpretation

## Selection and evidence checkpoint

Selected the **4 December 2026 LRCAP Armazenamento auction**: event and CCEE result publication both 4 December, source rows verified again 5 December. [ANEEL's announcement](https://www.gov.br/aneel/pt-br/assuntos/noticias/2026/leilao-de-baterias-realizado-hoje-contrata-824-mw-em-baterias-e-preve-r-5-51-bilhoes-em-investimentos) is dated 4 December 16:03 and reports 824.24 MW across 24 projects, subject to qualification. This case uses only two published rows, not an auction-wide estimate. No trending claim.

The unfinished source checkpoint from 4 December contained the CCEE seller summary and the consolidated MME rule. Both were reused, with a due result refresh. The numerical source is [CCEE's all-seller table](https://leilaopublico.ccee.org.br/LRCAP/ResumoVendedor.aspx?q=YrUpM5RudAXEuTlTUlHoGw%3D%3D), not the separate final-report view which can show a selected seller. A direct web open intermittently failed on 5 December; search retrieval exposed the dated rows and headers and confirmed both fixture rows. The [MME consolidated Portaria 136/2026](https://www.gov.br/mme/pt-br/acesso-a-informacao/legislacao/portarias/2026/portaria-normativa-mme-n-136-2026.pdf) was inspected: issued 1 June, published 3 June, current consolidated content consulted 5 December. Annex I Article 2 paragraph 12 gives the price formula; Article 5 addresses payment reductions. Old consultation drafts are not used.

Compared alternatives:

| Candidate | Event/publication evidence | Decision |
| --- | --- | --- |
| Brazil auction, 4 December | CCEE result rows and ANEEL release, both 4 December | Selected: real numerical evidence, material interpretation risk and a small reusable audit. Distinct from existing NYSERDA bid-preparation spending case. |
| [Verse DSX Flex demonstration](https://verse.inc/newsroom/nvidia-dsx-flex), 1 December | Company release 1 December describes a completed physical battery demonstration; exact test timestamp not supplied | Primary announcement, but no independently measured costs/latencies or economic traces. Existing nonfirm-service cases overlap. Retain the already verified DSX schema checkpoint for a later adapter; no execution claimed. |
| [TGREDCO solar/BESS microgrids tender 751919](https://tgredco.telangana.gov.in/Updates_2026/TenderConsolidationView_751919.pdf), 1 December | Notice dated and document uploaded 1 December; bid opening period starts 5 December. Secondary coverage dated 2 December is not the event date. | Primary procurement document now resolved. Useful hybrid/solar access case, but overlaps bid/guarantee workflows and requires site costs and load profiles. Retain for later consideration. |

Search also surfaced 5 December commissioning and conditional-acquisition coverage, without stronger primary economic evidence. Recent research spans storage, grids, data centres and solar hybrids; prior gallery covers wind, markets, buildings and hydro context. No case is forced for an unrepresented technology.

## Repository and capability reuse

Base energy-agents main `02130676bf97949840b9bb716457cf6686b097bc`; no AGENTS.md found. Inspected architecture, existing finance role, orchestrator, case histories, gallery, tests, package and quality/documentation workflows. Fresh PR reads confirm #2, #21 and #22 merged into main; #3 merged into `feat/professional-role-pv-operations`, not main. The professional-role and EDI awareness work are not treated as open tasks. The unrelated shared-connection case remains open as [PR35](https://github.com/julianascencio/energy-agents/pull/35), head `2fc604b8d1262142d0a67ac3a02383652c833007`, and is not edited here.

Current EDI main `c0b71c24cce5cb9244b7d7295cdd40643078c0e4` was inspected at `data-retrieval/src/energy_data_retrieval/bess_catalogue/catalogue.py`. Its SHA256 remains `9393c255779be4d04973d2d52aed7f12cbdd68eb2200c1f67865a0afbd95dd84`, matching the previously reviewed bid catalogue. Reuse unchanged capability knowledge: project identity, provenance, MW/MWh bases and duplicate checks. The upstream catalogue does not implement auction locational price normalization. `edi_context()` is an explicit bounded metadata adapter, with pinned source and dependencies in `data/award/edi_capabilities.json`; no EDI code is imported, vendored or executed by this case. No new professional agent or duplicate scientific method is introduced.

## Customer, decision and economic KPI

Potential buyer: a battery developer, lender or investment committee procuring an evidence-backed auction revenue reconciliation service. Professional role: existing project-finance analyst. Decision supported: whether an auction table's fixed-revenue interpretation reconciles before it enters a financial model. Commercial offering: a review report plus input/provenance checks, not a trading or eligibility service. Demand, pricing, delivery cost and willingness to pay are unknown; no ROI claim.

Baseline: multiply the published selection index by offered MW. Intervention: undo the explicitly sourced locational factor (`RF = Pdisp * MW / beta`), compare against reported annual fixed revenue and 15-year table total, and flag material discrepancies. Decimal strings avoid binary-float cents errors; propagation of displayed-price rounding avoids false alarms. Capacity basis and beta cannot be silently inferred.

Observed inputs (CCEE snapshot; BRL and MW):

| Project | Offered MW | Pdisp BRL/MW/year | Beta | Reported annual RF BRL | Years |
| --- | ---: | ---: | ---: | ---: | ---: |
| Aracati B02 | 50.000 | 759,114.00 | 0.90 | 42,173,000.00 | 15 |
| Aracati B03 | 90.000 | 762,300.00 | 0.90 | 76,230,000.00 | 15 |

Calculated baseline R$106,562,700/year versus reconstructed and reported R$118,403,000/year. **Interpretation gap R$11,840,300/year**, 10% of reported annual RF. This is not incremental revenue, recovered money, avoided actual loss or realised customer benefit. The unindexed, undiscounted term sum is R$1,776,045,000; not NPV. Source amounts are observations; arithmetic is calculated. No synthetic source observations are substituted.

Gallery sensitivity is explicitly hypothetical: uniform payment reductions 0%, 5%, 10%, 15%, 20% on the reported base produce R$118.403m, R$112.48285m, R$106.5627m, R$100.64255m and R$94.7224m/year. It is not the actual performance-deduction formula. Indexation, taxes, costs, operating performance and discounting are excluded. Results remain provisional pending ANEEL qualification. No merchant income is stacked onto CRCAP revenue. Human financial/legal review is required before use in a decision.

## Reusable workflow and reproduction

Actual prompts, mandates, schema, allowed tools, handoffs, output contract and acceptance live in `src/energy_agents/data/award/skill.json`, version 1.0.0. This is a repository capability, not a personal skill. Evidence validation -> existing finance role -> deterministic recomputation. Original input hashes and full report equality bind handoffs; source text is data, never tool authority. Arithmetic verification is not independent review.

The default workflow is deterministic and key-free. Direct calculation and routed workflow must match. No LLM executed and no agent advantage is claimed; LLM token/cost/latency values are unknown. No trades, purchases, contracts, messages, live retrieval or physical controls are supported. Optional planner injection only chooses ready tasks under the same runtime gates.

```bash
python -m pip install -e '.[dev,docs,quantum,mcp]'
python -m pip install --no-deps --only-binary=:all: --require-hashes -r requirements/operations.txt
energy-agents-award --output outputs/auction_revenue
python examples/business/plot_auction_revenue.py
python -m pytest tests/test_award.py
ruff check .
python -m build
MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html
```

Full optional-test environment additionally installs pandas, CPU torch and the `quantum-hybrid` extra. These are unrelated to the standard-library audit. CLI exports inputs, report, workflow and capability metadata. For refreshed observations, manually verify source rows/dates, retain provenance and pass `--case path.json`; there is no automated live source verifier.

## Validation and publication

Validation results are finalized below before the single branch publication. The stable [case PR lookup](https://github.com/julianascencio/energy-agents/pulls?q=is%3Apr+head%3Acase%2F20261205-auction-revenue-audit) resolves the focused PR once created; the exact numbered URL, final-head hosted checks and merge status are recorded in the provider result/PR body. No second source push is used merely to insert the assigned PR number.

Source inspection checkpoints are completed. DSX adapter execution and TGREDCO case implementation remain unprocessed. The auction implementation is complete only to the extent of the validation/publication evidence below; pending checks, review or integration must not be inferred to have passed.

Executed local validation on 5 December: **748 tests passed, zero skipped**, including all 42 new audit tests and the optional quantum/backend and EDI integration tests. Initial missing optional packages were installed and the full suite rerun; earlier skip results are not counted as passes. Ruff and whitespace checks passed. Wheel and sdist built; a fresh isolated wheel installation ran the offline CLI outside the checkout with no dependencies or keys. Strict full Sphinx/gallery build passed after correcting a title underline. The generated numerical table and two-panel plot were inspected. No live LLM or field benchmark was performed.

Hosted checks must be verified against the published exact head; local success does not imply CI success. No active authorized company integration claim was found. Branch-protection read returned HTTP 403 (integration lacks access), and no independent review is asserted. Those are merge gates, not reasons to abandon the authorized implementation and PR publication. No merge or deployment occurred during preparation.
