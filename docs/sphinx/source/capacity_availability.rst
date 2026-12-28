Standalone-storage capacity availability audit
==============================================

Spain's `P.O.17 <https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-26905>`_
was published on 22 December 2026 and takes effect the following day. It develops
the capacity-market rules; publication is not an auction award or revenue.
Section 12.3(1)(a) verifies standalone-storage availability using mean available
capacity during annual stress hours. Dispatch alone is not that measure.

This reusable audit supports a developer's or lender's project-finance analyst
checking an availability exposure model. It uses the existing finance role and
orchestrator. A plausible offering is a documented regulatory-model review;
fees, delivery costs and willingness to pay are unknown. No commercial ROI claim.

Calculation and boundaries
--------------------------

`Order TED/966/2026 <https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-19329>`_
Article 20(1) sets gross monthly remuneration using awarded firm MW times the
provider's award price, divided by 12. Article 27(a) uses a different price:
the auction-average price for the annual availability obligation.

.. code-block:: text

   Pdisp = sum(hours * (net_MW - declared_unavailable_MW)) / sum(hours)
   Pinc = min(0, Pdisp - awarded_firm_MW)
   signed_obligation = Pinc * auction_mean_EUR_per_firm_MW_year * 1.2

Average before clipping. Do not substitute measured dispatch or cap each hour's
availability at awarded MW. The tool shows both incorrect comparators.
It preserves the source's nonpositive obligation sign and also reports a positive
deduction. There is no invented cap at gross remuneration.

**Synthetic inputs, not an actual award or field validation:** full year 2027,
25 MW net capacity, assumed 20 firm MW award, own price EUR60,000/firm-MW/year,
auction mean EUR50,000/firm-MW/year. Of 438 assumed stress hours, 380 have 22 MW
available and 5 MW dispatched; 58 have zero available and dispatched. All bins are
stipulated disjoint and exhaustive. No official schedule or firmness coefficient
is inferred. Range checks cannot establish genuine data completeness.

.. list-table:: Synthetic annual results
   :header-rows: 1

   * - Quantity
     - EUR
   * - Gross remuneration
     - 1,200,000.00
   * - Availability deduction only
     - 54,794.52
   * - Gross less availability deduction only
     - 1,145,205.48
   * - Incorrect dispatch-based deduction
     - 939,726.03
   * - Incorrect hourly-clipped deduction
     - 158,904.11

The EUR884,931.51 dispatch-basis overstatement is a model-interpretation difference,
not avoided actual loss or incremental revenue. The gallery varies fully
unavailable stress hours with the other hours at 22 MW; this is a sensitivity,
not a probability forecast. Output excludes tests, activation, disqualification,
guarantees, other obligations, taxes, costs, financing and payment timing. It is
not total settlement or profit. Battery state of charge, duration, metering and
operator acceptance are not modelled. Only standalone storage and a full annual
service period are supported; hybrids, demand and partial years are rejected.

Evidence and workflow
---------------------

``data/capacity/evidence.json`` pins publication/effective dates, PDF SHA-256 values
and the reviewed partitions. ``skill.json`` contains the reusable user request,
mandates, input contract, tools, evidence gates, handoffs and acceptance criteria.
Evidence validation precedes finance; exact frozen-input and report checks reject
stale or changed handoffs. This consistency check is not independent review.
No external action, settlement approval, trade or control is supported.

``edi_context()`` returns source-derived metadata pinned to EDI commit
``f4751cccf55ce444e965657841b8e10d517d6436``. Its ``repairable_availability`` method
could generate hypothetical expected downtime under Markov assumptions, but those
expectations are not declared unavailable MW. No automatic conversion, EDI
execution or source copying occurs. Dependencies and licensing are documented in
``edi_capabilities.json``. No duplicate reliability predictor or new agent.

The default workflow is deterministic, offline and key-free. Direct/workflow
numerical parity is tested; no LLM ran and LLM tokens, cost and latency are unknown.
No agent superiority is claimed.

Reproduce
---------

.. code-block:: bash

   python -m pip install -e '.[dev,docs,quantum,mcp]' pandas
   python -m pip install --no-deps --require-hashes -r requirements/operations.txt
   energy-agents-capacity --output outputs/capacity
   python -m pytest tests/test_capacity.py
   ruff check .
   python -m build
   MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html

The CLI exports inputs, report, workflow, reusable prompts and EDI metadata.
``--case path.json`` accepts other explicitly synthetic scenarios under the same
contract. Optional live source verification is manual: retrieve the cited BOE
texts/PDFs, verify amendments and applicability, and review the evidence contract
before any code change. There is no live execution mode or regulatory certification.
