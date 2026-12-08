Shared solar and battery connection audit
====================================================================================================

Use the existing project-finance role to audit supplied schedules at a common
import/export meter. The intervention is a commercial review of schedules, not
an automated plant controller. The offline fixture is entirely **synthetic**.
No Glenrowan prices, connection settings or operating traces are asserted.

Run the example
----------------------------------------------------------------------------------------------------

.. code-block:: bash

   python -m pip install -e '.[dev,docs,quantum,mcp]'
   energy-agents-connection --output outputs/connection
   MPLBACKEND=Agg python examples/business/plot_shared_connection.py
   python -m pytest tests/test_connection.py

The core tool needs Python 3.11+, no network or key. JSON outputs preserve the
inputs, physical audit, results, reusable prompts, workflow and capability
catalogue. ``--case path.json`` accepts a different explicitly synthetic scenario
under the same schema; it does not authenticate real operating data. There is no
live market, LLM or control run in this example. Optional local EDI cross-check:

.. code-block:: bash

   # Python 3.12+; existing hash-pinned public wheel
   python -m pip install --no-deps --only-binary=:all: --require-hashes -r requirements/operations.txt
   energy-agents-connection --edi --output outputs/connection_edi

The adapter executes ``energy_methods.bess_service_envelope.screen_bess_service``
for each discharge hour. It passes internal MWh, beginning SOC, AC target MW and
discharge efficiency once. The source hash must match the inspected catalogue at
EDI commit ``c0b71c24cce5cb9244b7d7295cdd40643078c0e4``. EDI checks individual
discharge feasibility, not shared-meter flows, charging or economics. Its
noncommercial licensing requires appropriate rights for any commercial use.

Business decision and equations
----------------------------------------------------------------------------------------------------

A developer, optimiser procurement team or lender could pay for an auditable
schedule-diligence report before relying on a hybrid revenue forecast. Buyer
fees and willingness to pay are unmeasured. Compare supplied plans using net
cash margin over the same finite window, after a scenario wear allowance and
plan fee. No capital return, NPV, annualisation or realised revenue is calculated.

Each sample is exactly one hour. Solar, battery charge and discharge are AC MW;
stored energy is internal MWh. With charge efficiency ``eta_c`` and discharge
efficiency ``eta_d``:

.. code-block:: text

   E_after = E_before + charge * eta_c - discharge / eta_d
   requested_net = solar + discharge - charge
   solar_curtailment = max(0, requested_net - export_limit)
   meter_net = requested_net - solar_curtailment
   meter_cash = sum(meter_net * price)
   net_margin = meter_cash - discharged_MWh * wear_allowance - window_fee

The audit rejects power, energy and import-limit violations, simultaneous charge
and discharge, and export excess that solar curtailment alone cannot resolve.
Every schedule ends at its initial stored energy. Solar curtailment is an
explicit scenario assumption, not a command. Import/export receive the same
spot price. Imports at negative prices produce positive cash flow; solar
curtailment at negative prices can make unconstrained valuation understate cash.
The valuation-error column therefore remains signed.

Reference results and sensitivity
----------------------------------------------------------------------------------------------------

Twelve synthetic hours, 4 MW export/2 MW import, 2 MW/8 MWh battery, zero starting
energy, 95% charge and discharge efficiencies. Both plans charge 4 MWh and
discharge 3.61 MWh. Wear allowance AUD10/discharged MWh. The baseline discharges
during solar output; the alternative discharges in supplied higher-price hours
and pays an assumed AUD50 window fee.

.. list-table:: Synthetic AUD over 12 hours
   :header-rows: 1

   * - Metric
     - Overlapping
     - Shifted
   * - Meter cash
     - 720.00
     - 1,297.60
   * - Unconstrained minus meter cash
     - 220.50
     - 40.00
   * - Wear allowance
     - 36.10
     - 36.10
   * - Plan fee
     - 0.00
     - 50.00
   * - Net margin
     - 683.90
     - 1,211.50
   * - Solar curtailed (MWh)
     - 5.61
     - 2.00

The AUD527.60 net-margin difference combines price timing and reduced curtailment;
it is not wholly attributable to the connection audit or to agents. The total
alternative fee at equal margin is AUD577.60, holding all other inputs fixed.
At a flat AUD100/MWh, removing price timing leaves AUD311 improvement after the
AUD50 fee: 3.61 MWh less curtailment times AUD100/MWh. The gallery sweeps 2..8 MW
export limits and AUD0..300/MWh alternative discharge prices; outcomes can reverse.
No probability or confidence interval is inferred from this sensitivity sweep.

Evidence, workflow and limits
----------------------------------------------------------------------------------------------------

`Pacific Partnerships' primary announcement
<https://www.cimic.com.au/news-and-media/latest-news/pacific-partnerships/2026/glenrowan-bess-project>`_
is dated 24 November 2026. A
`1 December technical report
<https://www.energy-storage.news/fluence-to-retrofit-408mwh-ac-coupled-bess-at-victorias-glenrowan-solar-pv-plant-in-australia/>`_
attributes additional supplier details to 30 November. The supplier's public
LinkedIn page confirms the partnership, but displays a relative date; that is
not treated as an independently verified exact publication date. None of the
news figures substitutes for scenario data or demonstrates realised benefit.

``data/connection/skill.json`` contains the actual user prompt, role mandate,
schema, tool allowlist, handoffs, output contract and acceptance criteria.
Evidence runs before finance; finance recomputes the SHA256-bound audit. Failed
evidence blocks ranking, and scheduler instructions cannot dispatch controls or
skip dependencies. The scripted role workflow exactly matches the direct
deterministic baseline. No LLM executed; tokens, latency and cost are unknown.

Missing inputs include the actual connection agreement, time-varying limits,
PPA settlement, network charges, auxiliary loads, ramps, reactive-power needs,
ageing, forecasts and realised meter data. This arithmetic audit neither checks
network stability nor finds an optimal schedule. Human engineering and commercial
review remain necessary. Source-schema equality is not external authentication.

See the runnable :doc:`gallery/business/plot_shared_connection`.
