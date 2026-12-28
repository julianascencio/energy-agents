Forced-outage allowance screen
====================================================================================================

A finance-role workflow translates historical CCGT forced-outage factors into
an explicitly modelled budget allowance. It compares a full-outage-only baseline
with equivalent outages including partial derating. It is not a plant forecast.

Run offline::

   energy-agents-availability --output outputs/availability

The Spain scenario assumes 400 MW, 8,760 hours, 50% independent dispatch exposure
and EUR30/MWh margin: EUR3,931,488 full-only versus EUR4,241,592 equivalent
allowance. The EUR310,104 difference is budget exposure, not savings. The assumed
EUR5,000 review cost is separate. Factor and margin sensitivities are scenarios,
not confidence intervals. Forced categories exclude maintenance.

The news trigger is the `13 December 2026 data paper
<https://www.nature.com/articles/s41597-026-08727-6>`_. The attributed benchmark
subset comes from `Zenodo record 22077639
<https://doi.org/10.5281/zenodo.22077639>`_ under CC BY-SA 4.0; it is not MIT data.
Only three historical large-CCGT country aggregates are supported. No small
backup-generator, solar, wind or BESS extrapolation is permitted.

``data/availability/skill.json`` packages reusable prompts and handoff contracts.
The workflow checks evidence, calculates finance output and recomputes the whole
report. This is a scripted workflow, not an LLM run or independent review.
``edi_compatibility()`` rejects use of service-hour rates in EDI's calendar-hour,
binary-outage Markov model. Discovery is not upstream execution.

See the :ref:`sphx_glr_gallery_business_plot_availability.py` gallery for the
country table and plots. Full provenance, units, limitations, commands and
commercial assumptions are in the `case history
<https://github.com/julianascencio/energy-agents/blob/scheduled/availability-exposure-20261214/docs/cases/2026-12-14-availability.md>`_.
