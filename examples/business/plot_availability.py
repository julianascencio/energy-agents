"""
Forced-outage margin allowance
====================================================================================================

Observed historical country benchmarks; synthetic commercial exposure.
Partial derating changes the budget allowance, not realised savings.
"""

from copy import deepcopy

import matplotlib.pyplot as plt

from energy_agents.business.availability import audit, reference_case, run_workflow

c = reference_case()
r = audit(c)
assert run_workflow(c)["results"]["check"]["report"] == r
print("Synthetic annual exposure, EUR; not realised loss")
print("Country | full-only | including partial derating | difference")
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for i, country in enumerate(["DE", "ES", "FR"]):
    scenario = deepcopy(c)
    scenario["country"] = country
    result = audit(scenario)
    values = [
        float(result[k])
        for k in [
            "full_only_allowance_eur",
            "equivalent_allowance_eur",
            "incremental_budget_exposure_eur",
        ]
    ]
    print(country, *values)
    axes[0].bar(i - 0.18, values[0] / 1e6, width=0.36, color="steelblue")
    axes[0].bar(i + 0.18, values[1] / 1e6, width=0.36, color="orange")
axes[0].set(
    xticks=range(3),
    xticklabels=["DE", "ES", "FR"],
    ylabel="Modelled allowance, EUR million",
    title="Full-only (blue) vs equivalent (orange)",
)
for margin in ["15", "30", "45"]:
    values = []
    for factor in ["0.5", "1", "1.5"]:
        scenario = deepcopy(c)
        scenario.update(margin_eur_mwh=margin, factor_multiplier=factor)
        values.append(float(audit(scenario)["incremental_budget_exposure_eur"]) / 1e3)
    axes[1].plot([0.5, 1, 1.5], values, marker="o", label=f"EUR {margin}/MWh")
axes[1].set(
    xlabel="Assumed historical-factor multiplier",
    ylabel="Extra allowance, EUR thousand",
    title="Spain: scenario sensitivity, not confidence bounds",
)
axes[1].legend()
fig.tight_layout()
