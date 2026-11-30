"""The host owns persona routing, metering, review gates and downstream cases."""

import json
from copy import deepcopy
from io import BytesIO

import pytest

from energy_agents.career_roles import run_career_agent
from energy_agents.development_platform import REVIEWER_ID, PlatformCodeReviewPlanner
from energy_agents.forward_deployed import (
    PLATFORM_STAGES,
    ForwardDeployedPlanner,
    run_platform_pilot,
)

BRIEF = dict(problem="Review PV accounting", users="PV team", evidence="Fixture", constraints="PR")
PATH = "src/LossLedger.ts"
SOURCE = {PATH: "export const deficit = (d: number) => Math.max(0, d);"}
DIFF = {PATH: "- Math.max(0, d)\n+ Math.abs(d)"}
FINDING = dict(path=PATH, issue="Surplus becomes loss", requested_change="Clamp to positive")
REVIEW = dict(verdict="changes_requested", findings=[FINDING], checks_to_run=["Test a surplus"])


def action(context, review):
    tool = context["allowed_tools"][0]
    args = (
        review
        if tool == "submit_code_review"
        else {field: "Proposed " + field for field in context["required_fields"]}
    )
    return {"tool": tool, "arguments": deepcopy(args)}


class Planner:
    def __init__(self, *, reviews=None, usage=None):
        self.reviews = list(reviews or [REVIEW])
        self.usage = iter(usage if usage is not None else [{"total_tokens": 10}] * 20)
        self.contexts = []

    def next_action_with_usage(self, context, record_usage):
        self.contexts.append(deepcopy(context))
        record_usage(next(self.usage))
        result = action(context, self.reviews[0])
        if len(self.reviews) > 1:
            self.reviews.pop(0)
        context["repository_context"].clear()
        context["platform_manifest"]["personas"].clear()
        if "proposed_changes" in context:
            context["proposed_changes"].clear()
        return result


def run(lead=None, reviewer=None, budget=100, **kwargs):
    return run_platform_pilot(
        BRIEF,
        SOURCE,
        DIFF,
        lead or Planner(),
        reviewer or Planner(),
        engagement_id="pv-case",
        token_budget=budget,
        **kwargs,
    )


def test_platform_routing_metering_and_consumable_handoffs():
    lead, reviewer = Planner(), Planner()
    result = run(lead, reviewer)
    assert result["success"] and result["review_decision"] == "changes_requested"
    assert list(result["reports"]) == list(PLATFORM_STAGES)
    assert result["reports"]["code_review"]["findings"] == [FINDING]
    assert not result["deployment_authorized"]
    assert len(lead.contexts) == 5 and len(reviewer.contexts) == 1
    assert all("proposed_changes" not in c for c in lead.contexts)
    assert reviewer.contexts[0]["role"]["id"] == REVIEWER_ID
    assert reviewer.contexts[0]["proposed_changes"] == DIFF
    assert lead.contexts[2]["reports"]["code_review"] == REVIEW
    assert lead.contexts[2]["token_allowance_remaining"] == 70
    manifest = result["onboarding"]
    assert manifest["change_files"] == manifest["context_files"] == [PATH]
    assert manifest["personas"][REVIEWER_ID]["skills"] == {"code_review": "submit_code_review"}
    assert result["token_usage"]["by_role"] == {"ai_forward_deployed_engineer": 50, REVIEWER_ID: 10}
    assert [r["stage"] for r in result["token_usage"]["calls"]] == [*PLATFORM_STAGES, "finish"]
    for key in ("implementation_handoff", "platform_handoff"):
        handoff = result[key]
        downstream = run_career_agent(handoff["target_role"], handoff["case"])
        assert downstream["success"] and not downstream["inspection"]["missing_inputs"]
        assert downstream["inspection"]["evidence_kinds"]["pilot_proposal"] == "reference_only"
    handoff = result["platform_handoff"]
    assert handoff["case"]["evidence"]["team_coaching"]["summary"] == "Proposed team_coaching"
    assert (
        json.loads(
            result["implementation_handoff"]["case"]["inputs"]["evaluation_criteria"]["text"]
        )
        == REVIEW
    )


@pytest.mark.parametrize(
    "bad",
    [
        {**REVIEW, "verdict": "ready_for_human_review"},
        {**REVIEW, "findings": []},
        {**REVIEW, "findings": [{**FINDING, "path": "unseen.java"}]},
        {**REVIEW, "findings": [{**FINDING, "issue": " "}]},
        {**REVIEW, "checks_to_run": []},
        {**REVIEW, "deploy": True},
    ],
)
def test_review_repair_charges_both_attempts(bad):
    reviewer = Planner(reviews=[bad, REVIEW])
    result = run(reviewer=reviewer)
    assert result["success"]
    assert [s["status"] for s in result["trace"]][2:4] == ["rejected", "accepted"]
    assert result["token_usage"]["by_role"][REVIEWER_ID] == 20
    assert reviewer.contexts[1]["history"][-1]["status"] == "rejected"


