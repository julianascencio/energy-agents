# 16 December 2026 — Conditional captive-solar BESS budget audit

## Selection and evidence

Selected CSERC's [11 December primary listing](https://cserc.gov.in/Welcome/show_news) and [Third Amendment PDF](https://cserc.gov.in/upload/upload_news/11-12-2026_1796986164.pdf), prompted by [16 December reporting](https://solarquarter.com/2026/12/16/cserc-introduces-20-bess-mandate-30-banking-cap-and-revised-tariffs-under-third-amendment-regulations-2026-in-chhattisgarh/). Expanded the source-event window to seven days; the press date is not the event date. The listing says approved for Gazette notification, still to be notified. No trending or effective-law claim.

Retrieved the eight-page PDF, SHA-256 `224c02cc5855f5b00be6ee12eed8f398c9ec916875cca77b5dbabbba6285e534`; inspected commencement and amendment 16/regulation 18.2(b), including printed pages 13–14 (PDF pages 4–5). The published 25 MW captive-solar illustration yields 19 MWh. An additive reading of the adjoining clause yields 25 MWh. This audit preserves both and cannot resolve legal authority. Its explicit 10 MW demand equivalent reproduces the example's treatment of 10.5 MVA without inventing a general MVA conversion. Gazette notification, interpretation, consolidated provisions and customer applicability remain gaps. Banking, charge waivers, tariffs and other provisions are not implemented or certified.

Compared fresh candidates:

