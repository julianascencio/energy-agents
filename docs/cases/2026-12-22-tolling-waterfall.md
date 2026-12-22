# 22 December 2026 — Partial battery day-ahead swap screening

## News selection and evidence

Primary sources were checked on 22 December, prioritising new announcements and
reusing unchanged repository evidence. No audience-trend claim is made.

| Candidate | Verified publication / event distinction | Decision |
| --- | --- | --- |
| [Thunder financial tolling](https://zelestra.energy/en/news/zelestra-bkw-thunder-bess-tolling-agreement-germany) | Zelestra announcement 21 Dec; signing date not separately established; future April 2028 COD | Selected: partial day-ahead revenue transfer creates a distinct signed settlement and residual-exposure audit. Commercial rates and detailed terms remain undisclosed. |
| [NI energy storage policy](https://www.economy-ni.gov.uk/publications/energy-storage-policy-statement) | Published 21 Dec; primary 19-page policy inspected | 480 MW for ten hours is an indicative planning assumption, not awarded capacity or a procurement target. No new contracted revenue case justified. |
| [Kidston financing](https://minister.infrastructure.gov.au/m-king/media-release/backing-kidston-deliver-reliable-power-north-queensland) | Ministerial release 18 Dec, [NAIF republication](https://www.naif.gov.au/media-centre/backing-kidston-to-deliver-reliable-power-for-north-queensland/) 21 Dec; [investment register](https://www.naif.gov.au/our-investments/how-and-where-we-invest/investment-decisions/) dates decision September 2026 | Additional AUD 100m financing, total commitment AUD 710m; neither project CAPEX nor realised cash benefit. Existing completion-budget and financing screens cover the disclosed decision. |
| [NI business efficiency grants](https://www.economy-ni.gov.uk/news/minister-welcomes-ps4m-annual-energy-savings-businesses-through-invest-ni-support) | Primary announcement 16 Dec | Reported aggregate annual savings and expected fully implemented savings are different populations/stages. No meter-level counterfactual or total project cost supplied for a new causal savings claim. |

The selected source facts are stored separately from synthetic terms in
`src/energy_agents/data/tolling/source.json`. The case does not claim that
Thunder's actual contract uses the hypothetical settlement reference, payment
factors, deductions or retained-market rights.

## Customer, KPI and implementation

Buyer: BESS owner, lender or treasury team commissioning a repeatable contract
diligence screen. KPI: signed change in nominal pre-tax/debt operating margin
against merchant exposure; separate misleading add-fixed error and residual
basis/uncontracted contribution. Plausible offering: portfolio term-sheet review
and evidence pack. No willingness-to-pay or realised revenue is measured.

The new `business/tolling.py` tool computes a monthly cash waterfall. Existing
finance role, orchestrator and input digest are reused; no new professional role,
dispatch optimiser or external-action connector is created. The workflow validates
evidence, runs finance and recomputes the complete handoff. This consistency check
is not independent review. The case is distinct from the existing BESS saturation
forecast and buyer VPPA retail-basis tools: it reconciles a partial battery swap's
fixed and signed floating legs, retained revenues and fixed-payment factors.

Actual reusable user request, mandates, schema, permitted tools, evidence gates,
handoffs, output contract and acceptance criteria are saved in
`src/energy_agents/data/tolling/skill.json`. `edi_context()` returns bounded,
source-derived metadata at EDI `f4751cccf55ce444e965657841b8e10d517d6436`.
Inspected merchant-finance and energy-metrics methods do not implement a signed
monthly swap; neither was executed. No EDI source is vendored; upstream licensing
and package dependencies are recorded. Discovery is not execution.

## Example and reproducibility

All cash inputs and detailed terms are synthetic. Three full months, April-June
2028, use 180 MW total, 144 MW contracted, assumed EUR 5,000/MW/month and payment
factors 0.95/0.90/1.00. Full inputs and exclusions are in `case.json` and the
[method page](../sphinx/source/tolling_waterfall.rst).

- Merchant margin: EUR 1,450,000; screened swap: EUR 2,092,000.
- Conditional difference: EUR +642,000 after EUR 60,000 deductions and EUR 30,000
  incremental costs. This is not realised benefit or a project forecast.
- Naive add-fixed margin: EUR 3,412,000; signed error: EUR +1,320,000.
- Residual uncontracted DA: EUR +260,000; contracted basis: EUR -280,000.
- Algebraic equal-margin rate: EUR 3,435.6725/MW/month. At EUR 3,000, conditional
  difference becomes EUR -178,800. No probabilities or risk-superiority claim.
- Input SHA256: `fff0479b8e1bf78a251cc13267fb2843b32d0859ddcae73aefe1e746f7fc8654`.

```bash
python -m pip install -e ".[dev,docs,quantum,mcp]"
energy-agents-tolling --output outputs/tolling
python examples/business/plot_tolling_waterfall.py
python -m pytest -q
ruff check .
python -m build
python -m pip install --no-deps --only-binary=:all: --require-hashes -r requirements/operations.txt
MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html
```

Core workflow is offline/key-free. Direct deterministic and scripted handoff
outputs match. No live LLM execution; LLM cost, latency and tokens are unknown.
No physical feasibility, real settlement, rights to other-market revenues or
collectability is verified. No annualisation or seven-year extrapolation. Capex,
debt, tax, collateral, default, termination, discounting and payment lags excluded.

## Validation and publication checkpoint

Local: 887 tests passed, zero skipped (43 new tests); Ruff passed; wheel/sdist
builds passed; isolated installed-wheel CLI reproduced the source report; strict
Sphinx/gallery build passed after fixing heading underline warnings. Generated
plot inspected. One existing third-party pytest plugin deprecation warning remains.
Optional quantum backends and pinned operations backend were installed for tests.
No independent review or live LLM benchmark is implied.

Base main: `93aca7194007fde19afef86ab2a8c6f9b76568c4`, unchanged at pre-publication
refresh. Earlier professional-role PRs #2/#15/#21/#22 remain merged; awareness #3
was merged into an older feature branch, not assumed integrated into main.
No AGENTS.md found. Six earlier case PR heads remained unchanged with five
successful validation checks each; their intentionally skipped PR deployment jobs
are not test passes. No duplicate Thunder case PR was found.

Branch: `scheduled/tolling-waterfall-20261222`.
[Focused PR lookup by unique head](https://github.com/julianascencio/energy-agents/pulls?q=is%3Apr+head%3Ascheduled%2Ftolling-waterfall-20261222).
The PR body and Checks tab hold final published-head/check evidence. This stable
head link avoids a second content push just to insert an allocated PR number.
Publication, hosted checks, integration and deployment are separate checkpoints.
No merge or deployment is claimed; any integration still requires exact-head
checks, independent evidence gates and an authorized integration claim.
