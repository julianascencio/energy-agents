Battery auction fixed-revenue audit
===================================

A developer, lender or project-finance analyst reviewing Brazil's 4 December
2026 battery auction can confuse the locational selection index with the
annual fixed-revenue rate. This advisory tool reconciles the two without
submitting bids, fetching data, executing trades or controlling assets.

Observed fixture and method
---------------------------

The packaged fixture contains two provisional CCEE rows (Aracati B02 and B03),
not the entire auction. The MME consolidated Portaria 136/2026, Annex I Article 2
paragraph 12, defines ``Pdisp = (RFdisp / Disp) * beta``. Consequently,
``RFdisp = Pdisp * offered_MW / beta``. Capacity is offered MW, not nameplate MW.
Beta is explicitly sourced, never inferred from geography.

.. list-table:: Annual reconciliation, BRL
   :header-rows: 1

   * - Project
     - Naive price times MW
     - Reconstructed and reported RF
     - Interpretation gap
   * - Aracati B02
     - 37,955,700
     - 42,173,000
     - 4,217,300
   * - Aracati B03
     - 68,607,000
     - 76,230,000
     - 7,623,000

The combined R$11,840,300/year difference is 10% of reported fixed revenue.
It is an avoided *interpretation error*, not additional project revenue or
realised savings. The 15-year unindexed table total is R$1,776,045,000; this is
not a discounted valuation or forecast of actual receipts. Costs, taxes,
indexation and operating deductions are not modelled. The gallery's uniform
payment reductions are explicitly hypothetical sensitivity assumptions, not a
calculation of contractual penalties. At 20% reduction, the illustrative
annual payment is R$94,722,400, before costs and taxes.

Decimal strings preserve cents and three-decimal MW. Independently rounded
selection prices and fixed revenues need not invert exactly: the annual
reconciliation bound is ``0.005 * MW / beta + 0.005`` BRL. Term comparison also
allows propagation of displayed annual cents. These are rounding bounds,
not statistical confidence intervals. An inconsistent row remains visible and
fails the workflow; no row is silently corrected.

Workflow and authority
----------------------

The existing project-finance role is reused. Deterministic evidence validation
hands an isolated, hashed case to finance. A final step recomputes the complete
report and rejects stale or altered handoffs. This is arithmetic verification,
not an independent review or validation of source authenticity. A supplied
planner can only select ready tasks; it cannot change inputs, add tools, skip
dependencies or authorize external actions. The default planner is deterministic.
No live LLM, cost, token or latency benchmark was measured, and no agent advantage
is claimed over direct deterministic execution.

``data/award/skill.json`` packages the reusable request, mandates, schema,
permissions, evidence requirements, handoffs, output contract and acceptance.
``edi_context()`` exposes a source-derived Energy Data Insights catalogue pinned
to commit ``c0b71c24cce5cb9244b7d7295cdd40643078c0e4``. Its inspected BESS catalogue
supports project provenance and capacity scopes, not auction-price arithmetic.
This bounded adapter is metadata only; no EDI retrieval or method execution
occurred. Core dependencies are Python 3.11+ standard library only.

Reproduce offline
-----------------

.. code-block:: bash

   python -m pip install -e '.[dev,docs,quantum,mcp]'
   python -m pip install --no-deps --require-hashes -r requirements/operations.txt
   energy-agents-award --output outputs/auction_revenue
   python -m pytest tests/test_award.py
   python examples/business/plot_auction_revenue.py
   sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html

The CLI exports inputs, report, workflow trace and EDI metadata. It returns a
failure exit for unresolved arithmetic and removes any prior successful report.
The full gallery uses the repository's pinned EDI operations backend for other
examples. No keys are needed. For a live refresh, manually retrieve the public
sources, preserve the snapshot/date, transcribe reviewed rows into the documented
schema and pass ``--case path.json``. The tool does not verify online updates.
The current product-specific schema only supports provisional 15-year rows.

Sources and limitations
-----------------------

* `CCEE observed rows, published 4 December 2026 <https://leilaopublico.ccee.org.br/LRCAP/ResumoVendedor.aspx?q=YrUpM5RudAXEuTlTUlHoGw%3D%3D>`_
* `MME consolidated Portaria 136/2026 <https://www.gov.br/mme/pt-br/acesso-a-informacao/legislacao/portarias/2026/portaria-normativa-mme-n-136-2026.pdf>`_
* `ANEEL 4 December announcement <https://www.gov.br/aneel/pt-br/assuntos/noticias/2026/leilao-de-baterias-realizado-hoje-contrata-824-mw-em-baterias-e-preve-r-5-51-bilhoes-em-investimentos>`_

Results remain subject to qualification. Rule Article 5 permits performance
reductions to monthly payments; Article 9 addresses indexation and prohibits
additional revenues outside the CRCAP for the specified uses. This narrow
calculation is not a full legal, eligibility, settlement or bankability review.
It does not add merchant arbitrage revenues. Refresh evidence and obtain human
review before financial decisions. Customer pricing, implementation costs,
willingness to pay and realised losses avoided remain unknown.

.. autofunction:: energy_agents.business.award.audit_awards

.. autofunction:: energy_agents.business.award.verify_handoff
