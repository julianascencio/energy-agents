Advance-nomination supplier exposure
====================================

A utility supplying a large data centre needs to distinguish delivered load from
fixed-price nominated volume. This reusable review package supports a supply
portfolio analyst and commercial risk committee. A plausible paid offering is a
contract-data reconciliation and exposure-review service; no customer, sale,
field validation or realised benefit is claimed.

News and evidence
-----------------

On 24 December 2026, MINA reported EPCG's withdrawal of a shareholder meeting
called to consider the data-centre supply agreement. The new source recovered
on 27 December is an `EPCG-hosted framework PDF
<https://back.epcg.com/storage/editor-uploads/V0rwx3reNTXvXAqNIZT50bqSS9EwyD7lrL4OyY3q.pdf>`_,
dated 15 December. Its nomination terms merit a narrower model than simply
assuming a buyer can choose each realised hourly price. The announcement itself
remains a `secondary report of a company statement
<https://mina.news/article/epcg-otkazana-skup%C5%A1tina-akcionara-o-snabdijevanju-budu%C4%87eg-data-centra>`_.
The official news page remained inaccessible.

The 36-page PDF's SHA-256 is
``114b61c2c5fcc9c3f34e5efbbb8dca4ef1dbb84d8386d5954f4757829668ae2b``.
Pages 1, 3, 5-6, 9-14 and 28 were visually inspected. Clause 2.5 makes several
provisions conditional on approvals. We have not verified legal effectiveness,
all conditions, the controlling language, later amendments or the complete file.
The case does not assert that every provision is ineffective.

Clauses 4.1-4.5 and 6.3 distinguish an all-in fixed price of EUR 85/MWh on
nominated volumes from market-priced signed deviations, with nominations due
15 days ahead. The model covers only a hypothetical 2033-2037 window. It excludes
post-2037 network adjustments, extensions and clause 6.4 nomination reductions.
The model is an analytical interpretation requiring independent legal review,
not a complete contractual billing engine.

Runnable example and results
----------------------------

.. code-block:: bash

   python -m pip install -e ".[dev,docs]"
   energy-agents-nomination --output outputs/nomination
   python -m pytest tests/test_nomination.py
   sphinx-build -E -a -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html

No key, network, LLM or EDI installation is needed for the example. ``inputs.json``
contains every generated hourly row; pass a modified synthetic file with
``--case``. Outputs include the input digest, hourly report, workflow trace and
bounded EDI capability metadata. The CLI writes nothing to an external system.

The synthetic fixture repeats four six-hour blocks for 31 days in January 2033.
It is one 100 MW phase, not a reconstruction of actual plant operations. Invented
market prices are 50, 140, 110 and 60 EUR/MWh; forecasts are 55, 130, 100 and 100;
load is 80, 100, 60 and 80 MWh per hour; nominations are 0, 90, 90 and 90 MWh.
This deliberately imperfect forecast illustration is not a forecast backtest.
All forecast and nomination timestamps precede the conservative cutoff. Timing
metadata are asserted inputs, not verified historical submissions.

Procurement is the synthetic market price minus 5 EUR/MWh, plus 5 EUR/MWh of
other supply cost. This makes the all-market comparison's contribution zero by
construction. The assumed review cost is EUR 5,000 for this window. No annual
extrapolation, probability distribution or discounted investment value is used.

.. list-table:: Synthetic January results
   :header-rows: 1

   * - Metric
     - Result
   * - Delivered load
     - 59,520 MWh
   * - Fixed-load baseline contribution
     - EUR -409,200
   * - Submitted-nomination contribution
     - EUR -920,700
   * - Baseline overstatement
     - EUR 511,500
   * - Error from clipping negative deviations
     - EUR 725,400
   * - Hindsight load-only comparator contribution
     - EUR -1,302,000
   * - Contribution after review cost
     - EUR -925,700
   * - Conditional premium for zero contribution after review cost
     - EUR 15.5527553763 per delivered MWh

The premium is arithmetic for an additional charge on every delivered MWh,
assuming nominations, demand and procurement do not change. It is not a
permitted contractual charge, tariff recommendation or sale. The commercial
intervention is to surface unpriced volume risk for review before approval;
there is no demonstrated financial benefit from the review itself.

A parallel realised-price/procurement shift of -20 or +20 EUR/MWh, with original
nominations fixed, changes contribution to EUR 83,700 or EUR -1,925,100.
This is sensitivity, not a confidence interval. There is no agent-benefit claim:
direct and scripted three-stage workflows produce the same deterministic report.
LLM cost, latency and tokens are unknown because no LLM ran.

Method and boundaries
---------------------

For hourly nominated volume N, delivered load L, all-in fixed K and all-in market M:

.. math::

   R = NK + (L-N)M, \qquad C = L(W+A), \qquad \Pi = R-C.

W is procurement price and A is other explicit supply cost. Negative deviations
must keep their sign; negative prices are supported. Invoice rounding, taxes,
capacity-based network fees, guarantees, outages, collateral, damages, hedges,
financing and credit risk are excluded. Results are contribution before these
omitted costs, not profit. Market reference fallback selection is not automated.

The naive underwriting baseline substitutes LK for R. The clipping comparator
incorrectly substitutes max(0,L-N) for the signed deviation. Its error can be
negative when M is negative. The hindsight comparator uses L*min(K,M), implying
nomination equal to realised load when market exceeds K and zero otherwise. It
violates information timing and is neither a feasible strategy nor a global
option-value bound when over-nomination is possible. No hindsight nominations
are used in the submitted-nomination calculation.

The timestamp gate uses Europe/Podgorica delivery-day midnight minus 15 local
calendar days, then converts to UTC. This is a conservative screening convention,
not an assertion about a legally binding cutoff time. Only complete consecutive
one-hour UTC rows, with energy no greater than capacity times one hour, are
accepted. Missing data, extra fields, stale evidence and action permissions fail
closed. Independent source verification and legal approval remain human tasks.

Reusable capability and dependencies
------------------------------------

``data/nomination/skill.json`` contains the actual user request, role mandates,
input contract, allowed tools, handoffs and acceptance criteria. The existing
``project_finance_analyst`` and orchestrator execute evidence -> finance -> check;
no new professional role or agent is introduced. Every full report is bound to
original inputs and recomputed at handoff. This is not independent review.

``vppa_crosscheck`` reuses the repository's existing ``reconcile_vppa`` algebra:
LM - N(M-K), with zero fees and identical nominated profiles. It is a synthetic
algebra adapter only; it makes no physical renewable-supply or VPPA claim.
Zero nominated energy explicitly skips this adapter's positive-volume API
precondition, while the core audit still runs. Hand-calculation tests cover that
case. Float adapter results must agree with decimal arithmetic within one cent.

The refreshed focused EDI catalogue records commit
``f4751cccf55ce444e965657841b8e10d517d6436`` and inspected finance-module blob IDs.
The annual USD wind debt and nonnegative EUR BESS margin methods do not model
signed hourly nominations. They are exposed through bounded metadata only and
were not executed by this case. Discovery is not execution. Upstream
``energy-methods==0.1.1`` requires Python 3.12+ and carries the ASVA Noncommercial
license; commercial use needs separate written rights. This example instead
uses Python 3.11+ standard library core calculations and the existing local
VPPA function. Plotting/docs and tests use the repository's declared extras.

.. seealso::

   :doc:`gallery/business/plot_nomination_exposure`
