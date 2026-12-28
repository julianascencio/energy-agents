Partial battery day-ahead swap screen
=====================================

**Synthetic scenario; all monetary amounts and detailed contract terms are
assumptions. No actual Thunder contract, invoice or realised return is modelled.**

News and business decision
--------------------------

`Zelestra's 21 December 2026 announcement
<https://zelestra.energy/en/news/zelestra-bkw-thunder-bess-tolling-agreement-germany>`_
describes a seven-year day-ahead financial swap covering 144 MW of the planned
180 MW/412.5 MWh Thunder battery, with commercial operation expected April 2028.
The fixed rate, settlement reference, deductions and other-market rights are not
disclosed. Signing date is not separately established; expected COD is not
operational evidence. No claim that this story is trending.

An asset owner's finance or treasury team could use a repeatable term-sheet
screen to challenge double-counted revenue and residual merchant exposure.
The decision is whether an explicitly supplied hypothetical structure warrants
further contract diligence. A plausible offering is paid portfolio review with
an auditable assumptions pack; willingness to pay and realised customer benefit
have not been measured. No new role is added: the existing Project Finance
Analyst and orchestrator execute deterministic checks.

Accounting boundary
-------------------

For each full month, let ``s = contracted MW / asset MW``, ``A`` be whole-asset
actual net day-ahead contribution, ``R`` the explicit whole-asset net reference,
``O`` retained non-day-ahead net contribution, ``C`` operating cost, ``D`` contract
deduction and ``I`` incremental contract cost. The fixed payment is
``F = contracted MW * fixed EUR/MW/month * payment factor``.

.. math::

   M_{merchant} = A + O - C

   M_{swap} = M_{merchant} + F - sR - D - I

   M_{swap} = F + (1-s)A + s(A-R) + O - C - D - I

This explicitly assumed cash exchange does **not** infer legal settlement terms
from an announcement. ``R`` may equal actual contribution, or differ under an
explicit scenario. The ``s(A-R)`` term preserves contracted basis exposure.
The MW share does not establish a physical MWh entitlement or rights to every
market. Other-market contribution is assumed retained and must exclude DA.
Both ``A`` and ``R`` are net of charging purchases and market fees; those costs
must not be deducted again in ``C``. Supplied amounts may be negative.

The payment factor adjusts only fixed payments. It is not automatically a
physical availability factor, and does not scale the already supplied reference
again. Deductions and incremental costs are separate assumptions. Identical
physical operation is held fixed across the merchant and swap comparison.

The misleading add-fixed comparator omits ``sR``. Its signed error is ``sR``:
a negative reference reverses the sign. Another incorrect comparator treats all
DA exposure as hedged and omits both residual terms. Neither is a recommended
baseline or evidence of any firm's accounting practice.

Reproducible example
--------------------

The example uses three full months, April-June 2028, a synthetic rate of
EUR 5,000/MW/month and fixed-payment factors 0.95, 0.90 and 1.00. Whole-asset
actual DA contributions are EUR 1m, 0.4m and -0.1m; references are 1.1m, 0.6m and
-0.05m. Other contribution is 0.3m, 0.25m and 0.2m. Monthly operating cost is
EUR 0.2m, incremental contract cost EUR 0.01m, and deductions EUR 0.02m, 0.04m, 0.

.. list-table:: Conditional quarter results (EUR)
   :header-rows: 1

   * - Metric
     - Value
   * - Merchant margin
     - 1,450,000
   * - Fixed payments / reference leg
     - 2,052,000 / 1,320,000
   * - Screened swap margin
     - 2,092,000
   * - Change versus merchant
     - +642,000
   * - Naive add-fixed margin / signed error
     - 3,412,000 / +1,320,000
   * - Uncontracted DA / contracted basis
     - +260,000 / -280,000

The algebraic break-even fixed rate is EUR 3,435.6725/MW/month, calculated as
``sum(sR+D+I) / sum(contracted MW * payment factor)``. A zero denominator yields
unknown, not zero; a negative algebraic threshold is preserved. This equates
aggregate margin, not risk, financing suitability or investor utility.
Increasing the reference by EUR 100,000 in each month reduces the swap result by
EUR 240,000. At EUR 3,000/MW/month with otherwise base inputs the change is
EUR -178,800; the illustrative gain is not robust to the chosen price.

.. code-block:: bash

   python -m pip install -e ".[dev,docs,quantum,mcp]"
   energy-agents-tolling --output outputs/tolling
   python examples/business/plot_tolling_waterfall.py
   python -m pytest tests/test_tolling.py
   ruff check .
   python -m build
   # Existing strict documentation build also needs its pinned operations backend:
   python -m pip install --no-deps --only-binary=:all: --require-hashes -r requirements/operations.txt
   MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html

The CLI exports inputs, report, workflow trace, skill contract and EDI metadata.
Use ``--case path.json`` for another explicitly synthetic scenario. Invalid input
removes stale successful output and blocks dependent tasks. Core execution is
offline and key-free. See :doc:`gallery/business/plot_tolling_waterfall` for the
table and sensitivity plot. The source URL can be retrieved separately with an
ordinary HTTPS client; no live data retrieval or LLM call is required or claimed.

Prompts, handoffs and acceptance
--------------------------------

``src/energy_agents/data/tolling/skill.json`` contains the actual reusable user
request, role mandates, input contract, tool permissions and acceptance criteria.
Evidence validation precedes finance; the last step recomputes the complete
report against frozen inputs. The input hash binds assumptions and source facts.
Only registered ready tasks can run. No trading, dispatch, contracting, payment
approval, external code loading or third-party communication tool is registered.

Direct deterministic calculation is the numerical baseline and exactly matches
the scripted workflow. This is a functional integration check, not an independent
review or agent-benefit benchmark. No live LLM was run; its cost, latency and token
usage are unknown. Tests independently check the monetary decomposition, signed
reference, perfect-hedge limit, sensitivities, zero denominator, rounding, input
handling, source and report tampering, prerequisite order and forbidden actions.

Energy Data Insights boundary
-----------------------------

Source-derived metadata is pinned to EDI commit
``f4751cccf55ce444e965657841b8e10d517d6436``. ``edi_context()`` is an explicit,
bounded metadata adapter, not execution. Inspected ``bess_merchant_finance.py``
provides annual nonnegative merchant-margin/debt screening, which cannot represent
this signed monthly swap. ``metrics.py`` excludes negative observations and is
unsuitable for monetary basis. Neither is executed or duplicated; the new tool
only reconciles stipulated cash legs. Existing energy-agents role, orchestration
and digest capabilities are reused. The metadata records exact upstream blob
SHAs, package version and dependency boundary.

EDI energy-methods 0.1.1 requires Python 3.12+ and carries a separate noncommercial
license; appropriate rights are needed for commercial upstream use. The core
screen needs Python 3.11+ standard library only and vendors no EDI source.

Limits
------

No dispatch feasibility, forecasts, probabilistic risk reduction, actual contract
rights, accounting revenue recognition or collectability is verified. Capex,
debt, tax, inflation, collateral, counterparty default, termination, discounting
and cash-payment lags are excluded. Results cover only the supplied quarter,
without annualization or seven-year extrapolation. Decimal arithmetic retains
precision until display; cents use half-up rounding and aggregate totals round
once, so displayed monthly values can differ from their displayed total by cents.
Human treasury and contract review is required before any operational use.
