AgNes storage evidence and fee allowance
================================================================================

The 23 December 2026 Bundesnetzagentur announcement creates a near-term evidence
review need for German storage developers and their investment teams. This example
helps a project-finance analyst avoid omitting a future financing-fee allowance
when grandfathering is unconfirmed. It does not decide eligibility or recommend
accelerating orders. A possible commercial service is a documented investment-model
and evidence review; customer willingness to pay and delivery cost are unknown.

Evidence and scope
------------------

The `German decision (22 December) <https://www.bundesnetzagentur.de/1059162>`_
controls; the English version is a nonbinding courtesy translation. The reviewed
provisions are Tenor 1.2, 2(4), 10.1, 17.6 and 21 and reasons 388–389/921–926.
Notification is 1 January 2027; financing fees start in 2029. Component-order
commitments of at least 50% and material exit losses are distinct from a board
approval. The 25% loss indicator is sufficient evidence of materiality, not a
mandatory minimum: lower losses need individual assessment. Evidence is due to the
network operator by 31 March 2027. Remaining statutory conditions are not tested.

The `press announcement <https://www.bundesnetzagentur.de/SharedDocs/Pressemitteilungen/DE/2026/20261223_Agnes.html>`_
estimates an initial EUR4–7/kW/year. These are not fixed annual rates. Standalone
storage financing fees use contracted withdrawal capacity; the tool rejects
co-located storage and does not infer a second fee on exports. Dynamic fees,
taxes, connection charges and other costs remain outside this allowance.

Runnable synthetic example
--------------------------

.. code-block:: bash

   python -m pip install -e '.[dev,docs,quantum]'
   energy-agents-agnes --output outputs/agnes
   python -m pytest tests/test_agnes.py

All project quantities and documentary references are invented. The example uses
50 MW contracted withdrawal, 70 MW contracted feed-in, 15 full operating years
(2029–2043), flat nominal tariffs and end-year payments discounted at 8% to the end
of 2028. The EUR20 million denominator is component acquisition/manufacturing cost,
not total project capex. EUR11 million binding orders dated 20 December and EUR4
million assessed exit losses imply 55% and 20%. The resulting state is
``case_by_case_loss_review``. No fee exemption is deducted in any screen state.

.. list-table:: Modelled financing-fee allowance, not realised loss or savings
   :header-rows: 1

   * - Assumed EUR/kW/year
     - Annual EUR
     - 15-year PV EUR
   * - 4.00
     - 200,000
     - 1,711,895.74
   * - 5.50
     - 275,000
     - 2,353,856.64
   * - 7.00
     - 350,000
     - 2,995,817.54

Against a zero-fee model, the PV column is the omitted allowance. Incorrectly
charging both the 50 MW withdrawal and 70 MW feed-in would show EUR660,000/year
at the midpoint, overstating this financing fee by EUR385,000/year. Neither
comparison demonstrates agent benefit. These are deterministic accounting baselines.
Actual exemption duration, future annual prices, inflation and all-in project
cash flows are unknown. The output is not project NPV or a bankable valuation.

Workflow and upstream adapter
-----------------------------

The versioned ``data/agnes/skill.json`` contains the reusable user request, role
mandates, exact input contract, allowed tools, handoffs and acceptance criteria.
The existing project-finance role is reused. Evidence validation precedes finance;
the last task recomputes the full report against the original input. This catches
tampering and stale handoffs but is not independent review. Unsupported actions
and out-of-order delegation are rejected. There are no tools for sending evidence,
placing orders, changing contracts or controlling assets. Source text is data.

The default path is offline, key-free and standard-library-only. It exports inputs,
workflow/report and versioned EDI metadata. No LLM is executed; token use, model
cost and model latency are unknown. Direct calculation and workflow parity are
tested. No scientific superiority or field validation is claimed.

Optional upstream execution uses the existing hashed dependency; Python 3.12+:

.. code-block:: bash

   python -m pip install --no-deps --require-hashes -r requirements/operations.txt
   energy-agents-agnes --edi --output outputs/agnes_edi
   python -m pytest tests/test_agnes_edi.py

``edi_margin_bridge`` checks the installed module's SHA-256 against source inspected
at EDI commit ``f4751cccf55ce444e965657841b8e10d517d6436``. It calls
``discharged_energy_mwh`` and ``required_captured_margin_eur_per_mwh`` from
``bess_merchant_finance``; it does not copy their implementation. With 100 MWh
purchased per equivalent cycle, one cycle/day, 90% round-trip efficiency, 95%
availability and 98% annual retention, first-year discharge is 31,207.5 MWh.
The midpoint's EUR4.125 million undiscounted fee needs an additional
EUR10.1120/MWh of uniform captured margin across the modelled discharge. This is
an undiscounted funding hurdle, not a market-price forecast. Incremental fees must
not already be included in the margin. The EDI model uses 365-day years and does
not validate dispatch feasibility. An execution receipt is separate from discovery
metadata. No live market or account connection is used; fresh sources and real
customer evidence require a separate reviewed input adapter.

.. seealso::

   :doc:`gallery/business/plot_agnes_storage`
