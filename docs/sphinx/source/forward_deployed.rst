AI Forward-Deployed Engineer
========================================

``ai_forward_deployed_engineer`` owns the path from a customer problem to an
inspectable AI pilot proposal. It identifies the workflow, decision owner,
business KPI and baseline; designs integrations; specifies evaluation gates;
and prepares monitoring, adoption and rollback. It works across solar, wind,
BESS, hydro and energy markets.

The role complements the Python/data-science/ML engineer: the forward-deployed
engineer defines what to build, how it fits the customer's workflow and how to
accept it. The Python engineer proposes implementation, tests and examples.
Neither this workflow nor its accepted proposal deploys anything automatically.

Executable workflow
-------------------

The runner enforces discovery → solution → evaluation → rollout → finish.
Each stage requires its documented fields; missing/empty fields, repeated or
out-of-order actions are rejected and consume the bounded call budget. Accepted
reports and rejected-action errors remain available for subsequent decisions.
A valid complete plan returns a Python handoff; an incomplete run returns none.

**Validation checks structure and order only.** Plausible text can still be
incorrect, impractical or unsupported. Success means a complete proposal, not
customer acceptance, tested integration, achieved savings or production readiness.
The final report always marks deployment as unauthorized by this workflow.

Offline example
---------------

.. code-block:: bash

   python examples/delivery/plot_forward_deployed_engineer.py

The deterministic example proposes a read-only solar alarm-triage copilot. It
includes manual and rules-only baselines, a proposed held-out evaluation, citation
checks, tenant isolation tests, cost/latency budgets, analyst review and a manual
fallback. All customer inputs and thresholds are synthetic assumptions. The pilot
remains NO-GO until evidence and owner approval exist. No LLM or customer API runs.

Live planner
------------

.. code-block:: python

   from energy_agents.forward_deployed import (
       ForwardDeployedPlanner, run_forward_deployed_engineer,
   )

   planner = ForwardDeployedPlanner(
       endpoint="https://YOUR_PROVIDER/chat/completions", model="YOUR_MODEL",
   )
   result = run_forward_deployed_engineer(
       customer_brief={
           "problem": "Reduce evidence-gathering time for PV alarm triage",
           "users": "O&M analysts",
           "evidence": "Baseline not measured; acquisition is a pilot prerequisite",
           "constraints": "Read-only access and analyst approval",
       },
       repository_context={"approved_api_contract": reviewed_api_text},
       planner=planner,
       max_calls=8,
   )

Set ``ENERGY_AGENTS_API_KEY`` in the environment. The supplied customer and
repository context is sent to the explicitly configured endpoint; use only
material approved for that provider. No repository discovery, credential loading
beyond that API key, shell execution or customer-system access occurs. Provider
errors propagate; malformed actions can be repaired within the call budget.
Live model competence and pilot performance have not been benchmarked here.

Python engineering handoff
----------------------------------------

The returned ``python_handoff`` contains ``target_role``, ``task`` and
``repository_context`` (including the complete proposed delivery plan). When the
Python engineer from PR #7 is available, pass it directly to that workflow:

.. code-block:: python

   from energy_agents.python_engineer import run_python_engineer

   handoff = result["python_handoff"]
   if handoff is not None:
       coding_result = run_python_engineer(
           handoff["task"], handoff["repository_context"], coding_planner,
       )

This PR remains runnable without PR #7; the handoff is a serializable contract,
not an automatic invocation or a dependency on an unmerged module. Supply current
Energy Data Insights instructions and relevant APIs to support concrete reuse.
No complete or automatically refreshed upstream catalogue is implied.

Agentic development platform pilot
----------------------------------

Use this workflow when a delivery team wants to adopt coding agents on an energy
software project. Supply a customer brief, selected repository text and a mapping
of relative file paths to proposed changes. For example, submit the diff from
a coding session in Cursor, Claude Code or GitHub Copilot. An engagement ID identifies the
team's pilot. Onboarding builds a versioned manifest of context files, changed
paths, personas, skills, allowed tools and a shared token budget.

The delivery lead scopes the outcome and designs the toolchain. The full-stack
engineer reviews the supplied change against that plan. The lead then uses the
findings to propose evaluation, rollback, team coaching and reusable platform
improvements. API contracts, SSO or OAuth scopes, CI checks and deployment
environments belong in the plan. The runtime can review text from Python,
TypeScript, C# or Java without compiling it.

.. code-block:: bash

   python examples/delivery/plot_development_platform_pilot.py

The offline example compares a proposed change with the repository's PV
performance method. A day with 100 MWh expected and 110 MWh produced has zero
deficit. The patch would also record 10 MWh of loss. The scripted reviewer
requests a correction and a regression test. The six scripted calls report
3,900 illustrative tokens against a 5,000-token allowance.

To run your own pilot, prepare the same four brief fields shown above and use
approved source text and diffs. The following variables represent caller inputs.
Each configured endpoint receives the brief and repository context. Only the
reviewer receives the supplied patch text directly.

.. code-block:: python

   from energy_agents.development_platform import PlatformCodeReviewPlanner
   from energy_agents.forward_deployed import ForwardDeployedPlanner, run_platform_pilot

   pilot = run_platform_pilot(
       customer_brief, approved_source_by_name, diff_text_by_path,
       ForwardDeployedPlanner(endpoint=lead_endpoint, model=lead_model),
       PlatformCodeReviewPlanner(endpoint=review_endpoint, model=review_model),
       engagement_id="pv-ledger-review", token_budget=30_000,
   )
   print(pilot["review_decision"], pilot["token_usage"]["by_role"])

Each response contributes its provider-reported token total, including rejected
actions. An adapter may alternatively report prompt and completion counts. A
custom planner implements ``next_action_with_usage(context, record_usage)`` and
calls ``record_usage`` once with that request's usage. Missing or contradictory
usage holds the pilot. The host checks the allowance between requests, so one
in-flight request can exceed it. The budget covers lead and review calls in this invocation. Any prior code
generation has its own cost. Configure
provider-side limits separately when a hard spending ceiling is required.

``success`` records completion of the proposal stages. ``review_decision`` is
``changes_requested``, ``ready_for_human_review`` or ``hold``. Findings must identify
a changed path. The validator checks the verdict against the blocking findings.
A maintainer verifies the review and runs the proposed CI checks before a release.

A hold includes its reason and withholds both handoffs. A completed, metered
proposal provides a full-stack engineering case for the change and a
workbench product case for the backlog, coaching and ownership. Both can run
through the existing career-role interface.

.. code-block:: python

   from energy_agents.career_roles import run_career_agent

   handoff = pilot["platform_handoff"]
   if handoff:
       work_plan = run_career_agent(handoff["target_role"], handoff["case"])

Role and API
------------

The independent role contract is available as
``FORWARD_DEPLOYED_ENGINEER.as_dict()``. The existing PV role catalogue is unchanged.

.. automodule:: energy_agents.forward_deployed
   :members: ForwardDeployedPlanner, run_forward_deployed_engineer, run_platform_pilot
