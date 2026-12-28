Storage tariff and annual funding hurdles
=========================================

**Synthetic illustration in INR. No field validation, actual bid recommendation,
IEEFA model replication or bankability certification.**

Business decision and evidence
------------------------------

IEEFA published `The economics of India's standalone battery storage projects
<https://ieefa.org/resources/economics-indias-standalone-battery-storage-projects>`_
on 23 December 2026. Its research highlights the difference between low auction
tariffs and financially sustainable delivery. The associated
`report <https://ieefa.org/sites/default/files/2026-12/The%20economics%20of%20India%E2%80%99s%20standalone%20battery%20storage%20projects_1.pdf>`_
(sections 2 and 3.5) distinguishes financing assumptions and potential additional
revenue. These are research findings, not audited project cash flows.

A developer's finance analyst needs to know whether a proposed fixed capacity
tariff covers every annual obligation as well as an equity-return hurdle. A
possible customer is a developer or lender paying for an auditable pre-bid
scenario review. No customer, revenue or willingness to pay is validated here.
The intervention is an annual cash reconciliation before the tariff is accepted
for further review. The KPI is the conditional tariff gap and worst annual
funding shortfall, not realised revenue uplift.

This extends the existing finance analyst and dependency-aware orchestrator.
It does not add a professional role. Unlike the storage-bid example's staged
preparation budget, this case examines operating-period cash timing. Unlike the
partial day-ahead swap in PR #45, it has no floating reference leg or merchant
market settlement. It does not duplicate EDI's dispatch or merchant models.

Inputs and scope
----------------

The packaged ``data/storage_tariff/case.json`` is the complete reproducible input.
All numerical project parameters below are **invented assumptions**, not extracted
from the research report or any specific tender. A lakh is 100,000 INR; no FX
conversion is used.

.. list-table:: Synthetic project assumptions
   :header-rows: 1

   * - Input
     - Value / timing
   * - Paid capacity basis
     - 100 MW; assumed two-hour battery context, no energy feasibility calculation
   * - CAPEX / grant / initial debt
     - INR 2,000m / 300m / 1,200m, all at time zero
   * - Initial equity
     - INR 500m = CAPEX minus grant minus debt
   * - Horizon / loan tenor
     - 12 / 10 operating years
   * - Debt / equity hurdle / cash-cover target
     - 9% annual / 12% annual / 1.25 times debt service
   * - Proposed fixed tariff
     - INR 200,000/MW/month, constant nominal
   * - Annual billable-capacity fractions
     - 1, 1, 1, 1, 1, 0.90, 0.95, 0.95, 0.90, 0.90, 0.85, 0.85
   * - Cash costs
     - INR 40m/year, plus INR 100m augmentation in year six

Annual billable fractions are assumptions, not degradation rates, actual
availability or a contractual penalty algorithm. Cash costs must include every
cost the caller wants screened. The grant is assumed received at time zero,
without clawback. Delayed grants need a different financing model. Taxes,
working capital, reserves, financing fees and terminal value are excluded.
All cash is aggregated at year-end; intra-year liquidity is untested. The
augmentation assumption is not an engineering design or warranty requirement.
Uncontracted merchant revenue is rejected, not silently counted as contracted
cash. Real project use requires an authorized contract, engineering and finance
review, with a different validated model for omitted terms.

Calculation and baseline
------------------------

For year ``y``, the revenue coefficient is ``c_y = 12 * MW * payment_factor_y``.
At fixed tariff ``T``, revenue is ``T * c_y``. Level annual debt payment is
``D = debt / sum((1 + debt_rate)**(-y), y=1..loan_tenor)``. Payment is zero after
the loan tenor. Equity cash is revenue minus cash costs minus debt service.

The cash tariff floor is the maximum of
``(cash_cost_y + cash_cover_target * debt_service_y) / c_y`` over all years.
Debt-free years still require nonnegative operating cash, but their cash-cover
ratio is undefined. A zero coefficient with positive obligations is explicitly
infeasible; the required tariff is null with the offending years listed.

The equity floor solves zero pre-tax equity NPV at the requested hurdle:
initial equity plus the discounted costs and debt payments, divided by discounted
revenue coefficients. The required tariff is the greater of the cash and equity
floors. This avoids an ambiguous IRR root and does not claim an audited DSCR.

The deliberately weak baseline uses the ratio of summed required cash to summed
revenue coefficients, then applies the same equity floor. It hides annual
liquidity mismatches. It is a deterministic analytical comparison, not a measured
single-agent or LLM benchmark.

