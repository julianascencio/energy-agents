# Georgia RTP fuel-credit allocation audit

Research and implementation: 18 December 2026. **Synthetic advisory example.**
[Focused PR lookup](https://github.com/julianascencio/energy-agents/pulls?q=is%3Apr+head%3Ascheduled%2Frtp-allocation-20261218).
The stable branch-filter URL resolves the single publication's numbered PR.
Final head, hosted checks and publication outcome are recorded separately in the
PR/provider result. This record does not assert merge or deployment.

## Resumed checkpoint and selection

Energy Agents default `93aca7194007fde19afef86ab2a8c6f9b76568c4` and EDI default
`f4751cccf55ce444e965657841b8e10d517d6436` were unchanged. Existing unfinished
cases #39–42 have unchanged heads and five successful expected checks; none has
an independent review. No active authorized company integration claim was found.
Historical role PRs #2/#15/#21/#22 are merged; awareness #3 was merged into its
former feature branch, not assumed to be a standalone main capability. Current
roles, finance tools, gallery configuration, tests and workflows were inspected;
no AGENTS.md was found. Prior unchanged research partitions were reused.

| Candidate | Date and primary evidence | Decision |
|---|---|---|
| Georgia RTP fuel-credit accounting | [SELC intervenor statement](https://www.selc.org/press-release/georgia-regulators-require-data-centers-to-pay-for-additional-categories-of-fuel-costs/), event/publication 15 Dec; [official stipulation filing](https://psc.ga.gov/search/facts-document/?documentId=229589), 1 Dec | Selected after resolving the prior document-retrieval gap. Monthly actual/projected allocation, preliminary true-up and non-cash balance reconciliation are absent from existing cases. |
| FERC PJM co-location order and Hawks Nest hydro amendment | [17 Dec meeting summary](https://www.ferc.gov/news-events/news/summaries-december-2026-commission-meeting); [E-1 order landing](https://www.ferc.gov/media/e-1-el25-49-003); [H-1 landing](https://www.ferc.gov/media/h-1-p-2512-089) | Substantive new leads. Full order PDFs were not retrieved through web access; preserve verification gaps before modelling tariff or environmental-flow requirements. |
| Ofgem grid-connection delay inquiry | [Terms of reference](https://www.ofgem.gov.uk/transparency-document/electricity-grid-connection-delays-inquiry-terms-reference), 17 Dec | Read: inquiry into delays and responsibilities, not guaranteed accelerated dates or compensation. Existing commissioning/bridge-power cases already address generic delay economics. |
| Vestas Hollandse Kust West blade investigation | [Issuer announcement](https://www.vestas.com/en/media/company-news?publicationId=131a9fa9-2e34-4c35-a42f-08d218dac9a0), 16 Dec | Issuer search text attributes incident to handling damage; dynamic page body unavailable. No verified inspection costs, fleet defect prevalence or detection-rate inputs. No fleet-zero-risk inference. |

The 15 December Georgia event is within the expanded seven-day window; the
underlying filing is older and is not relabelled fresh news. No trending claim is
made. Solar/BESS, wind, hydro, grids and large-load/building demand checkpoints
remain distinct. This is an incremental review, not an assertion that every
sector was re-researched. Prior 17 December Colombia, Arevon and Statkraft evidence
is retained without redundant retrieval.

## Source recovery and interpretation boundary

Retrieved [official ZIP](https://services.psc.ga.gov/api/v1/External/Public/Get/Document/DownloadFile/229589/110652)
SHA256 `ff88733517f0c57392d33a27d511402c3b1753404fd00448cb9add88f7532a1b`.
Member `57171 RTP Fuel Credit Methodology Stipulation with RSM.pdf` SHA256
`501033aa633c8e92293141861fd3c486d1bb582d6f9ccce2dc7b100595fa5e3e`.
Read all stipulation paragraphs and transmittal. Agreement date 23 November;
updated filing 1 December adds RSM without changing terms. Sections 2–4 distinguish
actual-load existing costs, projected-load new FT/storage, hourly PPA costs and
energy, and corresponding fuel/base/regulatory-asset treatment. Section 9 specifies
up to USD75,000 annual specialized assistance, not a quoted commercial fee.

The [2 December staff proposed order](https://psc.ga.gov/search/facts-document/?documentId=229605)
was also retrieved. Its forward-looking language about a 15 December vote does
not establish that a vote occurred: the filing is expressly a proposed order.
Event evidence comes from the dated intervenor release. **Signed final order
verification remains pending.** No source PDF, private data or personal contact
details are redistributed. Optional hash verification is reproducible and does
not treat unchanged bytes as current legal authority.

## Business decision and implementation

Buyer: utility finance/accounting team or regulatory consultant reviewing monthly
fuel reports. Offering: a reproducible ledger audit with evidence lineage, category
mapping, signed allocation differences and true-up checks. Actual sales, fees and
delivery costs are unknown. The example assumes a USD30,000 review fee separately;
no commercial ROI or avoided-loss claim is made.

Baseline: exclude the scoped fixed categories from incremental fuel credits (zero),
plus an explicit all-actual-load comparator to expose the wrong basis for new
FT/storage. Intervention: category-specific actual/projected bases and reconciliation
of previously booked amounts. KPI: signed USD accounting-allocation difference and
true-up over three specified months. No customer prices or total utility revenues
are computed. A matching regulatory balance cannot be added to fuel credits as a
second benefit. Future recovery is neither cash today nor guaranteed profit.

Implemented `business.rtp_allocation`, four versioned JSON resources, optional
source hash verifier, CLI, gallery plot/table and tests. Existing
`project_finance_analyst` and orchestrator are reused, with evidence and arithmetic
contracts; no new professional agent. Saved `data/rtp_allocation/skill.json`
contains the actual user request, mandates, schema, tools, evidence requirements,
handoffs, output contract and acceptance criteria. Full recomputation rejects
stale/tampered reports. Unknown cost categories fail closed. No posting, trading,
physical-control, purchase, tariff-filing or communication tool is registered.

EDI's methods directory and `metrics.py` / `wind_project_finance.py` were inspected
at the recorded current commit; source blob IDs are in the bounded catalogue.
Energy forecast scoring drops negative pairs and annual wind debt cover does not
implement this signed monthly accounting problem. No suitable computation is
duplicated or forced into an irrelevant adapter. `edi_context` returns metadata
only; EDI discovery is not analytical execution. No new dependency or upstream
source copy is introduced. Existing full-gallery EDI remains unchanged.

## Results and limitations

Every financial and load input is **synthetic**, separate from the observed filing.
Nominal USD, January–March 2027, no tax, discounting or annual extrapolation.

| Month | Scoped credit | All-actual comparator | Signed difference | True-up |
|---|---:|---:|---:|---:|
| January | 690,000 | 290,000 | 400,000 | 10,000 |
| February | 800,000 | 600,000 | 200,000 | 80,000 |
| March | 1,000,000 | 1,200,000 | -200,000 | 0 |
| Total | 2,490,000 | 2,090,000 | 400,000 | 90,000 |

Previously booked incremental credits total USD2.4m. Matching base-revenue change
is USD-2.49m and modelled regulatory-balance change USD2.49m. The USD30,000 assumed
fee is not deducted from regulatory amounts or treated as an approved expense.
Customer bill savings and commercial ROI are null.

Monthly total eligible load is assumed 1,000 MWh including RTP; actual RTP loads
100/200/400 MWh and projected RTP 300 MWh. Existing FT USD1m/1.2m/1m;
new FT USD2m/month; gas resale adjustments USD-0.1m/-0.2m/0. Amounts do not describe
Georgia Power's costs or scale. The projected-share sweep 0–50% produces signed
three-month differences USD-1.4m to +1.6m; the direction can reverse. This is
deterministic sensitivity, not probabilistic uncertainty.

Real denominator boundaries, hourly marginal fuel methodology, PPA cost/output
integration, catch-all new fixed costs, audited cost mapping, final order and
recovery decisions remain missing. The calculator only handles listed categories;
it must not be used as a complete bill, journal or legal compliance engine.
Category/month rounding is an explicit illustrative half-up cents convention.
Signed resale adjustments and reverse true-ups are retained. Input validation
does not authenticate the external source or the economics.

Scripted workflow output equals the direct deterministic calculation. No LLM
executed; LLM token/cost/latency values are unknown. Recalculation is not independent
review. No scientific superiority, realised revenue or field validation is claimed.

## Reproduction and validation

```sh
python -m pip install -e '.[dev,docs,quantum,mcp]'
python -m pip install --no-deps --only-binary=:all: --require-hashes -r requirements/operations.txt
energy-agents-rtp-allocation --output outputs/rtp_allocation
python scripts/verify_rtp_source.py  # optional public-network verification
MPLBACKEND=Agg python examples/business/plot_rtp_allocation.py
python -m pytest tests/test_rtp_allocation.py
python -m pytest -ra
ruff check .
python -m build
MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html
```

Core is offline/key-free Python 3.11+; the existing full-gallery backend requires
Python 3.12+. CLI outputs inputs, report, workflow, prompts and capability catalogue.
`--case` accepts alternative synthetic scenarios. Invalid reruns clear a previous
report in the chosen output directory; workflow failure remains recorded.

Local validation: 42 new tests passed. The full suite passed 881 tests with five
optional quantum-backend tests initially skipped; installing CPU torch, qiskit and
pennylane and running that test file then passed all five with zero skips. Thus
all 886 collected tests passed across the full-suite and backend runs. Ruff and
whitespace checks passed. Wheel and sdist built; a clean wheel-only environment
ran the offline CLI. Strict Sphinx/gallery passed with zero warnings after fixing
a title underline in the new example. The generated two-panel figure, HTML table
and exported report were inspected. Optional public hash verification passed.
Input digest: `e84a672d3fa2c4342fef15b36192c2d8697e9a447c85f2d6a5c9ecc0c61094f1`.

Expected hosted checks are test (3.11), test (3.12), operations-integration,
quantum-backends and documentation build. PR-only documentation deployment is
intentionally absent. Hosted results must be verified on the published exact head;
local tests do not establish remote success. No independent review or integration
claim is asserted by testing. Main and open PR heads were refreshed unchanged
before publication; this case uses its own uniquely named branch and one batch.

Checkpoint advancement is limited to recovered stipulation/transmittal, completed
candidate comparisons, implemented example and verified tests/publication. Preserve
pending final Georgia order/denominator/hourly-method checks, FERC order retrieval,
Vestas detailed evidence and all prior incomplete partitions for later passes.
