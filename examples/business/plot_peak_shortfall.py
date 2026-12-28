"""
Monthly peak-supply penalty audit
=================================

SECI Annexure G is an official hypothetical illustration, not plant observations.
Annual pooling hides monthly exposure. INR values exclude other charges and tax.
"""

from copy import deepcopy

import matplotlib.pyplot as plt

from energy_agents.business.peak_shortfall import audit, reference_case, run_workflow

c = reference_case()
r = audit(c)
assert run_workflow(c)["results"]["check"]["report"] == r
print("Published illustration, no relief assumed; not determined liability")
print("Correct monthly penalty INR:", r["penalty_inr"])
print("Incorrect annual pooling INR:", r["incorrect_period_pooling_inr"])
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].bar([x["month"] for x in r["rows"]], [float(x["penalty_inr"]) / 1e5 for x in r["rows"]])
axes[0].set(ylabel="Penalty, INR lakh", title="Official hypothetical monthly example")
axes[0].tick_params(axis="x", rotation=60)
values = []
for tariff in ["2", "2.75", "3.5", "4"]:
    s = deepcopy(c)
    s.update(classification="synthetic", tariff_inr_kwh=tariff)
    values.append(float(audit(s)["penalty_inr"]) / 1e5)
axes[1].plot([2, 2.75, 3.5, 4], values, marker="o")
axes[1].set(
    xlabel="Assumed tariff INR/kWh",
    ylabel="Annual penalty, INR lakh",
    title="Synthetic tariff sensitivity; deliveries fixed",
)
fig.tight_layout()
