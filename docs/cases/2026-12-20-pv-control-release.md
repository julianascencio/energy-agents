# Conditional rooftop PV control-completion value — 20 December 2026

## News, evidence and selection

The [German government update of 18 December](https://www.bundesregierung.de/breg-de/aktuelles/eeg-novelle-netzpaket-strom-2448636)
reports Bundesrat passage of the EEG/network package. A lower paragraph retains
stale procedural wording. This case therefore pins the
[11 December parliamentary text, BR 735/26](https://dserver.bundestag.de/brd/2026/0735-26.pdf),
following the Bundestag vote on 10 December; it does not assert verified promulgation.
The [18 December Bundesrat agenda](https://bundesrat.de/SharedDocs/TO/1071/tagesordnung-1071.html)
lists the EEG item as TOP58. Article 1 item 12 gives temporary and permanent
export-limit rules; section 104 reserves relevant payment rules for EU approval.
Final legal effect, customer eligibility and payment approval remain unverified.
The retrieval script checks PDF SHA256
`db474abee2d9544404e50ed3b4e44a121e06087c64674d72c758acb92d3c9631`.

This is a new bounded completion-planning capability, distinct from existing
shared-connection battery schedule audits, export-credit rate allocation and
large-project commissioning economics. It tests the last prerequisite and the
20 kW boundary rather than treating meter installation as automatic cap release.
No evidence supports calling the story trending.

Other candidates compared this run:

| Candidate and primary source | Date finding and selection decision |
| --- | --- |
| [CEFC renewable-finance update](https://www.cefc.com.au/media/media-release/cefc-ends-2026-on-a-renewables-high/) | 18 December; financing commitments, with no project pricing/covenants. Existing financing cases cover the reusable calculations. |
| [ANEEL distributed-generation enforcement](https://www.gov.br/aneel/pt-br/assuntos/noticias/2026/aneel-aprova-regras-para-combater-alteracoes-irregulares-em-micro-e-minigeracao-distribuida) | Original 8 December event/publication, outside the seven-day window despite a newer secondary headline. |
| [DOE Craig order 202-26-58](https://www.energy.gov/documents/202-26-58-order-craig-5) | Issued 18 December; availability obligations, not verified incremental cost/recovery data. Retained as an evidence gap. |
| [Aker Nes digital twin](https://www.akersolutions.com/news/news-archive/2026/how-a-digital-twin-will-support-the-nes-hydropower-upgrade/) | 18 December; no accessible calibrated hydraulic model, operating traces or quantified financial benefit. Reused the earlier source checkpoint. |

## Business decision and implementation

Customer: a rooftop owner, with an installer/portfolio service provider as the
plausible buyer of a per-site audit and completion-coordination estimate.
Decision: could earlier completion justify its incremental equipment, installation,
testing and recurring costs within a stated window? Willingness to pay and actual
operator availability are unknown.

Reuse the existing project-finance role, orchestrator and input digest. Add one
stdlib calculation module/CLI and versioned capability contract, not a new agent.
`data/pv_release/skill.json` saves the user request, role mandates, input schema,
allowed tools, handoffs, output contract and acceptance criteria. The evidence
stage validates the source/scope and physical balances; finance values the exact
handoff; the final stage recomputes the report. That is deterministic checking,
not an independent review or an LLM benchmark. The deterministic direct calculation
is the baseline and must equal the workflow. No live LLM runs were made; model
cost, latency and token consumption are unknown.

`edi_context()` is an explicit metadata-only adapter at Energy Data Insights
commit `f4751cccf55ce444e965657841b8e10d517d6436`. It records the inspected
curtailment-screen and prediction-metrics source blobs and their boundaries.
Aggregate GWh/battery ceilings and observed-vs-predicted scoring do not fit this
hourly no-storage scenario without measured data. Neither is executed. No EDI
source is copied; package/version/dependencies/licensing are recorded. The core
example uses Python 3.11+ with no external API or key. Other gallery examples use
the established pinned EDI operations wheel on Python 3.12+.

Repository baseline: `93aca7194007fde19afef86ab2a8c6f9b76568c4`.
Prior professional-role PRs #2, #15, #21 and #22 are merged. Awareness PR #3 merged
into its former feature branch; that is not evidence that every capability reached
main. Existing case PRs #39–#43 remain separate and were not duplicated or edited.

## Reproducible results and assumptions

The fixture repeats a disclosed synthetic AC PV profile and constant 2 kW load
for 2,208 UTC hours, July 1 through September 30, 2027. It is not a seasonal
forecast. Installed capacity is 18 kW. Baseline's meter/control dates are August 1
and August 15; operator testing completes September 1. Earlier completion of all
three occurs by July 1. All dates are assumptions. The per-hour cap is applied to
PV after self-consumption, and the connection limit always remains in force.

| Metric over the same 92 days | Baseline | Earlier completion |
| --- | ---: | ---: |
| Available AC PV, kWh | 11,592 | 11,592 |
| Self-consumed, kWh | 2,024 | 2,024 |
| Exported, kWh | 7,522 | 9,568 |
| Clipped, kWh | 2,046 | 0 |

**Modelled difference: 2,046 kWh × assumed EUR0.07/kWh = EUR143.22 gross;
less assumed EUR100 incremental cost = EUR43.22 net.** Break-even incremental
cost is EUR143.22 for this window. These are hypothetical benefits, not realised
revenue. The numerical export value is an assumption, not a verified EEG tariff.
At EUR0.035/kWh, net is −EUR28.39. At 20 kW installed capacity the permanent cap
means completion alone produces no additional exports and net is −EUR100.
A missing prerequisite or tighter connection limit can likewise erase the benefit.

Expanded fixture SHA256:
`e9e339bd0567e12d866a5f5c97fb89ca9b80ac7a1003fff80c0525de78b83aa3`.
All exported reports carry it. Rounding is half-up at total cents; no annualisation,
tax, discounting, battery dispatch, import-bill benefit or purchase is implied.
Hourly averages can understate subhourly clipping. Other grid restrictions,
aggregation exemptions and tariff conditions need customer-specific review.

```bash
python -m pip install -e ".[dev,docs,quantum,mcp]"
python -m pip install --no-deps --only-binary=:all: --require-hashes --index-url https://pypi.org/simple -r requirements/operations.txt
energy-agents-pv-release --output outputs/pv_release
energy-agents-pv-release --case outputs/pv_release/inputs.json --output outputs/repeat
python scripts/verify_pv_release_source.py  # optional network byte check only
ruff check .
python -m pytest
python -m build
MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html
```

The packaged JSON recipe expands to the CLI's actual hourly `inputs.json` schema.
The CLI also exports the physical trace, report, workflow, prompts and EDI catalogue.
`examples/business/plot_pv_control_release.py` supplies the gallery table/plots.
No live customer, operator, purchasing or control tool is registered.

## Validation and publication checkpoint

Local validation: 880 tests passed with no skips, including 36 new case tests;
Ruff passed; sdist/wheel built; the isolated wheel CLI reproduced the source report;
the strict Sphinx/gallery build passed and the generated plot was inspected.
The optional source retrieval matched the pinned PDF hash. One unrelated installed
pytest-plugin deprecation warning remains; it did not fail tests. Final-head hosted
evidence is recorded separately in the pull request.
The branch is unique to this case; only a validated batch is published. The
[focused case PR, selected by its unique head](https://github.com/julianascencio/energy-agents/pulls?q=is%3Apr+head%3Ascheduled%2Fpv-control-release-20261220)
is the stable history link, including after closure. Merge and deployment are
separate from publication; neither is implied by this record. No independent
review or integration authorization is claimed here.

Open evidence gaps retained: final promulgated text and effective scope, EU
payment approval, site aggregation/eligibility, actual operator test completion,
subhourly forecasts/meters and quoted incremental costs. Do not advance those
partitions merely because a synthetic workflow passes.
