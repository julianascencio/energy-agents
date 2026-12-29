# 2026-12-29 — Commissioning revenue eligibility

The selected case extends the existing commissioning workflow with a fixed, evidence-labelled revenue start gate. It closes the gap between physical completion and entitlement to the single modelled revenue stream. No new professional agent or personal ChatGPT skill is created.

## Sources and selection

Primary sources read on 29 December 2026, following the 28 December source checkpoint:

| Candidate | Publication / event | Selection decision |
| --- | --- | --- |
| [Fervo commissioning announcement](https://ir.fervoenergy.com/news-releases/news-release-details/fervo-energy-hits-another-landmark-milestone-cape-station) | Published 28 December; reported COD 23 December; PPA revenue starts 1 January 2027 | Selected: directly motivates a missing eligibility boundary. Issuer statement, not an independently verified contract or our field validation. |
| [Kenon/OPC Ramat Beka filing](https://www.sec.gov/Archives/edgar/data/1611005/000117891326005875/exhibit_99-1.htm) | Published 28 December; agreement reported as entered, no separate execution date supplied | EPC effectiveness remains conditional; milestone dates/amounts undisclosed. Retain the cash-schedule gap. |
| [Zelestra Bolt announcement](https://zelestra.energy/en/news/zelestra-bolt-bess-tolling-agreement-germany) | Published 28 December; signing/start announced, separate signing date absent | Physical tolling fees and allocation terms unavailable; do not infer value from capacity. |
| [DOE public-inspection page](https://www.federalregister.gov/public-inspection/2026-26453/securing-the-united-states-bulk-power-system) | Page still marked unpublished proposed rule, scheduled for 29 December at this run's check | Freshness check completed; final publication and full PDF review remain pending. No enacted-rule claim. |

The first three candidates fall within 72 hours. Reused earlier solar/wind/hydro/grid/building/data-centre research rather than repeating unchanged partitions. No claim that these stories are trending. Fervo-specific tariffs, costs and early-energy receipts are unknown and are not invented. The public announcement supplies context only.

## Business decision and economics

Buyer: developer, asset owner, EPC manager or infrastructure investor. Offering: an auditable commissioning schedule and commercial-eligibility review, with the Project Controls Engineer supported by commissioning and commercial input owners. Decision: whether a conditional resource purchase creates enough eligible contribution to cover its cost. KPI: incremental expected contribution brought forward less acceleration cost, EUR over the early-operation window. No customer fee or realised saving is claimed.

All example inputs are synthetic: 10 MW, 90% capacity factor, 100% availability, EUR 70/MWh price, EUR 10/MWh variable cost; EUR 50,000 crew option and budget. Physical completion moves from day 30 to 21, but the gate is day 30. Nine physical days / 1,944 MWh of potential energy yield zero eligible days / MWh. Gross incremental PPA contribution is EUR 0; the crew's net benefit is EUR -50,000. No action (EUR 0) wins. An explicitly erroneous ungated counterfactual gives EUR 66,640 net. That discrepancy is not demonstrated customer savings or agent superiority.

Gate sensitivity: day 0 or 21 gives EUR 66,640 crew net; day 25 gives EUR 14,800; day 30 or 35 gives EUR -50,000. Price sensitivity is also exported. At the reference gate no positive price creates eligible days. One fixed stream/end date, constant output/price and an elapsed-day origin are assumptions. Early merchant/test-energy receipts, finance, penalties, tax, discounting, partial COD and resource/weather constraints are excluded. Minimum durations require qualified engineering acceptance; no test scope is waived.

## Reusable capability and evidence

- `src/energy_agents/commissioning.py`: provenance-checked gate, eligible interval arithmetic, separate physical/eligible outputs, exact replay, metadata adapter, counterfactual and sensitivity export; existing wind results preserved.
- `src/energy_agents/data/commissioning/skill.json` version 2.0.0: actual user/system prompts, input/output contracts, immutable commercial gate handoff, allowlist and acceptance criteria.
- `revenue_start_case.json`: complete labelled fixture and primary source metadata; `edi_capabilities.json`: bounded source-derived catalogue.
- `examples/project_delivery/plot_commissioning_revenue_start.py` and Sphinx guide: runnable key-free gallery, comparison table and sensitivity chart.
- `tests/test_commissioning_revenue_start.py`: independent hand arithmetic, boundaries/fractional dates, invalid inputs/evidence, negative margins, budget retention, context tampering, forbidden tools and reproducible export hashes.

EDI main `dce537aa8a57357b907b66022c95cdd1e32437c0` consulted; finance blobs unchanged from the verified catalogue. Annual wind finance was re-read. Its annual USD cash cover and BESS annual/monthly finance do not implement daily revenue eligibility. `commissioning.edi_context()` exposes only pinned metadata; no EDI finance execution or unused dependency is claimed. Licence/version/dependencies are recorded in the catalogue. Existing repository code supplies the schedule enumeration and permission-limited runner.

The runner is scripted and numerically identical to direct deterministic execution. LLM runs, cost, tokens and latency are unknown/not measured. Upstream human evidence approval and downstream execution approval are required handoffs, not simulated completed reviews.

## Reproduction and publication

```bash
python -m pip install -e ".[dev,docs,quantum]"
energy-agents-commissioning --case revenue-start --output outputs/revenue_start
python examples/project_delivery/plot_commissioning_revenue_start.py
python -m pytest tests/test_commissioning.py tests/test_commissioning_revenue_start.py
ruff check .
python -m build
# Whole-site build also needs the pinned EDI operations backend used by CI:
python -m pip install --no-deps --only-binary=:all: --require-hashes -r requirements/operations.txt
MPLBACKEND=Agg sphinx-build -E -a -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html
```

[Case pull request (exact branch filter)](https://github.com/julianascencio/energy-agents/pulls?q=is%3Apr+head%3Afeat%2Fcommissioning-revenue-gate-20261229).
Branch: `feat/commissioning-revenue-gate-20261229`, based on `b2705fb8be6a5e22322d9f686eaa149e778f8916`. This stable PR lookup lets the complete validated batch be published once without guessing a PR number. The provider result and PR body record the resolved PR URL, exact head and current CI status after publication.

Prior status resolved: role work #2/#21/#22 is integrated; #3 merged into the historical role branch. Earlier cases #40–50 were integrated by #51 on 28 December. No open PR was present at initial inspection; no existing worker branch was modified. Current company state had no active integration claim. This run does not merge or deploy without the required exact-head evidence and claim.

## Validation and resume checkpoint

Local validation: 1,394 tests passed with no skips after installing optional test backends (including 47 commissioning tests); Ruff and whitespace checks passed; strict Sphinx/gallery build passed; chart and generated results inspected; wheel and source distributions built; clean installed-wheel CLI reproduced the exact export hashes. No live LLM run, independent external review, release or deployment occurred. Hosted checks/reviews must be verified on the published head and cannot be inferred from local results or prior green runs.

Completed source partitions: selected issuer page; Ramat Beka filing; Bolt page; DOE public-inspection status. Reused unchanged EDI catalogue and merged prior cases. Preserve pending items: DOE final publication/full PDF, Ramat Beka milestone amounts, Bolt fee/settlement terms, Tokyo Century guarantee PDF, Hunan project-specific allocations, NISE conflicting deadline, French ruling/Hidroelectrica document gaps, and primary confirmation of the newly surfaced 29 December REC green-loan report. EPCG remains at verified pages 1, 3, 5–6, 9–28; pages 2, 4, 7–8, 29–36, English comparison and current approvals are still unprocessed. No checkpoint is advanced for those gaps. The new implementation checkpoint advances only after successful publication; any failed checks or missing integration claim remain for retry.
