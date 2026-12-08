Solar export bill-credit audit
==============================

This offline advisory workflow supports a solar installer or household energy
adviser checking a proposed benefit estimate. It reuses the project-finance role,
evidence validation and dependency-aware orchestrator. It does not enrol customers,
change export limits, control equipment or validate a retailer bill.

The `WA Government announcement of 1 December 2026 <https://www.wa.gov.au/government/media-statements/Cook%20Labor%20Government/WA-households-to-benefit-from-new-Solar-Export-Rewards-program--20261201>`_
sets out peak credits of AUD0.05/kWh and off-peak credits of AUD0.015/kWh.
The program is a phased pilot. The `retailer program page
<https://www.synergy.net.au/Your-home/Solar-battery-and-EV/Solar-Export-Rewards>`_
was retrieved on 7 December 2026 after earlier access failures. It lists peak
credits from 3pm to 9pm and off-peak credits from 9pm to 3pm, subject to change.
It describes invitation, compatible equipment, metering and connectivity criteria;
this is not evidence that any particular customer qualifies. It also says higher
export limits are not expected until early to mid 2027 at the earliest.

The `terms PDF, version 1 dated 26 November 2026
<https://www.synergy.net.au/-/media/Documents/Terms-and-conditions/Synergy-Solar-Export-Rewards-terms-and-conditions.pdf>`_
was retrieved later on 7 December. Product Details items 2--5 confirm the windows
and specify that both rates are GST-exclusive. General Conditions clause 2.2
incorporates separate DEBS provisions, including GST, which remain unreviewed.
This tool still accepts only user-classified energy bins: it does not parse timestamps, validate time zones,
check meter data or determine customer eligibility. Approved export limits and
participation must be verified separately. Retrieval and review of this PDF do
not complete review of all incorporated documents or authorize any controls.

Reference calculation
---------------------

All customer quantities are **synthetic**, over one explicitly specified year:
800 kWh peak exports, 3,200 kWh off-peak exports, and AUD60 assumed incremental
participation/monitoring cost. The cost is not an announced program fee.
Results use the GST-exclusive rates; no GST addition, recovery or adjustment to
the assumed cost is modelled. They are not a forecast of the final invoiced amount.

.. list-table:: Conditional scenario, AUD/year
   :header-rows: 1

   * - Quantity
     - Result
   * - Baseline with no export credit
     - 0
   * - Correct band-weighted gross credit
     - 88
   * - Incorrect all-peak-rate estimate
     - 200
   * - Gross-credit overstatement
     - 112
   * - Conditional net increment after assumed cost
     - 28
   * - Break-even incremental cost
     - 88

The formula is the sum of exported kWh times the corresponding AUD/kWh rate.
Decimals preserve arithmetic; total rounding to cents is illustrative, not verified
retailer rounding. Generated PV energy is not exported energy. No annualisation,
import-bill savings, battery arbitrage, hardware investment return or dynamic-limit
uplift is inferred. No actual customer savings or agent advantage is established.
The gallery varies the peak share while holding annual exports fixed; this is a
sensitivity assumption, not a physically feasible dispatch recommendation.

Evidence -> finance -> recomputation binds the full report to the original case.
Invalid evidence blocks downstream tasks; unregistered actions and premature
handoffs are rejected. Recomputation is not independent review. The versioned
request, role mandates, schema, permissions, handoffs and output contract are in
``data/export_credit/skill.json``. No LLM executed; tokens, model cost and latency
are unknown. Direct deterministic and workflow outputs are tested for parity.

The bounded ``edi_context()`` adapter exposes source-derived metadata at EDI commit
``c0b71c24cce5cb9244b7d7295cdd40643078c0e4``. The inspected ``simulate_hybrid`` models
MW/MWh supply and storage balance, not approved metered exports. It is not executed;
curtailed energy must not be relabelled payable exports. No EDI code is vendored.
Core execution requires only Python 3.11+ standard library.

Reproduce
---------

.. code-block:: bash

   python -m pip install -e '.[dev,docs,quantum,mcp]'
   python -m pip install --no-deps --require-hashes -r requirements/operations.txt
   energy-agents-export-credit --output outputs/export_credit
   python -m pytest tests/test_export_credit.py
   python examples/business/plot_export_credit.py
   sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html

Exports include exact inputs, workflow/report and EDI metadata. No keys/network
are needed. A manually reviewed synthetic scenario can be supplied with ``--case``.
Live customer use requires separately verified terms, evidence and a revised input
contract; this version deliberately does not claim that support.
