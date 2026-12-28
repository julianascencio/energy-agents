Monthly peak-supply penalty audit
=================================

SECI published its 24,000 MWh peak-supply RfS on 7 December 2026.
This offline audit helps a developer's project-finance analyst avoid understating
contractual exposure by netting monthly delivery surpluses against other months.
It reuses the finance role and dependency-aware orchestrator; no new agent.

For each buyer and billing month, the scoped calculation is
``max(0, 0.9 * required_MWh - supplied_MWh) * 1000 * tariff_INR_kWh * 1.5``.
Requirements must already reflect the notified peak hours; gross PV production is
not delivery. Buyers and months are not netted. This is not a complete settlement
engine: metering, REA, exclusions, signed terms, other penalties and tax need review.

The `RfS <https://www.seci.co.in/uploads/tenders/RfS_for_24000_MWh_Peak_Supply.pdf>`_
section 8.2 and Annexure G and the
`standard PPA <https://www.seci.co.in/uploads/tenders/Standard_SECI_PPA_24000_MWh_Peak_Supply.pdf>`_
article 4.4.1(b) are pinned by SHA-256 in ``data/peak_shortfall/evidence.json``.
The sample tariff of INR2.75/kWh and deliveries are **published hypothetical
illustration inputs**, not awarded prices or operating data. The example returns
INR4,207,500 (42.075 lakh) annual penalties, while incorrect annual pooling returns
zero. This is an accounting-exposure difference, not realised savings. There is
no modelled intervention to alter physical delivery and no guaranteed income.
The gallery varies an assumed tariff with deliveries fixed; uncertainty in actual
obligations and deliveries is not quantified by that sensitivity.

A plausible buyer is a solar/BESS developer or lender paying for a contract
exposure audit. Commercial fees and delivery costs are unknown; no net commercial
ROI is claimed. Output includes monthly rows, input hash, baseline comparison,
evidence classification, limitations and false settlement/dispatch authority.

The saved user request, role mandates, schema, allowed tools, evidence handoffs
and acceptance criteria are in ``data/peak_shortfall/skill.json``. Invalid evidence
blocks finance; full-report recomputation rejects altered handoffs. This is not
independent review. Deterministic direct/workflow parity is tested; no LLM ran,
and token usage, model cost and latency are unknown. No agent superiority claimed.

The bounded EDI adapter returns capability metadata pinned at
``f4751cccf55ce444e965657841b8e10d517d6436``. Its hybrid balance method cannot certify
buyer-specific peak deliveries; it is not executed. No EDI code is copied.

Reproduce (offline, no keys)
----------------------------

.. code-block:: bash

   python -m pip install -e '.[dev,docs,quantum,mcp]' pandas
   python -m pip install --no-deps --require-hashes -r requirements/operations.txt
   energy-agents-peak-shortfall --output outputs/peak_shortfall
   python -m pytest tests/test_peak_shortfall.py
   MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html

Modified scenarios must be labelled synthetic. Live account or dispatch actions
are unsupported. Source retrieval is manual; changes require a new evidence review.

Contractual applicability gate (version 1.1)
--------------------------------------------

PPA article 4.4.4 provides a force-majeure exception; articles 11.3--11.5
address qualification, exclusions and notice. This audit does not decide those
questions. Every input must explicitly set ``relief_basis`` to
``assume_no_relief_for_illustration``. Missing, pending or claimed relief is rejected
before finance runs. Existing version 1.0 custom inputs must be reviewed and
migrated; no silent default is supplied. The reference illustration retains its
published numerical inputs, with an explicit modelling assumption of no relief.
Outputs mark ``liability_determined`` false. The INR4,207,500 result is conditional
arithmetic before relief, not a payable invoice. No exemption or zero-penalty
conclusion is inferred when a case is blocked.
