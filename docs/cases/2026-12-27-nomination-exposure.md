# Data-centre advance-nomination exposure — 27 December 2026

## Selection and evidence checkpoint

Selected the EPCG data-centre supply review reported on 24 December by [MINA](https://mina.news/article/epcg-otkazana-skup%C5%A1tina-akcionara-o-snabdijevanju-budu%C4%87eg-data-centra). Event and publication date: 24 December 2026, 22:20 local publication. This reports a company statement withdrawing the 11 January shareholder meeting. The official news page remains inaccessible; no approved/effective supply arrangement is asserted.

Newly recovered primary evidence: [EPCG-hosted framework PDF](https://back.epcg.com/storage/editor-uploads/V0rwx3reNTXvXAqNIZT50bqSS9EwyD7lrL4OyY3q.pdf), dated 15 December, 36 pages, retrieved 27 December. SHA-256 `114b61c2c5fcc9c3f34e5efbbb8dca4ef1dbb84d8386d5954f4757829668ae2b`. Visually reviewed pages 1, 3, 5-6, 9-14 and 28 after web text/screenshot retrieval failed; direct download succeeded. Advance nominations and signed deviations, rather than a hindsight hourly price election, make a reusable capability worthwhile. The remainder, controlling-language comparison, latest approvals and amendments remain unprocessed. Earlier discovery material described different page counts; this checkpoint is bound only to the actual downloaded 36-page hash. The PDF is not redistributed.

Alternatives compared:

| Candidate | Verified evidence and disposition |
| --- | --- |
| RWE Ashorne solar COD | [Issuer announcement](https://uk.rwe.com/press-and-news/2026-12-23-rwes-ashorne-solar-farm-in-warwickshire-reaches-commercial-operation/), 23 December: 49.9 MW and GBP 150,000 community funding. Within seven days, but no delivery/economic input sufficient to justify another commissioning case. |
| Hornsea 3 first power | [Issuer announcement](https://orsted.com/en/media/news/2026/12/first-power-generated-at-hornsea-3-worlds-biggest-offshore-wind-farm), 17 December 09:30 UTC, outside seven days despite a 26 December aggregator item. Not full commercial operation. |
| ING Energy Outlook 2027 | [Primary PDF](https://think.ing.com/uploads/reports/Energy_Outlook_-_2027.pdf), cover dated 10 December; outside window. No forecast treated as observation. |
| Mexico mixed-development awards | [CNE press index](https://www.gob.mx/cne/archivo/prensa) search result dated 23 December, while secondary reports say 24 December. Full primary retrieval failed. Preserve announcement/date/detail verification as a gap; not selected. |
| French S06/S10 contracts | Due freshness check found no verified new constitutional decision; official pending-cases page inaccessible. Prior DGEC letter remains conditional. Retain final legal status for retry. |
| IEEFA storage finance | Already implemented in PR #49 on 26 December; unchanged evidence reused, no duplicate case. |

Broader solar/wind/grid/buildings/hydro searches did not establish a stronger actionable new case. This is a bounded selection, not an exhaustive sector survey or a claim that the story is trending. Earlier unresolved Hidroelectrica feasibility/Scenariul 3 and other source gaps remain open, not silently marked processed.

## Business and implementation

Customer: a utility supply portfolio or commercial risk team. Decision: whether a large-load offer's volume and settlement exposure has been correctly priced before approval. Baseline: all delivered energy earns the fixed price. Intervention: an advisory signed-deviation audit with explicit costs and advance-timing gates. KPI: difference in modelled supplier contribution over the supplied hourly window, in nominal EUR. Plausible offering: a paid contract-data reconciliation/review service; no customer purchase or realised value is claimed.

One synthetic 100 MW phase over 744 January 2033 hours delivers 59,520 MWh. Contribution is EUR -920,700 versus EUR -409,200 in the fixed-load baseline: EUR 511,500 overstatement. Clipping negative deviations creates a separate EUR 725,400 billing error. Assumed review cost EUR 5,000 makes contribution EUR -925,700; a hypothetical additional charge on every delivered MWh would need EUR 15.5527553763/MWh for zero contribution under unchanged inputs. This is not a contract entitlement, recommendation or demonstrated saving. Holding nominations fixed, a +/-20 EUR/MWh realised-price and procurement shift gives contribution EUR -1,925,100 / EUR 83,700. A hindsight load-only comparator is expressly infeasible under advance-information constraints.

Capability: `business/nomination.py`; actual reusable request, mandates, schema, permitted tools, handoffs and output contract in `data/nomination/skill.json`. Reuses the existing finance analyst, orchestrator and digest. An algebra-only adapter executes the existing VPPA reconciliation for parity; no new professional agent. Focused EDI finance catalogue refreshed at `f4751cccf55ce444e965657841b8e10d517d6436`; the annual debt/BESS functions are unsuitable for signed hourly settlements, so the EDI adapter exposes metadata only and claims no execution. EDI commercial rights remain separate. Core is offline/key-free with no additional runtime dependency.

`docs/sphinx/source/nomination_exposure.rst` and `examples/business/plot_nomination_exposure.py` document and plot results. No LLM executed; tokens/cost/latency unknown. Direct and scripted workflow parity is not agent superiority or independent review.

## Reproduction and limits

```bash
python -m pip install -e ".[dev,docs]"
energy-agents-nomination --output outputs/nomination
python -m pytest tests/test_nomination.py
python -m build
sphinx-build -E -a -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html
```

Inputs are prominently synthetic. Report includes every signed hourly calculation, input digest, false action permissions and unverified legal status. Strict evidence/schema gates, timing including DST, negative prices, over-nomination, handoff tampering and prohibited planner actions have focused tests. No trades, nomination submission, invoice approval or physical control is supported. Excludes post-2037 adjustments, nomination reductions/outages, guarantees, credit, financing, taxes, detailed network invoices and actual market-reference fallback selection. A local-midnight deadline is conservative screening, not verified legal interpretation. No annualisation or field validation.

## Validation

Local validation: 886 tests passed with optional quantum and operations backends installed, zero skipped (42 case tests). Ruff and whitespace checks passed. Wheel and sdist builds passed; an isolated installed-wheel CLI reproduced the source report. Clean strict Sphinx/gallery build passed; generated chart and numeric HTML table inspected. Full direct/scripted report parity and existing VPPA algebra parity passed. These checks do not replace independent review or final-head GitHub CI, which are recorded in the PR result.

## Publication and continuation

Prepared against verified main `93aca7194007fde19afef86ab2a8c6f9b76568c4` on unique branch `scheduled/nomination-exposure-20261227-am`. Existing professional-role/EDI awareness integrations are reused from main; open cases #39-49 were inspected and are distinct. [Focused case PR lookup](https://github.com/julianascencio/energy-agents/pulls?q=is%3Apr+head%3Ascheduled%2Fnomination-exposure-20261227-am) resolves the exact branch without guessing a PR number before the single publication. The resulting PR description records its direct URL, final head and current check results.

Advance the checkpoint only for reviewed source pages and published/validated implementation. Keep the unreviewed PDF pages, latest contract status, French ruling, Mexico primary announcement, independent review and integration authorization pending. No merge or deployment is implied by provider completion or CI success.