.. list-table:: Executed example, conditional model outputs
   :header-rows: 1

   * - Scenario
     - Tariff INR/MW/month
     - Equity NPV INR million at 12%
     - Worst target shortfall INR million
   * - Illustrative bid
     - 200,000.00
     - -426.70
     - 157.73
   * - Average-year baseline
     - 259,751.05
     - 0.00
     - 93.20
   * - All-year requirement
     - 346,046.42
     - 616.25
     - 0.00

The year-six augmentation and lower billable fraction bind. A tariff increase
of INR 146,046.42/MW/month above the illustrative bid clears this limited screen.
The INR 93.20m hidden shortfall is an exposure identified, not a realised saving.
The positive NPV at the all-year floor is a conditional cash-flow calculation,
not an asset valuation or claimed investor return.

The gallery prints one-at-a-time sensitivity: 11% debt interest requires
INR 365,464.95/MW/month; excluding the assumed year-six augmentation requires
INR 253,453.83. Raising the equity hurdle to 16% or removing the assumed upfront
grant does not change the base all-year floor because the cash target still
binds. Removing costs is sensitivity, not a recommendation to omit maintenance.
No probabilities, market forecast or risk-adjusted result are inferred.

Reusable workflow and permissions
---------------------------------

Actual user, role and scheduler prompts, input schema, handoffs, output contract
and acceptance criteria are versioned in ``data/storage_tariff/skill.json``.
``run_workflow`` passes an isolated case through evidence validation to the
existing ``project_finance_analyst``. The finance step recomputes the exact
input-bound audit. Failed evidence blocks finance. Only ready registered tasks
can be delegated; supplied text cannot create tools or modify the original input.
The runners expose no network, trading, controls, purchase or messaging tools.
This is application-level orchestration, not a sandbox for arbitrary callbacks.

The default planner is scripted. It has been executed and compared with direct
calculation for equality; no LLM has been run. LLM tokens, cost and latency remain
unknown. An optional caller-supplied planner may use the existing orchestrator
interface with the same ready-task gate, but such a run would require separate
cost, privacy and numerical validation. No live call is needed for this example.

Bounded Energy Data Insights adapter
------------------------------------

The capability snapshot is pinned to commit
``f4751cccf55ce444e965657841b8e10d517d6436`` of
`Energy Data Insights <https://github.com/julianascencio/energy-data-insights>`_.
``edi_crosscheck`` executes only ``wind_project_finance.constant_annual_debt_payment``
with one USD of principal to obtain a **dimensionless annual repayment factor**.
It then multiplies by the explicitly INR scenario principal. This is homogeneous
amortization arithmetic, not FX conversion or relabelling a wind model as storage.
The source hash must match the inspected file. The result is recorded separately
in ``edi_execution.json``; metadata discovery alone is not execution.

The inspected ``bess_merchant_finance`` module uses EUR merchant contribution and
monthly repayment timing, so it is not invoked. EDI ``energy-methods==0.1.1`` needs
Python 3.12+; the selected module is standard-library-only. Its wheel and source
hashes, symbols, limitations and licensing are in ``edi_capabilities.json``.
No upstream source is vendored. EDI is under ASVA Noncommercial 1.0; commercial
use needs separate written rights before any paid offering uses the adapter.

Reproduce and inspect
---------------------

Core offline path needs Python 3.11+ and no keys or network after installation::

    python -m pip install -e ".[dev,docs,quantum]"
    PYTHONPATH=src python -m energy_agents.business.storage_tariff --output outputs/storage_tariff
    PYTHONPATH=src python -m pytest tests/test_storage_tariff.py
    ruff check .
    python -m build
    PYTHONPATH=src MPLBACKEND=Agg sphinx-build -E -a -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html

The installed entry point is ``energy-agents-storage-tariff``. The CLI exports
inputs, report, workflow, capability metadata, prompts and EDI execution status.
``--case`` accepts a local JSON scenario; it does not fetch external data.
For the optional source-verified EDI cross-check on Python 3.12+::

    python -m pip install --no-deps --only-binary=:all: --require-hashes --index-url https://pypi.org/simple -r requirements/operations.txt
    PYTHONPATH=src python -m energy_agents.business.storage_tariff --edi --output outputs/storage_tariff_edi

The full repository suite also needs its MCP and optional quantum backends as
specified in the quality workflow. The strict documentation build uses the pinned
operations backend for existing gallery examples. The new core calculation itself
has no external dependency.

.. seealso::

   :doc:`gallery/business/plot_storage_tariff` for the executed plot and sensitivity
   table; ``docs/cases/2026-12-26-storage-tariff.md`` for source selection and run history.