- [WA's Kalgoorlie preferred-proponent announcement](https://www.wa.gov.au/government/announcements/preferred-proponent-selected-kalgoorlie-vanadium-battery-energy-storage-system): first published 14 December, updated 15 December, 50 MW/up to ten hours and AUD150 million government commitment. Negotiating a funding agreement is not a financial close or realised operational benefit. Prioritised the reproducible CSERC numerical issue over another project milestone.
- [UK Energy Resilience Strategy](https://www.gov.uk/government/publications/energy-resilience-strategy/energy-resilience-strategy), 10 December: substantive cross-sector resilience framework, but detailed standards and project-specific economics require further work. Existing availability/nonfirm cases cover adjacent decisions.
- Hydro-Québec 15 December hearing coverage concerns a prior tariff proposal, not a verified final tariff. Earlier shared-connection, loan and commissioning leads remain covered or awaiting specific evidence.
- Philippine ERC Resolution retrieval was retried and failed. Keep its legal text/effectivity partition pending. EBRD source retrieval completed in the preceding run remains valid; financial terms remain unknown. Ageera capacity/accounting and Suena methodology gaps remain unresolved, not reclassified as completed.

This case is distinct from the existing flat export-credit and monthly peak-penalty audits: it audits piecewise capacity/cost sizing and preserves a primary-source interpretation discrepancy. It does not manufacture a project operating forecast.

## Business decision and economics

Customer/payer: captive-solar developer, lender or project-finance adviser reviewing equipment budget before procurement. Baseline: a flat 20%-of-solar two-hour quote. Intervention: reproduce the worked recipe and surface the additive interpretation envelope with evidence handoffs. KPI: one-time indicative equipment allowance difference in INR. Plausible service: documented budget/evidence review; commercial demand, price and delivery cost are unknown.

For the illustrated 25 MW solar and explicitly supplied 10 MW demand basis, arithmetic sizes are 10/19/25 MWh (5/9.5/12.5 MW) for flat/worked/additive scenarios. With **synthetic INR18,000/kWh** equipment cost, budgets are INR180/342/450 million. Worked-minus-flat exposure is INR162 million; additive-minus-worked is INR108 million. These are modelled budget differences, not savings or realised revenue. Assumed INR100,000 review cost is separate; no ROI is asserted. At INR12,000/24,000 per kWh the respective differences are INR108/216 million and INR72/144 million. No probability or real supplier price is claimed. Land, grid, tax, finance, replacement and operating revenues are excluded.

The optional EDI physical diagnostic assumes DC nameplate, full initial SOC, 10% reserve, 95% discharge efficiency and a two-hour window: 19 MWh supports 8.1225 MW/16.245 MWh AC, below the 9.5 MW target. These assumptions are synthetic and are not regulator requirements. This is a deterministic screening run, not equipment validation.

## Repository and capability checkpoint

Refreshed energy-agents main `93aca7194007fde19afef86ab2a8c6f9b76568c4` and EDI main `f4751cccf55ce444e965657841b8e10d517d6436`; both unchanged. No AGENTS.md exists in the inspected tree. Reused verified professional-role/awareness status: role work is merged; awareness #3 was merged into the earlier role branch, not assumed to be a currently open PR. Inspected existing finance role, orchestrator, case history, gallery, tests and default-branch CI. PR39/40/41 remain distinct, unchanged unfinished cases; their code is not imported.

`business/cserc_sizing.py` and `data/cserc_sizing/skill.json` implement the user request, mandates, input contract, allowed tools, evidence gates, handoffs and output contract. Reuses finance ROLE and dependency-aware orchestrator; no new agent. Evidence -> finance -> full recomputation binds output to original inputs. Unsupported technologies, expansions, earlier COD, malformed quantities, source changes and authority claims fail closed. Runtime results always preserve unresolved compliance and false procurement/dispatch flags. Recalculation is not independent review.

EDI's `methods/src/energy_methods/bess_service_envelope.py`, blob `c3d2936e718bb7f30546aa5a15910c92230f1b54`, was inspected at the current commit. The source-derived catalogue pins SHA-256 `0653d403fe530320e2d8f517d055ba1fb3c81ad86343e16222a707fa29cec2dd`. The optional adapter executes that method with explicit energy basis; no scientific code is duplicated. Existing `requirements/operations.txt` pins energy-methods 0.1.1 and wheel hash. The upstream noncommercial licence requires appropriate rights for paid use. Core audit has no upstream dependency. Discovery and optional execution have separate output flags.

Default workflow is scripted and key-free; direct/workflow numerical parity is tested. No LLM ran, and LLM tokens/cost/latency are unknown. No agent superiority, external contact, physical control, purchase, contract, release or deployment.

## Reproduction

```bash
python -m pip install -e '.[dev,docs,quantum,mcp]' pandas
energy-agents-cserc-sizing --output outputs/cserc_sizing
python scripts/verify_cserc_source.py
python -m pip install --no-deps --require-hashes -r requirements/operations.txt
energy-agents-cserc-sizing --edi --output outputs/cserc_sizing_edi
python -m pytest tests/test_cserc_sizing.py tests/test_cserc_sizing_edi.py
ruff check .
python -m pytest -q -rs
python -m build
MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html
```

Python 3.11+ core; optional EDI requires Python 3.12+. The source verifier accepts `--pdf path.pdf` offline; matching bytes do not establish effectivity. Gallery has a sizing comparison, numerical table and synthetic cost sensitivity. CLI exports original inputs, complete report, workflow trace, prompts, catalogue and EDI execution status. No live LLM path is needed.

## Publication and retained work

[Focused PR lookup](https://github.com/julianascencio/energy-agents/pulls?q=is%3Apr+head%3Ascheduled%2Fcserc-sizing-20261216). The numbered PR link and final exact-head hosted checks are recorded in the PR body/provider result after one source publication. No current company integration claim or independent approval was found; do not merge on CI alone. Existing PR39/40/41 each retain five successful checks; PR deployment is intentionally skipped and legacy combined status is pending with zero entries. Branch-protection read access is unavailable (HTTP 403).

Only completed primary retrieval, scoped review, implementation and validated publication advance. Gazette/effectivity, clause reconciliation, full consolidated rules and customer/engineering validation remain for retry. The provider result is this scheduled occurrence's work record; no intake or schedule was created.

Validation: Ruff passed; 884 tests passed with five optional Qiskit/Torch tests skipped locally. All 45 new focused tests passed, including actual pinned EDI execution and source-mismatch rejection. The wheel/sdist build and strict full Sphinx/gallery build passed after correcting title underlines. Inspected generated scenario/sensitivity plots, rendered conditional-status text and exported economic/EDI JSON. Source PDF checksum verification passed. Dedicated hosted quantum-backends and operations-integration checks remain expected; exact-head results follow in the PR body/provider record. No independent review, merge or deployment is claimed.
