# Shared-connection schedule diligence for solar and BESS

Research and implementation: 3 December 2026. Advisory, synthetic example.
[Focused PR lookup](https://github.com/julianascencio/energy-agents/pulls?q=is%3Apr+head%3Acase%2F20261203-shared-connection-0759).
The stable branch-filter link resolves the PR after the single publication batch;
its numbered URL, final head and live check results are recorded in the PR and
provider result. This case file does not assert merge or deployment.

## Incremental source checkpoint and selection

Both defaults were unchanged at discovery: energy-agents
`02130676bf97949840b9bb716457cf6686b097bc`, Energy Data Insights
`c0b71c24cce5cb9244b7d7295cdd40643078c0e4`. No open energy-agents PR existed.
Benefit-sharing #33 and platform #34 are merged; neither is duplicated.
Roles #2 is on main; historical awareness #3 targeted a former feature branch.
The current role/catalogue/gallery checkpoints were reused, with current source
inspection for the new bounded EDI adapter. No AGENTS.md was found.

| Candidate | Publication/event evidence | Decision |
|---|---|---|
| Glenrowan solar/BESS retrofit | [Developer](https://www.cimic.com.au/news-and-media/latest-news/pacific-partnerships/2026/glenrowan-bess-project), 24 Nov; [technical reporting](https://www.energy-storage.news/fluence-to-retrofit-408mwh-ac-coupled-bess-at-victorias-glenrowan-solar-pv-plant-in-australia/), 1 Dec, attributes additional supplier details to 30 Nov; [supplier primary page](https://uk.linkedin.com/company/fluenceenergy) confirms partnership but displays relative date | Selected: shared-meter schedule cash-flow audit is absent from the gallery; finite, hand-checkable example and reusable evidence handoff |
| Philippine ESS rules | [ERC release](https://erc.gov.ph/Press-Singular/85420), 1 Dec, reports approval 12 Nov; [adopted resolution](https://www.erc.gov.ph/Files/Render/issuance/49866) | Primary search discovery succeeded; direct release/resolution retrieval returned HTTP 403. Keep legal-text verification pending; no compliance calculator |
| Bryant Ranch bridge-to-grid | [Helix primary release](https://www.helixdi.com/news-insights/vistra-diamondback-energy-and-helix-digital-infrastructure-announce-partnership-and-multi-technology-power-agreement-for-a-data-center-campus-in-west-texas/), 2 Dec | Substantive announcement but overlaps the existing data-centre bridge-power case; no new model selected |
| Re-Twin revenue modelling | [Methodology](https://docs.re-twin.energy/methodology) and [index methodology](https://docs.re-twin.energy/index-methodology), read 3 Dec after the 2 Dec funding-news checkpoint | Index uses perturbed hindsight assumptions; not a paired prospective forecast/actual benchmark. Do not reproduce an unverified accuracy claim |
| DNV Norway outlook | [Primary announcement](https://www.dnv.com/news/2026/norway-electricity-demand/), 2 Dec | Prior download gap resolved; workbook inspected for structure/terms, not republished. Generic exposure calculation overlaps existing cases; detailed price-input verification remains pending |

The supplier's exact publication date is supported by secondary reporting, not
independently established by its relative-date primary page. The 24 November
developer announcement is background, not recast as a fresh event. The new
technical detail falls within the expanded seven-day research window. No claim
that the story is trending is made. Existing wind, hydro, building and AEMO
checkpoints remain available; this is a targeted incremental pass, not an assertion
that every source or industry partition was re-reviewed.

The DNV workbook was retrieved from its previously discovered public link with
SHA256 `1e729b2df679ef777acdf127230f75ee9a18f8133d219745327a3098378bcf8f`.
Its redistribution/commercial restrictions were inspected; no data from it is
used or redistributed in this case. Further information can be found in DNV
Energy Transition Outlook ©DNV AS. 2026. All rights reserved. The report is
accessible via eto.dnv.com. This resolves retrieval only, not price-model validation.

## Business and capability

Buyer: renewable developer, optimiser procurement team or lender. Offering:
auditable supplied-schedule diligence that flags phantom cash flow and compares
commercial proposals before investment or contracting. Willingness to pay and
market fees are unknown. Existing `project_finance_analyst` is reused; no new
professional agent is manufactured.

The existing firm-supply case audits delivery against customer demand; it does
not audit charge/discharge schedules at a shared solar/BESS import/export meter.
The new `business.connection` tool adds that meter audit, internal-energy trace,
signed unconstrained-minus-meter valuation error, finite-window margin and fee
headroom. It evaluates supplied schedules, not optimal dispatch. Both plans must
end at the same energy as they started, preventing free terminal-inventory value.

`data/connection/skill.json` saves the actual user request, role mandate, schema,
tool allowlist, evidence requirements, dependency-enforced handoffs, output
contract and acceptance criteria. The evidence runner validates physics and
source snapshot; finance recomputes the audit before accepting the handoff.
The snapshot check does not authenticate external facts. No trade, contact,
control, contract or payment runner exists.

`data/connection/edi_capabilities.json` records the inspected EDI commit, module
blob and SHA256. Optional `--edi` actually executes the published 0.1.1
`screen_bess_service` method on each discharge hour; it verifies only that hour's
AC power/energy envelope. Charging, shared-meter and economic checks remain in
the case-specific adapter. The published wheel is already hash-pinned in
`requirements/operations.txt`; upstream source is not vendored. Commercial use
requires appropriate rights under the upstream noncommercial licence.

## Results, assumptions and uncertainty

Every dispatch and financial input is synthetic, separate from the source facts.
Horizon: 12 one-hour intervals; currency AUD, before tax, no annualisation or
discounting. Assumed 4 MW export/2 MW import, 2 MW/8 MWh BESS, 95% charge and
discharge efficiencies, zero starting/ending inventory. Both schedules charge
4 MWh and discharge 3.61 MWh. Wear allowance AUD10/discharged MWh. The alternative
pays an assumed AUD50 per-window fee.

| KPI | Overlapping baseline | Supplied shifted schedule |
|---|---:|---:|
| Meter cash (AUD) | 720.00 | 1,297.60 |
| Unconstrained minus meter cash (AUD) | 220.50 | 40.00 |
| Wear allowance (AUD) | 36.10 | 36.10 |
| Plan fee (AUD) | 0.00 | 50.00 |
| Net margin (AUD) | 683.90 | 1,211.50 |
| Solar curtailed (MWh) | 5.61 | 2.00 |

The alternative margin is AUD527.60 higher, combining less curtailment and
higher-priced discharge hours. It is not realised revenue or agent uplift.
Total alternative fee at equal margin is AUD577.60 for this window. At a flat
AUD100/MWh, the net difference is AUD311 after the AUD50 fee, isolating the
3.61 MWh curtailment change. Gallery plots sweep 2, 4, 6 and 8 MW export limits
and AUD0..300/MWh alternative discharge prices. Outcomes can reverse. These
are deterministic sensitivities, not probabilistic uncertainty estimates.

Negative prices can reverse the signed valuation error. Imports and exports use
the same assumed spot price. No PPA, ancillary services, network tariff, capex,
tax, auxiliary load, ramping, reactive power, network dynamics or calibrated
ageing model is represented. Actual connection agreements, operating traces and
commercial terms are missing. Solar-first curtailment is assumed. The tool does
not prove grid feasibility, contract compliance or optimality.

The scripted workflow and direct deterministic screen match exactly. No LLM
executed; LLM cost, latency and token usage are unknown. No measured agent
superiority, field validation or actual project benefit is claimed.

## Reproduction and validation

```sh
python -m pip install -e '.[dev,docs,quantum,mcp]'
python -m pip install --no-deps --only-binary=:all: --require-hashes -r requirements/operations.txt
energy-agents-connection --edi --output outputs/connection_edi
MPLBACKEND=Agg python examples/business/plot_shared_connection.py
python -m pytest tests/test_connection.py
ruff check .
python -m build
MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html
```

Core is offline/key-free Python 3.11+; EDI/full gallery uses Python 3.12+.
Outputs include inputs, audit, report, workflow, prompts, catalogue and actual
EDI execution status. CLI `--case` accepts alternative synthetic scenarios.
No live market or live LLM path is required for this bounded tool.

New tests cover independently calculated cash, energy conservation, round-trip
losses, imports, negative prices, terminal inventory, impossible schedules,
evidence failures, handoff tampering, tool permissions and actual EDI execution.
Local validation on 3 December: **746 tests passed, zero skipped**, including
40 new tests. The initial run had six missing-optional-dependency skips; installing
CPU torch, qiskit, pennylane and pandas resolved them before the final full run.
Ruff and whitespace checks passed. Wheel and sdist built; a fresh wheel-only
environment ran the offline CLI successfully. Strict Sphinx/gallery built with
zero warnings. The generated three-panel figure and result table were inspected.
The EDI cross-check executed four discharge steps successfully against source
SHA256 `0653d403fe530320e2d8f517d055ba1fb3c81ad86343e16222a707fa29cec2dd`.
Input digest: `3fea4276bd920ed43a8113518d7a7974035cd4594b755cc7b8b27d7afde9f5d0`.

Default branches and open PRs were refreshed before publication and unchanged;
this batch uses a new isolated branch. CI outcomes must be read on the published
head; local results are not GitHub check results. Independent review and a current
authorized company integration claim remain outstanding, separate from testing.
No merge or deployment is performed by this case implementation.

Checkpoint advancement is limited to the implemented shared-meter scenario,
validated local evidence and the completed source inspections above. Publication
and current checks are recorded in the PR/provider result after the one-push
batch. Failed or incomplete partitions remain pending: ERC legal-text retrieval,
DNV detailed price-input verification, Re-Twin paired forecast/actual evidence,
AEMO regional commercial inputs and Holmen contract economics. No schedules or
new company intake records are created.
