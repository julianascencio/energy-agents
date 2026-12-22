"""
Standalone storage: availability versus dispatch
================================================

**Synthetic full-year Spanish capacity scenario, not an actual award.**
P.O.17 was published 22 December 2026. Its standalone-storage availability basis
is distinct from dispatched energy. Only Article 27(a) exposure is calculated;
this is not total settlement, profit, realised savings or a dispatch model.
"""

from copy import deepcopy

import matplotlib.pyplot as plt

from energy_agents.business.capacity import audit, reference_case, run_workflow

c = reference_case()
r = audit(c)
assert run_workflow(c)["results"]["check"]["report"] == r
print("Synthetic 2027, EUR; no observed award or realised benefit")
for key in ("annual_gross_eur", "availability_deduction_eur",
            "gross_less_availability_only_eur", "incorrect_dispatch_deduction_eur",
            "incorrect_hourly_clipping_deduction_eur", "dispatch_overstatement_eur"):
    print(f"{key}: {r[key]}")
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
keys = ["availability_deduction_eur", "incorrect_hourly_clipping_deduction_eur",
        "incorrect_dispatch_deduction_eur"]
axes[0].bar(["Annual availability", "Incorrect hourly\nclipping", "Incorrect\ndispatch basis"],
            [float(r[k]) / 1000 for k in keys], color=["#247b72", "#b3a067", "#bd6c54"])
axes[0].set(ylabel="Annual deduction (EUR thousand)", title="Synthetic interpretation comparison")
# Keep all 438 stress hours; change only the hours in each synthetic availability bin.
values = []
outages = [0, 20, 40, 58, 80, 100]
for hours in outages:
    s = deepcopy(c)
    s["stress_bins"][0]["hours"] = 438 - hours
    if hours:
        s["stress_bins"][1]["hours"] = hours
    else:
        s["stress_bins"] = s["stress_bins"][:1]
    values.append(float(audit(s)["availability_deduction_eur"]) / 1000)
axes[1].plot(outages, values, marker="o", color="#247b72")
axes[1].set(xlabel="Fully unavailable stress hours (of 438)", ylabel="Deduction (EUR thousand)",
            title="Synthetic sensitivity; other hours at 22 MW")
fig.suptitle("Scenario only — Article 27(a); other obligations and all costs excluded")
fig.tight_layout()
