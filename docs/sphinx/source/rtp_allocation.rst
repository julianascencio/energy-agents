RTP fuel-credit reconciliation
==============================

Georgia PSC's 15 December 2026 vote, reported that day by participating intervenor
SELC, motivates a monthly accounting audit for utility finance teams and regulatory
consultants. The official filed stipulation was retrieved on 18 December; the
signed final order remains unverified. This is a **synthetic, partial fixed-cost
scenario**, not a tariff calculator, compliance opinion or customer bill forecast.

The scoped method applies actual RTP energy shares to existing fixed-cost
categories and projected shares to new natural-gas firm transportation/storage.
It compares that result with using actual load throughout and reconciles prior
preliminary bookings. The total eligible denominator explicitly includes RTP in
this illustration. Its real accounting boundary requires confirmation.

.. list-table:: Synthetic January–March 2027, nominal USD
   :header-rows: 1

   * - Quantity
     - Result
   * - Incremental fuel credit for listed categories
     - 2,490,000
   * - All-actual-load comparator
     - 2,090,000
   * - Signed allocation difference
     - 400,000
   * - Previously booked incremental credit
     - 2,400,000
   * - True-up
     - 90,000
   * - Matching base-revenue change
     - -2,490,000
   * - Modelled regulatory-balance increase
     - 2,490,000
   * - Assumed review fee, separate from accounting amounts
     - 30,000

The source's USD75,000 annual specialized-assistance ceiling is not a service
price or approved budget for this example. Customer savings and commercial ROI
remain unknown. Adding fuel credits to a regulatory asset would double-count the
same transfer as a benefit. Recovery classes and timing remain unresolved.

Actual RTP shares are 10%, 20%, 40%; projected shares are 30% in all three months.
Total eligible energy is an assumed 1,000 MWh per month. Existing FT costs are
USD1m/1.2m/1m, new FT USD2m each month, resale adjustments USD-0.1m/-0.2m/0.
No volume or cost is an observation about Georgia Power. The gallery sweeps the
projected share from 0% to 50% and preserves adverse/reversed allocation differences.
This sensitivity is not a probability distribution. No annualisation, discounting,
tax, full hourly marginal-cost or non-dispatchable PPA calculation is included.

Reusable capability
-------------------

``business.rtp_allocation`` reuses the existing project-finance role and bounded
orchestrator. ``data/rtp_allocation/skill.json`` contains the actual reusable
request, mandates, schema, allowlist, handoffs, output contract and acceptance.
Evidence must match the pinned snapshot; amounts use bounded decimal strings;
duplicate months/categories, invalid denominators and unknown costs fail closed.
Input hashes and complete recomputation protect handoffs. No journal, message,
purchase, trade or control runner exists. Recalculation is not independent review.

EDI's source-derived catalogue is recorded at commit
``f4751cccf55ce444e965657841b8e10d517d6436``. Inspected energy-metric and wind-finance
methods cannot perform signed monthly fuel/base allocations. ``edi_context``
returns bounded metadata only; no EDI analysis is executed by this case and no
unrelated method is presented as an integration. Core execution is standard-library
Python 3.11+. The existing full gallery has its separate pinned EDI dependency.

Direct deterministic arithmetic and the scripted workflow match exactly.
No LLM ran; tokens, model cost and latency are unknown. No measured agent benefit
or field validation is claimed. A plausible offering is a reproducible monthly
ledger review for utility accounting teams or regulatory consultants; willingness
to pay and actual delivery cost have not been measured.

Reproduce
---------

.. code-block:: bash

   python -m pip install -e '.[dev,docs,quantum,mcp]'
   energy-agents-rtp-allocation --output outputs/rtp_allocation
   python -m pytest tests/test_rtp_allocation.py
   MPLBACKEND=Agg python examples/business/plot_rtp_allocation.py
   # Optional public retrieval; checks bytes, never promotes the filing to final law:
   python scripts/verify_rtp_source.py
   # Existing whole-gallery dependency, not used by this case:
   python -m pip install --no-deps --require-hashes -r requirements/operations.txt
   MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html

The offline CLI saves inputs, report, workflow, prompts and EDI metadata. ``--case``
accepts alternative synthetic ledgers. A failed rerun removes an old report from
that output directory so a stale success is not mistaken for the new result.
There is no live-account or live-LLM mode.

Sources and limitations
-----------------------

* `SELC event statement, 15 December <https://www.selc.org/press-release/georgia-regulators-require-data-centers-to-pay-for-additional-categories-of-fuel-costs/>`_
* `PSC filing 229589, 1 December <https://psc.ga.gov/search/facts-document/?documentId=229589>`_:
  stipulation sections 2–4 and 9; transmittal confirms only addition of a signatory.
* `Official ZIP <https://services.psc.ga.gov/api/v1/External/Public/Get/Document/DownloadFile/229589/110652>`_:
  SHA256 and member identity are recorded in ``data/rtp_allocation/evidence.json``.

The final signed order, audited costs, final denominator definitions, complete
hourly methodology, recognized balances and recovery classes remain required for
real accounting. The official pre-vote proposed order was also read and was not
used as evidence of a completed vote. Nothing in this example certifies an invoice,
authorizes a posting or guarantees future recovery.
