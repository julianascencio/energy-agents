"""
Early completion is not necessarily early PPA revenue
=====================================================

Fervo's 28 December 2026 announcement distinguishes 23 December COD from
1 January 2027 PPA revenue. This **synthetic** 10 MW example is not Fervo data.
The existing Project Controls Engineer compares a conditional EUR 50,000 crew
option against no action. No LLM, plant controls or contract commitments occur.
"""

from copy import deepcopy

import matplotlib.pyplot as plt

from energy_agents.commissioning import (
    rank_acceleration,
    revenue_start_case,
    run_commissioning_agent,
)

case = revenue_start_case()
run = run_commissioning_agent(case)
assert run["success"]
screen = run["reports"]["screen"]
assert screen == rank_acceleration(case)
option = next(p for p in screen["packages"] if p["options"])
print("Synthetic scenario; EUR; elapsed days from a common arbitrary origin")
print("Metric                         No action       Crew option")
for label, field in [
    ("Physical days saved", "days_saved"),
    ("Revenue-eligible days saved", "revenue_eligible_days_saved"),
    ("Potential energy, MWh", "additional_energy_mwh"),
    ("Eligible energy, MWh", "revenue_eligible_energy_mwh"),
    ("Incremental contribution, EUR", "gross_contribution_eur"),
    ("Cost, EUR", "cost_eur"),
    ("Net benefit, EUR", "net_benefit_eur"),
]:
    print(f"{label:32} {screen['recommended_package'][field]:10,.0f} {option[field]:16,.0f}")

fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), layout="constrained")
axes[0].barh(["No action", "Crew option"], [30, 21], color=["#8197a5", "#247b91"])
axes[0].axvline(30, color="#bd4932", linestyle="--", label="Revenue gate: day 30")
axes[0].set(xlim=(0, 36), xlabel="Elapsed days", title="Synthetic completion vs revenue start")
axes[0].legend(loc="lower right")
rows = []
for day in range(36):
    changed = deepcopy(case)
    changed["revenue_gate"]["start_day"] = day
    result = rank_acceleration(changed)
    package = next(p for p in result["packages"] if p["options"])
    rows.append(package["net_benefit_eur"] / 1000)
axes[1].plot(range(36), rows, label="Crew option")
axes[1].axhline(0, color="black", linewidth=0.8, label="No action")
axes[1].axvline(30, color="#bd4932", linestyle="--")
axes[1].set(
    xlabel="Assumed revenue gate, elapsed day",
    ylabel="Net benefit, EUR thousand",
    title="Gate sensitivity, fixed EUR 50,000 cost",
)
axes[1].legend()
for ax in axes:
    ax.spines[["top", "right"]].set_visible(False)
plt.show()

# %%
# At gate day 30 both schedules first earn modelled revenue on the same day.
# Nine physical days and 1,944 MWh of potential early energy are not paid energy.
# Ignoring the gate gives a false EUR 66,640 net acceleration benefit. The gated
# option is EUR -50,000; no action is EUR 0. No realised saving is demonstrated.
# The exact-replay runner matches the deterministic baseline. LLM tokens, cost
# and latency are unknown; there is no measured agent-quality improvement.
print("Recommended options:", screen["recommended_package"]["options"])
print("Decision:", screen["decision"])
