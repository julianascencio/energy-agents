Commissioning before the revenue start date
===========================================

**Synthetic decision example, not Fervo project economics or realised revenue.**
An asset owner's Project Controls Engineer must decide whether to pay for
commissioning acceleration. A Commercial Asset Manager supplies the revenue
eligibility assumption and its evidence. The buyer could be a developer, EPC
manager or infrastructure investor purchasing an auditable schedule/value review.
No customer fee or demonstrated saving is asserted.

News and selection
------------------

`Fervo's primary announcement, published 28 December 2026
<https://ir.fervoenergy.com/news-releases/news-release-details/fervo-energy-hits-another-landmark-milestone-cape-station>`_
reports GeoBlocks 2 and 3 reaching COD on 23 December, with PPA revenue starting
1 January 2027. The issuer reports successful testing and independent verification;
this example did not independently verify those claims. The distinction motivates
a reusable eligibility gate, not a reconstruction of its contracts. Tariffs,
early-energy receipts and acceleration costs are not supplied by that announcement.
The portfolio-wide contracted-revenue figure is not used as project cash flow.

The 28 December Ramat Beka EPC announcement has conditional effectiveness and
undisclosed milestone payments; Bolt's 28 December physical tolling announcement
has undisclosed fees. Both are retained as evidence gaps rather than priced from
nameplate capacity. The case history records these candidates and the due DOE
proposal check. No audience-level trending claim is made.

Reproduce offline
-----------------

.. code-block:: bash

   python -m pip install -e ".[dev,docs,quantum]"
   energy-agents-commissioning --case revenue-start --output outputs/revenue_start
   python examples/project_delivery/plot_commissioning_revenue_start.py
   python -m pytest tests/test_commissioning.py tests/test_commissioning_revenue_start.py

The existing command's default wind example is unchanged. ``export(output, case)``
and ``run_commissioning_agent(case)`` accept supplied cases. Packaged inputs are
``data/commissioning/revenue_start_case.json``; reusable prompts and handoffs are in
``data/commissioning/skill.json`` version 2.0.0. The export writes the exact inputs,
results, provenance catalogue and SHA-256 manifest. The gallery executes the same
runner and prints the physical/eligible energy and cash comparison.

Inputs and output contract
--------------------------

The existing bounded task DAG, minimum durations, mutually exclusive acceleration
options and spending cap remain required. EUR, MW, MWh and elapsed days are explicit.
All tasks and the gate share the same arbitrary day-zero. Date/timezone conversion
must happen upstream; do not mix calendar dates and relative offsets.

An optional ``revenue_gate`` object has **exactly** these fields:

.. list-table:: Revenue gate schema
   :header-rows: 1

   * - Field
     - Validation and meaning
   * - ``start_day``
     - Finite nonnegative number, including fractional days, from the common origin
   * - ``evidence_kind``
     - ``synthetic_assumption`` or ``user_supplied_contract``
   * - ``reference``
     - Nonblank evidence reference; metadata does not authenticate a contract
   * - ``interpretation``
     - Nonblank statement of the eligibility assumption and exclusions

Missing gate metadata is rejected. Omitting the entire gate preserves the old
ungated calculation and explicitly reports ``legacy_ungated_assumption``.
That compatibility default must not be mistaken for verified entitlement.
An explicit ``null`` gate, negative day, boolean, string, infinity or NaN is rejected.

Outputs retain ``days_saved`` and ``additional_energy_mwh`` as physical schedule
potential. New ``revenue_eligible_days_saved`` and ``revenue_eligible_energy_mwh``
represent the paid stream in this simplified model. Gross contribution and net
benefit use only the latter. Gate provenance and both revenue-start dates are
returned. Each package is recomputed and no action remains available.

Method and hand-checked results
-------------------------------

For baseline completion B, accelerated completion A and fixed gate G:

.. math::

   d_{eligible} = \max(B,G) - \max(A,G)

.. math::

   \Delta C = d_{eligible}\,24\,MW\,CF\,availability\,(price-variable\ cost)-cost

The horizon is only the interval of contribution brought forward, ending at the
baseline revenue start. There is no lifetime-energy or NPV claim. Both alternatives
have the same revenue gate and contract end. One constant revenue stream is
modelled; test-energy/merchant receipts before the gate, financing carry, damages,
tax, discounting, partial COD and resource/weather uncertainty are excluded.
If those matter, obtain evidence and extend the model before making a decision.