@pytest.mark.parametrize(
    ("budget", "calls", "status", "complete", "decision"),
    [
        (19, 2, "over_budget", False, "hold"),
        (20, 2, "at_limit", False, "hold"),
        (59, 6, "over_budget", True, "hold"),
        (60, 6, "at_limit", True, "ready_for_human_review"),
    ],
)
def test_budget_boundaries_and_last_call_overshoot(budget, calls, status, complete, decision):
    reviewer = Planner(reviews=[{**REVIEW, "verdict": "ready_for_human_review", "findings": []}])
    result = run(reviewer=reviewer, budget=budget)
    assert result["success"] is complete and result["review_decision"] == decision
    assert (
        result["token_usage"]["status"] == status and len(result["token_usage"]["calls"]) == calls
    )
    assert not result["deployment_authorized"]
    if decision == "hold":
        assert result["platform_handoff"] is result["implementation_handoff"] is None
        assert result["hold_reason"] == status
    if not complete:
        assert not reviewer.contexts


@pytest.mark.parametrize(
    "usage",
    [
        None,
        {},
        {"total_tokens": False},
        {"total_tokens": -1},
        {"completion_tokens": 3},
        {"prompt_tokens": 5, "completion_tokens": 2, "total_tokens": 3},
    ],
)
def test_unverifiable_consumption_stops_the_next_call(usage):
    lead, reviewer = Planner(usage=[usage]), Planner()
    result = run(lead, reviewer)
    assert not result["success"] and result["review_decision"] == "hold"
    assert len(lead.contexts) == 1 and not reviewer.contexts
    assert result["token_usage"]["unknown_calls"] == 1
    assert result["trace"][-1]["reason"] == "usage_unknown"


def test_final_unknown_usage_holds_completed_review_and_call_limit_preserves_partial_plan():
    lead = Planner(usage=[{"prompt_tokens": 3, "completion_tokens": 4}] * 4 + [None])
    result = run(lead)
    assert result["success"] and result["review_decision"] == "hold"
    assert result["hold_reason"] == "usage_unknown" and result["platform_handoff"] is None
    assert result["token_usage"]["known_tokens"] == 38
    partial = run(max_calls=5)
    assert partial["hold_reason"] == "call_limit"
    assert not partial["success"] and partial["platform_handoff"] is None
    assert list(partial["reports"]) == list(PLATFORM_STAGES)


@pytest.mark.parametrize(
    ("changes", "budget", "engagement"),
    [
        ({}, 100, "pilot"),
        ({"/absolute": "diff"}, 100, "pilot"),
        ({"../outside": "diff"}, 100, "pilot"),
        ({PATH: " "}, 100, "pilot"),
        (DIFF, True, "pilot"),
        (DIFF, 0, "pilot"),
        (DIFF, 100, " "),
        (DIFF, 100, "x" * 201),
    ],
)
def test_bad_onboarding_rejected_before_provider_calls(changes, budget, engagement):
    planner = Planner()
    with pytest.raises(ValueError):
        run_platform_pilot(
            BRIEF, SOURCE, changes, planner, planner, engagement_id=engagement, token_budget=budget
        )
    assert not planner.contexts


def test_live_adapters_meter_malformed_responses_and_ignore_prior_calls(monkeypatch):
    requests = []

    def transport(request, timeout):
        messages = json.loads(request.data)["messages"]
        ctx = json.loads(messages[1]["content"])
        requests.append((messages[0]["content"], ctx["allowed_tools"][0]))
        content = "invalid json" if len(requests) == 1 else json.dumps(action(ctx, REVIEW))
        body = {
            "choices": [{"message": {"content": content}}],
            "usage": {"prompt_tokens": 2, "completion_tokens": 3},
        }
        return BytesIO(json.dumps(body).encode())

    monkeypatch.setattr("energy_agents.connectors.urlopen", transport)
    monkeypatch.setenv("PILOT_TEST_KEY", "fixture")
    settings = dict(
        endpoint="https://example.test/chat/completions",
        model="fixture",
        api_key_env="PILOT_TEST_KEY",
    )
    lead, reviewer = ForwardDeployedPlanner(**settings), PlatformCodeReviewPlanner(**settings)
    lead.usage.append({"total_tokens": 999})
    result = run(lead, reviewer)
    assert result["success"] and result["trace"][0]["status"] == "rejected"
    assert result["token_usage"]["known_tokens"] == 35
    assert requests[3] == (reviewer.instruction_override, "submit_code_review")
    assert len(lead.usage) == 7 and len(reviewer.usage) == 1
