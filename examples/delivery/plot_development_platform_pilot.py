"""
Reviewing a PV analytics change with a shared token budget
==========================================================

A delivery lead onboards a solar analytics team to a code-review pilot. A
full-stack reviewer inspects an illustrative diff against the real PV performance
method. The team, model responses and token counts are synthetic. The original
method runs locally on a fixture. The proposed change stays in memory.
"""

from difflib import unified_diff
from inspect import getsource

from energy_agents.career_roles import inspect_role_inputs
from energy_agents.forward_deployed import run_platform_pilot
from energy_agents.pv import synthetic_pv_case
from energy_agents.pv.methods import assess_performance

# %%
# Establish the reference behavior
# --------------------------------
# At 110 MWh actual against 100 MWh expected, the site has a 10 MWh surplus.
# Counting the same 10 MWh as a deficit would overstate the loss report.
path = "src/energy_agents/pv/methods.py"
case = synthetic_pv_case()
case["days"] = [dict(case["days"][0], expected_mwh=100.0, actual_mwh=110.0)]
baseline = assess_performance(case, {})["data"]
assert (baseline["deficit_mwh"], baseline["surplus_mwh"]) == (0, 10)

source = getsource(assess_performance)
proposal = source.replace("max(0.0, delta)", "abs(delta)", 1)
patch = "".join(
    unified_diff(
        source.splitlines(True), proposal.splitlines(True), fromfile=f"a/{path}", tofile=f"b/{path}"
    )
)
assert patch

brief = {
    "problem": "Reduce review turnaround without introducing incorrect PV loss reports.",
    "users": "PV analytics maintainers and the developer-platform team.",
    "evidence": "The original method returns 0 MWh deficit on the 10 MWh surplus fixture.",
    "constraints": "Read-only pilot on supplied code. A maintainer owns release decisions.",
}
reports = {
    "discovery": {
        "user_workflow": "A maintainer brings a proposed PV analytics change for peer review.",
        "business_kpi": "Time per reviewed change with correct energy accounting.",
        "baseline": "Measure current review turnaround before estimating savings.",
        "constraints": brief["constraints"],
        "unknowns": "Identity policy and CI access.",
    },
    "solution": {
        "architecture": "A typed review API accepts a change and emits file-level findings.",
        "integrations": "Propose SSO for team onboarding and repository-scoped OAuth read access.",
        "data_contract": "Expected and actual energy in MWh; missing actuals stay excluded.",
        "build_vs_buy": "Compare the existing CI suite and a manual reviewer to assisted review.",
        "implementation_task": "Preserve signed deviation in the PV ledger and add a surplus case.",
        "acceptance_criteria": "At 100 MWh expected and 110 MWh actual, deficit is zero.",
        "self_service_onboarding": "Select source files, name the pilot, set a quota and replay.",
        "persona_skill_configuration": "Use manifest v1 for delivery and file-scoped peer review.",
    },
    "evaluation": {
        "dataset_and_provenance": "Local PV method and synthetic one-day surplus fixture.",
        "baseline_comparison": "Compare reviews on the same diffs with the signs hidden.",
        "quality_gates": "Review all changes to energy units and missing-value handling.",
        "latency_and_cost_budget": "Record wall time and provider usage per reviewed change.",
        "failure_cases": "Test deficit, surplus, exact match and missing actual energy.",
        "human_review": "A PV engineer checks findings and reruns the regression suite.",
        "harness_feedback": "Add the surplus fixture to the default review context.",
    },
    "rollout": {
        "pilot_scope": "One PV analytics team and its energy ledger.",
        "monitoring": "Track reviewer disposition and token use by persona.",
        "rollback": "Return to manual review if the review pipeline misclassifies energy.",
        "ownership": "PV maintainer owns acceptance. Platform lead owns the review template.",
        "adoption": "Measure time to the first correctly reviewed change for the next team.",
        "go_no_go": "Hold until the blocking finding is resolved and CI evidence is available.",
        "platform_backlog": "Publish a starter project whose review catches surplus as false loss.",
        "team_coaching": "Pair a new maintainer with the lead to replay and explain the case.",
    },
}
review = {
    "verdict": "changes_requested",
    "findings": [
        {
            "path": path,
            "issue": "abs(delta) counts a 10 MWh surplus as a deficit.",
            "requested_change": "Keep positive and negative deviations separate.",
        }
    ],
    "checks_to_run": ["Run a regression for surplus, deficit, exact match and missing actuals."],
}


class Replay:
    """Supply scripted actions and fixture usage in the live adapter's format."""

    def __init__(self, responses, tokens_per_call):
        self.responses, self.tokens_per_call = responses, tokens_per_call

    def next_action_with_usage(self, context, record_usage):
        tool = context["allowed_tools"][0]
        record_usage({"total_tokens": self.tokens_per_call})
        return {"tool": tool, "arguments": self.responses[tool.removeprefix("submit_")]}


result = run_platform_pilot(
    brief,
    {path: source},
    {path: patch},
    Replay({**reports, "finish": {}}, 600),
    Replay({"code_review": review}, 900),
    engagement_id="pv-ledger-review",
    token_budget=5_000,
)
assert result["success"] and result["review_decision"] == "changes_requested"
assert result["token_usage"]["known_tokens"] == 3_900
print("Reference deficit / surplus (MWh):", baseline["deficit_mwh"], "/", baseline["surplus_mwh"])
print(
    "Review:",
    result["review_decision"],
    "—",
    result["reports"]["code_review"]["findings"][0]["issue"],
)
print(
    "Synthetic tokens:",
    result["token_usage"]["known_tokens"],
    "of",
    result["token_usage"]["budget"],
)
print("Tokens by role:", result["token_usage"]["by_role"])
for key in ("implementation_handoff", "platform_handoff"):
    handoff = result[key]
    inspected = inspect_role_inputs(handoff["target_role"], handoff["case"])
    assert not inspected["missing_inputs"]
    print(handoff["target_role"], "→", handoff["case"]["objective"])