All following values are assumptions: 10 MW, 90% capacity factor, 100% availability,
EUR 70/MWh price, EUR 10/MWh variable cost, EUR 50,000 crew cost/budget. Mechanical
completion takes 14 days; commissioning takes 16 days or conditionally seven days
with the extra crew. No inspection or safety scope is waived. Day 30 is the assumed
revenue gate; these elapsed offsets are not Fervo's confidential schedule.

.. list-table:: Reference decision
   :header-rows: 1

   * - Metric
     - No action
     - Crew option
   * - Physical completion day
     - 30
     - 21
   * - Revenue start day
     - 30
     - 30
   * - Physical days / potential MWh brought forward
     - 0 / 0
     - 9 / 1,944
   * - Eligible days / eligible MWh brought forward
     - 0 / 0
     - 0 / 0
   * - Gross incremental contribution
     - EUR 0
     - EUR 0
   * - Acceleration cost
     - EUR 0
     - EUR 50,000
   * - Net incremental contribution
     - EUR 0
     - EUR -50,000

The ungated counterfactual values 1,944 MWh at EUR 60/MWh contribution, giving
EUR 116,640 gross and EUR 66,640 net. Its benefit is an assumption error in this
scenario, not a realised loss or measured saving from agents.

.. list-table:: Gate uncertainty: same crew and costs
   :header-rows: 1

   * - Gate day
     - Eligible days saved
     - Crew net benefit EUR
     - Recommended action
   * - 0 or 21
     - 9
     - 66,640
     - Crew, subject to human acceptance
   * - 25
     - 5
     - 14,800
     - Crew, subject to human acceptance
   * - 30 or 35
     - 0
     - -50,000
     - No action

Daily contribution is EUR 12,960, so the crew needs more than 50,000/12,960
(about 3.858) eligible days for positive benefit. At gate day 25 its break-even
cost is EUR 64,800. Price sensitivity is also exported at EUR 50, 75 and 100/MWh;
with gate day 30 none creates eligible days and no action still wins. Negative
contribution is preserved rather than clipped into an acceleration recommendation.

Permissions, handoffs and measurement
-------------------------------------

The existing Project Controls Engineer has cross-technology scope; no new agent
was created. A commissioning engineer supplies accepted dependencies/minimum
checks, the commercial role supplies the gate/reference/interpretation, and a
human project manager owns execution approval. These upstream and downstream
handoffs are documented requirements, not claimed executed human reviews.

The planner receives copied inputs and may call only ``rank_acceleration`` once,
then ``finish``, each with empty arguments. It cannot change the gate or schedule,
waive tests, place orders or sign contracts. Acceptance replays the calculation
against the immutable inputs. Tests include malicious context mutations and
forbidden/early actions. Scripted replay exactly matches the direct deterministic
baseline; this is functional parity, not independent review or agent superiority.
LLM runs, token counts, provider cost and latency remain unmeasured/unknown.

An optional live run uses the existing ``CommissioningChatCompletionsPlanner``
shown in :doc:`commissioning_business`, replacing ``reference_case()`` with
``revenue_start_case()``. It sends the case to the configured endpoint and may
incur provider charges; it is not part of this key-free example and was not run.

Energy Data Insights and provenance
-----------------------------------

The focused source-derived catalogue is pinned to EDI commit
``dce537aa8a57357b907b66022c95cdd1e32437c0``. The annual wind-finance and annual/monthly
BESS-finance methods do not provide this daily eligibility calculation. Unchanged
finance blobs are reused from the verified catalogue; wind finance was re-read.
``commissioning.edi_context()`` is an explicit bounded, read-only metadata adapter
with no remote retrieval or EDI execution. No unused scientific dependency is added.
The catalogue records energy-methods 0.1.1, Python >=3.12 and its noncommercial
licence/commercial permission requirement. Discovery is not execution.

Repository case history: ``docs/cases/2026-12-29-commissioning-revenue-start.md``.
Professional-role PRs #2, #21 and #22 are on the current main branch; #3 was merged
into the historical role branch. Earlier case PRs #40–50 were integrated by #51
on 28 December. This extends the commissioning case #5 with an explicit cash
eligibility boundary rather than repeating its ungated economics.
