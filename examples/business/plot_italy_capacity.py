"""
Italian battery capacity premium audit
======================================

Terna's December 2026 auction quotes EUR per MW of CDP per year.
All project quantities and variable charges below are **synthetic**.
Screening CDP is not an award. Fixed minus variable is not profit or receipts.
The workflow uses the existing finance role and deterministic evidence/check tools.
No LLM was executed; its token, cost and latency measurements are unknown.
"""

import matplotlib.pyplot as plt

from energy_agents.business.italy_capacity import audit, reference_case, run_workflow

case = reference_case()
report = audit(case)
workflow = run_workflow(case)
assert workflow["success"]
assert workflow["results"]["check"]["report"] == report

# %%
# A synthetic partial award distinguishes both common mistaken baselines.
labels = ["Nameplate baseline", "All screening CDP", "Assumed accepted CDP"]
values = [
    float(report[k]) / 1e6
    for k in (
        "nameplate_baseline_eur_year",
        "all_screened_baseline_eur_year",
        "annual_fixed_component_eur",
    )
]
fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.bar(labels, values, color=["#9c3434", "#d2a13c", "#247a73"])
ax.bar_label(bars, fmt="%.2f")
ax.set(
    ylabel="Fixed component (EUR million/year)",
    ylim=(0, 10),
    title="Synthetic 100 MW / 4-hour northern battery: 30 MW assumed award",
)
fig.tight_layout()

# %%
# Stress assumed constant monthly variable charges. Negative values remain visible.
# No hourly strike/payback calculation or operating-cost calculation is performed.
charges = [float(s["assumed_variable_eur_month"]) / 1000 for s in report["scenarios"]]
net = [float(s["fixed_minus_variable_eur_month"]) / 1000 for s in report["scenarios"]]
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(charges, net, marker="o", color="#247a73")
ax.axhline(0, color="black", linewidth=0.8)
ax.set(
    xlabel="Assumed variable charge (EUR thousand/month)",
    ylabel="Fixed minus variable (EUR thousand/month)",
    title="Synthetic component sensitivity — not profit",
)
fig.tight_layout()

# %%
# Exact economics remain available in the CLI JSON receipts.
print("Quantity basis | MW | annual fixed EUR")
for label, mw, value in zip(labels, [100, 40, 30], values, strict=True):
    print(f"{label} | {mw} | {value * 1e6:,.0f}")
print("Nameplate overstatement EUR/year:", report["nameplate_overstatement_eur_year"])
print("Assumed variable EUR/month | fixed minus variable EUR/month")
for scenario in report["scenarios"]:
    print(scenario["assumed_variable_eur_month"], "|", scenario["fixed_minus_variable_eur_month"])
plt.show()
