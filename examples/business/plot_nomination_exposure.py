"""
Advance-nomination supplier exposure
====================================

Synthetic January 2033, 100 MW phase; EUR excludes VAT and financing.
Nominations and forecasts precede delivery by at least 15 calendar days.
No observed operations, actual losses, forecast skill or LLM benefit is claimed.
"""

from copy import deepcopy
from decimal import Decimal

import matplotlib.pyplot as plt

from energy_agents.business.nomination import audit, reference_case, run_workflow

c = reference_case()
r = audit(c)
assert run_workflow(c)["results"]["check"]["report"] == r
print("Synthetic 744-hour scenario, not an invoice or realised loss")
for key in [
    "load_mwh",
    "contribution_eur",
    "fixed_load_baseline_contribution_eur",
    "baseline_overstatement_eur",
    "clipped_deviation_error_eur",
    "hindsight_load_only_contribution_eur",
    "review_cost_eur",
    "conditional_zero_contribution_premium_eur_mwh",
]:
    print(key, r[key])

fig, axes = plt.subplots(1, 2, figsize=(12, 4))
labels = ["Fixed-load\nbaseline", "Submitted\nnominations", "Hindsight\nnot feasible"]
values = [
    r["fixed_load_baseline_contribution_eur"],
    r["contribution_eur"],
    r["hindsight_load_only_contribution_eur"],
]
axes[0].bar(labels, [float(v) / 1000 for v in values], color=["#7390ad", "#bd593a", "#aaa"])
axes[0].axhline(0, color="black", linewidth=0.8)
axes[0].set(ylabel="Supplier contribution, EUR thousands", title="Synthetic monthly exposure")
shifts = [-20, -10, 0, 10, 20]
contributions = []
for shift in shifts:
    scenario = deepcopy(c)
    for row in scenario["intervals"]:
        for field in ["market_all_in_eur_mwh", "wholesale_eur_mwh"]:
            row[field] = str(Decimal(row[field]) + shift)
    contributions.append(float(audit(scenario)["contribution_eur"]) / 1000)
axes[1].plot(shifts, contributions, marker="o", color="#366989")
axes[1].axhline(0, color="black", linewidth=0.8)
axes[1].set(
    xlabel="Realised price and procurement shift, EUR/MWh",
    ylabel="Supplier contribution, EUR thousands",
    title="Nominations held fixed; no probability model",
)
fig.tight_layout()
