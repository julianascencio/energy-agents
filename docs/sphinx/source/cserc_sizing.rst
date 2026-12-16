Conditional captive-solar battery budget
========================================

This offline audit helps a captive-solar developer or finance adviser check an
indicative battery allowance before seeking a supplier quote. It preserves an
unresolved difference between a published illustration and an additive reading
of an adjoining clause. It never certifies regulatory compliance.

Evidence and scope
------------------

The `CSERC listing <https://cserc.gov.in/Welcome/show_news>`_ dated 11 December
2026 says the Third Amendment is approved for Gazette notification, still to be
notified. The `primary PDF <https://cserc.gov.in/upload/upload_news/11-12-2026_1796986164.pdf>`_
contains the sizing provision and illustrations on PDF pages 4–5. Gazette
publication, consolidated rules and customer applicability remain unverified.
The 16 December secondary news date is not the event date.

The supported scenario is new captive solar of at least 5 MW, connected to the licensee network, with COD on or
after 1 July 2027. Hydro, expansions, earlier COD and other technologies are
rejected, not assigned zero obligations. The input demands an explicit MW
contract-demand equivalent and its basis; it does not convert MVA automatically.
The published example treats 10.5 MVA as a 10 MW baseline. That relationship
is reproduced as an illustration, not generalised as a power-factor rule.

Let R be solar MW and C the explicitly supplied demand equivalent in MW.
The two-hour worked-example recipe is 2 × (0.2 × min(R,C) + 0.5 × max(R−C,0)).
The additive-clause reading is 2 × (0.2 × R + 0.5 × max(R−C,0)).
The flat quote baseline is 2 × 0.2 × R. These are scenario definitions;
the tool does not determine which interpretation is legally authoritative.

For R=25 MW and C=10 MW, the budgets below use a **synthetic INR18,000/kWh**
equipment cost, with no price quote or investment recommendation implied.

.. list-table:: One-time conditional equipment allowance
   :header-rows: 1

   * - Scenario
     - MW / MWh
     - INR million
   * - Flat 20% quote
     - 5 / 10
     - 180
   * - Worked-example recipe
     - 9.5 / 19
     - 342
   * - Additive-clause reading
     - 12.5 / 25
     - 450

The worked recipe exceeds the flat quote by INR162 million. The interpretation
gap is a further INR108 million. These are budget differences, not savings,
revenue or avoided losses. An assumed INR100,000 review cost is reported
separately. Land, grid works, taxes, financing, replacement and service revenues
are excluded. Cost sensitivity at INR12,000/18,000/24,000 per kWh produces
worked-minus-flat differences of INR108/162/216 million and interpretation
gaps of INR72/108/144 million. No probability is assigned to either reading.

Workflow and reproduction
-------------------------

``data/cserc_sizing/skill.json`` contains the reusable user request, role
mandates, schema, tools, handoffs, output contract and acceptance criteria.
Evidence validation precedes the existing project-finance role, followed by
full report recomputation bound to original inputs. No new role is created.
The default scheduler is deterministic; parity is tested against direct
calculation. No LLM executed and its cost, latency and token metrics are unknown.
Arithmetic recomputation is not independent review.

.. code-block:: bash

   python -m pip install -e '.[dev,docs,quantum,mcp]' pandas
   energy-agents-cserc-sizing --output outputs/cserc_sizing
   python -m pytest tests/test_cserc_sizing.py

The core is standard-library-only and offline/key-free. JSON exports contain
inputs, report, workflow, reusable prompts and upstream catalogue. Custom inputs
use ``--case path.json`` and must match the packaged schema. There is no live
LLM or regulatory-approval mode. Source refresh is read-only and manual:

.. code-block:: bash

   python scripts/verify_cserc_source.py

This verifies only pinned PDF bytes. It cannot verify Gazette publication or
resolve interpretation; inspect the current regulator listing and notification
separately before any real use.

Bounded Energy Data Insights reuse
----------------------------------

At EDI commit ``f4751cccf55ce444e965657841b8e10d517d6436``, the source-derived
catalogue pins ``bess_service_envelope.py`` and its SHA-256. The optional adapter
executes the existing method without copying it. Under a synthetic DC-nameplate
basis, full initial SOC, 10% reserve and 95% discharge efficiency, the worked
19 MWh / 9.5 MW size supports only 8.1225 MW for two hours (16.245 MWh AC).
This illustrates a physical input-basis issue; it is not a CSERC efficiency
requirement, sizing correction or field test.

.. code-block:: bash

   # Python 3.12+; existing version and wheel hash are pinned
   python -m pip install --no-deps --require-hashes -r requirements/operations.txt
   energy-agents-cserc-sizing --edi --output outputs/cserc_sizing_edi
   python -m pytest tests/test_cserc_sizing_edi.py

The adapter rejects a changed upstream source hash. It does not simulate
charging, degradation, dispatch or grid constraints. EDI execution is marked
false unless requested. The upstream noncommercial licence must be addressed
before using that optional dependency in a paid offering. The core audit has
no EDI runtime dependency.

A plausible offering is a developer/lender budget review with an explicit
engineering and legal evidence handoff. Willingness to pay and delivery cost
are unmeasured. No procurement, application, contract, trade, physical control,
third-party contact or deployment is authorised by the workflow.

See :ref:`sphx_glr_gallery_business_plot_cserc_sizing.py` for the plotted scenarios
and sensitivity, and the repository case history for source comparisons and
publication/validation checkpoints.
