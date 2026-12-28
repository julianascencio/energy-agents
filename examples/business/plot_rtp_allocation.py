"""
RTP fuel-credit allocation: exposure is not customer savings
============================================================

Synthetic USD ledger inspired by Georgia PSC Docket 57171 and the 15 December
2026 vote reported by an intervenor. The official filed stipulation is available;
the signed final order is not verified. All costs, loads and bookings below are
assumed. This partial fixed-cost model is not a tariff calculator.

The existing finance role and deterministic orchestrator audit actual versus
projected load bases, signed resale gains, true-ups and matching base entries.
No LLM runs, journal posting, bill savings or commercial ROI are claimed.
"""

from copy import deepcopy

import matplotlib.pyplot as plt

from energy_agents.business.rtp_allocation import audit, reference_case, run_workflow

c = reference_case()
r = audit(c)
assert run_workflow(c)["results"]["check"]["report"] == r
print("SYNTHETIC USD — January to March 2027; no annual extrapolation")
print("Month     Correct credit  All-actual comparator  True-up")
for row in r["months"]:
    print(row["month"], row["incremental_fuel_credit_usd"],
          row["all_actual_comparator_usd"], row["true_up_usd"])
print("Totals:", r["totals"])
print("Assumed review fee: USD30,000, separately funded; commercial ROI unknown")

fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
x = list(range(3))
axes[0].bar([i - .2 for i in x],
            [float(row["incremental_fuel_credit_usd"]) / 1e6 for row in r["months"]],
            width=.4, label="Category-specific bases")
axes[0].bar([i + .2 for i in x],
            [float(row["all_actual_comparator_usd"]) / 1e6 for row in r["months"]],
            width=.4, label="All-actual comparator")
axes[0].set(xticks=x, xticklabels=["Jan", "Feb", "Mar"], ylabel="USD million",
            title="Synthetic monthly incremental credit")
axes[0].legend(fontsize=8)
shares = [0, 10, 20, 30, 40, 50]
credits = []
for pct in shares:
    variant = deepcopy(c)
    for row in variant["months"]:
        row["projected"]["rtp_mwh"] = str(pct * 10)
    credits.append(float(audit(variant)["totals"]["signed_allocation_difference_usd"]) / 1e6)
axes[1].plot(shares, credits, marker="o")
axes[1].axhline(0, color="grey", linewidth=.8)
axes[1].set(xlabel="Assumed projected RTP share (%)", ylabel="USD million over three months",
            title="Signed difference versus all-actual")
plt.show()
