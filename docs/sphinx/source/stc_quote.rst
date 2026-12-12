Battery STC quote stress
========================

The 11 December 2026 Australian battery-program announcement proposes changes
from March 2027, **subject to regulations being made**. This example helps an
installer's finance team quantify a fixed-price quote book's exposure. It does
not determine legal entitlement, change a quote, create certificates or contact
customers. The customer book, price, costs and recovery are **synthetic**.

Decision and arithmetic
-----------------------

Compare the published baseline and proposed policies on identical assumed
certification dates. The baseline uses regulation 20(7)-(8) of the 1 October
2026 compilation. Sum each installation's weighted capacity tiers, multiply by
the date-specific factor, then round down once to whole STCs. Aggregate only
after per-installation rounding. Proposed rounding is assumed unchanged.
The code uses decimal arithmetic and rejects order dates, nominal capacity in
place of usable capacity, unsupported dates and unacknowledged proposals.

.. list-table:: March-April 2027 synthetic quote book
   :header-rows: 1

   * - Usable capacity/date
     - Installations
     - Baseline/proposed STCs per unit
     - Conditional exposure at AUD38/STC
   * - 20 kWh, 15 March
     - 10
     - 100 / 90
     - AUD3,800
   * - 28 kWh, 15 April
     - 5
     - 127 / 86
     - AUD7,790
   * - 50 kWh, 15 April
     - 2
     - 146 / 86
     - AUD4,560

The total is 425 fewer STCs, or AUD16,150 conditional margin exposure, assuming
the installer absorbs the change while keeping the customer's net price fixed.
The no-rule-change baseline has zero incremental policy exposure. This is not a
forecast of adoption, a loss already incurred or a benefit of using an agent.

Assume AUD50 review cost per installation (AUD850 total) and 50% exposure recovery
through a separately authorised resolution: conditional net recovery is AUD7,225.
No recovery costs AUD850; full recovery would net AUD15,300. Break-even recovery
is 5.263% at AUD38/STC. At assumed AUD30/40 per STC, exposure is AUD12,750/17,000.
Recovery does not follow automatically from identifying a pricing discrepancy.
Certificate prices are assumed net of fees and taxes; tax treatment, payment
latency, eligibility, contracts and customer consent have not been verified.

Reproduce and inspect
---------------------

.. code-block:: bash

   python -m pip install -e '.[dev,docs,quantum]'
   energy-agents-stc-quote --output outputs/stc_quote
   python -m pytest tests/test_stc_quote.py
   python examples/business/plot_stc_quote.py

The CLI exports inputs, report, CSV table, workflow trace, evidence, prompts and
EDI catalogue metadata. Use ``--case path.json`` for another synthetic scenario
within the frozen snapshot and 2027-2030 horizon. Do not change ``as_of`` to imply
a fresh legal review. A new source/version review is needed when rules change.

Workflow and boundaries
-----------------------

``data/stc_quote/skill.json`` saves the actual reusable user request, role
mandates, input schema, tools, evidence gates, handoffs and output contract.
The existing finance role is reused. Evidence validation precedes finance;
full-report recomputation binds the result to the original input. This is a
verification check, not independent review. Default execution uses no LLM or
network and matches the direct deterministic calculation exactly. LLM tokens,
cost and latency are unknown; there is no claimed agent improvement.

A caller-supplied planner may select only ready task IDs through the existing
orchestrator. Optional live planning needs a configured existing connector;
no live run is measured here. Planner callbacks are trusted code, not a sandbox.
They cannot add certificate, trading, quote-change or physical-control tools to
this workflow. Caller-planner activity is outside calculator telemetry.

``edi_context`` is a bounded metadata adapter pinned to EDI commit
``f4751cccf55ce444e965657841b8e10d517d6436``. Inspected hybrid dispatch handles
physical MW/MWh balances, not certificate counts or quote obligations. It is not
executed. Core dependencies are Python 3.11+ standard library; plotting uses the
repository's existing Matplotlib docs extra. No extra professional-role agent.

Source and acceptance limits
----------------------------

* `CER announcement, 11 December <https://cer.gov.au/news-and-media/news/2026/december/changes-announced-to-cheaper-home-batteries-program>`_.
* `DCCEEW proposal and factor tables <https://www.dcceew.gov.au/energy/programs/cheaper-home-batteries>`_.
* `Baseline regulation 20(7)-(8), October compilation <https://www.legislation.gov.au/F2001B00053/2026-10-01/2026-10-01/text/original/epub/OEBPS/document_1/document_1.html>`_.
* `DCCEEW certificate discount mechanics <https://www.dcceew.gov.au/energy/programs/cheaper-home-batteries/small-scale-technology-certificates>`_.

The proposed April tier table has a repeated March header on the department
page. The adjacent April prose and CER announcement resolve the intended date;
this is recorded in packaged evidence, not silently treated as enacted law.
The baseline legal factor uses certification for compliance, not ordering;
scenarios assume installation and certification occur on the same supplied day.
Final regulations, eligibility and actual certificates remain unresolved.
There is no bill-saving, battery sizing, dispatch or field-validation claim.

See :doc:`gallery/business/plot_stc_quote` for plots and the printed table.
