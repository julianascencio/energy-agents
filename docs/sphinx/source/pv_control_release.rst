PV control-completion value
===========================

An installer can screen whether coordinating meter installation, control equipment
and the grid operator's successful test earlier could justify its incremental
cost. The example is a **conditional synthetic scenario**, not legal advice,
customer eligibility, a verified tariff or realised revenue.

The German government announced Bundesrat passage of the energy package on
18 December 2026. Its summary also retains stale procedural wording. The screen
therefore uses the parliamentary text in `Bundesrat document 735/26
<https://dserver.bundestag.de/brd/2026/0735-26.pdf>`_, not a claim that the final
law has been promulgated. Its technical prerequisites and permanent-cap distinction
are encoded as a scenario; final legal effect and EU payment approval remain
unverified. Review the `government announcement
<https://www.bundesregierung.de/breg-de/aktuelles/eeg-novelle-netzpaket-strom-2448636>`_
and current authoritative instruments before applying this to a customer.

Example and economics
---------------------

For one assumed 18 kW rooftop installation, the disclosed daily AC PV profile
and 2 kW coincident load repeat for 92 days. Baseline completion is September 1;
earlier completion is July 1. All three prerequisites determine completion.
The last one controls; a missing prerequisite keeps the temporary cap in place.

+----------------------------+----------------+------------------+
| Synthetic window result    | Baseline       | Earlier          |
+============================+================+==================+
| Available PV, kWh          | 11,592         | 11,592           |
+----------------------------+----------------+------------------+
| Self-consumed, kWh         | 2,024          | 2,024            |
+----------------------------+----------------+------------------+
| Exported, kWh              | 7,522          | 9,568            |
+----------------------------+----------------+------------------+
| Clipped, kWh               | 2,046          | 0                |
+----------------------------+----------------+------------------+

The conditional difference is 2,046 kWh × assumed EUR0.07/kWh = **EUR143.22**.
After assumed EUR100 incremental costs, **EUR43.22** remains. The fee/cost ceiling
is EUR143.22 for this window. At EUR0.035/kWh, the net becomes **−EUR28.39**;
at zero export value, **−EUR100**. A 20 kW scenario retains its permanent cap
and gains no exports from earlier completion, producing **−EUR100** after costs.
The rate is an assumption even where its numeric value resembles an announced tariff.

The customer is a rooftop owner; an installer or portfolio service provider could
sell a per-site completion audit and coordination estimate. Willingness to pay,
operator test availability and actual delivery cost have not been established.
A positive scenario is a candidate for human review, never a purchase or control
instruction. No battery, shifting load or changed import bill is modelled.

Reproduce offline
-----------------

.. code-block:: bash

   python -m pip install -e ".[dev,docs,quantum]"
   energy-agents-pv-release --output outputs/pv_release
   energy-agents-pv-release --case outputs/pv_release/inputs.json --output outputs/repeat
   python -m pytest tests/test_pv_release.py
   python -m build
   sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html

For the full existing gallery, install the pinned EDI operations backend as
specified in ``requirements/operations.txt`` (Python 3.12+). It is required by
other gallery examples; this new screen has no EDI execution dependency.

``inputs.json`` records every expanded UTC hour. ``physical.json`` preserves
hourly caps, exports and clipping. ``report.json``, ``workflow.json``,
``prompts.json`` and ``edi_capabilities.json`` retain the business result,
handoffs, reusable mandates and source-derived capability boundaries.
The packaged ``data/pv_release/case.json`` is the labelled recipe, not an
unexpanded input accepted by ``--case``. Outputs include the expanded input hash.

Workflow and boundaries
-----------------------

Existing evidence validation, project-finance role and orchestrator execute three
local stages: physical audit, finance calculation and complete-report recomputation.
This check is not independent review. The direct calculation is the deterministic
baseline and matches the workflow. No LLM was run; cost, tokens and latency are unknown.
An optional caller-supplied existing planner may choose ready task IDs only.
Source text is data, never a new tool mandate. No meter, operator-contact,
procurement, trading or dispatch runner is registered.

``edi_context()`` exposes a bounded, versioned metadata adapter for EDI commit
``f4751cccf55ce444e965657841b8e10d517d6436``. Inspected aggregate-curtailment and
prediction-metric methods do not fit hourly meter release without measured data;
neither is executed. No prediction score or scientific superiority is claimed.
The upstream package declares a noncommercial licence; no upstream code is vendored.

Hourly average power can miss subhourly peaks. Inputs are already AC; no inverter
loss is applied twice. Self-use is deducted before clipping and the connection
limit remains binding after temporary release. The scenario excludes exemptions,
aggregation disputes, other restrictions, tax, financing and seasonality. All costs
must include incremental equipment, installation, test coordination and recurring
charges within the stated window. No annualisation or approved-payment claim is made.

See :doc:`gallery/business/plot_pv_control_release` for the plot and rate sensitivity.
