Italian battery capacity premium audit
======================================

Terna held the 2028 capacity auction on 21–22 December 2026 and published
results on 22 December. This example helps a battery finance analyst avoid
confusing nameplate MW, screening CDP and accepted CDP. It reuses the project
finance role and orchestrator; the new capability is an input-bound regulatory
quantity and premium audit, with saved reusable prompts.

All project quantities and charge scenarios are **synthetic**. This is not an
award certificate, invoice, investment recommendation or realised revenue.

.. list-table:: Reference assumptions and results (EUR, delivery year 2028)
   :header-rows: 1

   * - Item
     - Value
   * - Maximum deliverable power / available energy
     - 100 MW / 400 MWh
   * - North, four-hour Table 11 retained CDP
     - 40%; screening CDP 40 MW
   * - Assumed accepted CDP
     - 30 MW (partial synthetic sell award, unchanged for 12 months)
   * - Observed annual premium
     - EUR 86,000 per MW-CDP/year
   * - Modelled fixed component
     - EUR 2,580,000/year; EUR 215,000/month
   * - Nameplate baseline overstatement
     - EUR 6,020,000/year
   * - All-screened-capacity baseline overstatement
     - EUR 860,000/year
   * - Assumed variable charge EUR 0 / 100,000 / 250,000 per month
     - Fixed minus variable EUR 215,000 / 115,000 / -35,000 per month

The fixed component follows Article 50.1 for one unchanged accepted sell
quantity. Article 5.1 of the standard contract subtracts hourly variable charges.
Here those charges are supplied scenario totals, not calculated strike-price
liabilities. Other adjustments, penalties, operating costs, taxes, financing,
merchant revenues and contractual changes are excluded. Results are not profit,
net receipts or avoided losses. No multi-year award duration is assumed.

Only standalone electrochemical storage, the supported Table 11 cohorts,
reported integer E/P from one to eight hours, and 2028 are accepted. Previously
committed, legacy and MACSE cohorts require separate rules. Table 11 gives
retained CDP percentages, not percentage losses. E/P uses maximum available
energy divided by maximum deliverable power, not gross DC nameplate MWh.
The program validates declarations; it cannot establish that the real unit
qualifies or was awarded capacity. No fractional interpolation is invented.

Run and inspect
---------------

.. code-block:: bash

   python -m pip install -e '.[dev,docs,quantum]'
   energy-agents-italy-capacity --output outputs/italy_capacity
   python -m pytest tests/test_italy_capacity.py
   ruff check .
   python -m build
   MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html

The default path requires no key, network, EDI or model call. ``--case`` accepts
an explicitly synthetic JSON case with the schema in the fixture and validator.
The CLI saves inputs, report, workflow and capability metadata. Evidence failure
blocks finance; full-report recomputation binds the finance handoff to original
inputs. This is not independent review. Unsupported tools and premature calls
are rejected by the existing orchestrator. Actual user request, mandates,
schemas, allowed tools, handoffs and acceptance criteria are versioned in
``src/energy_agents/data/italy_capacity/skill.json``.

Optional Energy Data Insights execution
---------------------------------------

.. code-block:: bash

   python -m pip install --no-deps --require-hashes -r requirements/operations.txt
   energy-agents-italy-capacity --edi --output outputs/italy_capacity_edi
   python -m pytest tests/test_italy_capacity_edi.py

This opt-in path uses Python 3.12+ and the pinned energy-methods 0.1.1 wheel.
The adapter verifies the inspected ``bess_service_envelope.py`` bytes from EDI
commit ``f4751cccf55ce444e965657841b8e10d517d6436`` before calling
``screen_bess_service``. No upstream method is copied. The synthetic 480 DC MWh,
90% SOC window and 95% discharge efficiency provide a 410.4 AC MWh upper bound:
100 MW for four hours passes this simple screen. At 80% usable capacity it falls
to 82.08 MW and fails. Neither result changes or certifies regulatory CDP.
Auxiliary load, network constraints, recharge and service availability are absent.
Metadata alone records no execution; a separate receipt records the optional run.
Upstream noncommercial licensing requires appropriate rights for commercial use.

Source and review boundaries
----------------------------

* `Auction results, 22 December 2026 <https://download.terna.it/terna/Terna_capacity_market_esiti_asta_2028_8df60565531cb86.pdf>`_: new authorised CDP and premiums by area.
* `Appendix 4, section 8.3 and Table 11 <https://download.terna.it/terna/CM_DTF2_allegato_4_2028_mod_derating_8df2b9cd7b1db16.pdf>`_: eligible cohorts and retained CDP.
* `DTF2 section 4.2 <https://download.terna.it/terna/CM_DTF2_8df2b9de39b1b98.pdf>`_: E/P and derating methodology.
* `Disciplina, Article 50.1 <https://download.terna.it/terna/DISCIPLINA_PrimaAttuazione_25_ultima_versione_8df2b9e06fa69ea.pdf>`_: accepted quantities and monthly fixed component.
* `Standard contract, Articles 4.2 and 5.1 <https://download.terna.it/terna/Allegato_2_Contratto_Capacity_Market_8df2b9dafef8afd.pdf>`_: portal quantities and fixed/variable separation.

Sources were reviewed on 24 December 2026. Hashes, bounded review scope and
capability provenance are saved with the input fixtures. Source changes require
review before changing those fixtures. Real project use needs award-portal
records, eligibility review, contract terms and settlement inputs; this release
does not ingest private records or perform live market actions. No LLM execution,
agent superiority, measured model cost, tokens or latency is claimed.

See :doc:`gallery/business/plot_italy_capacity` for the executed plots and table.
