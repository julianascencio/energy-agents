"""
Partial battery swap: fixed revenue still leaves exposure
=================================================================

SYNTHETIC April-June 2028 scenario, inspired by a company announcement.
All rates, settlement mechanics and monetary inputs are hypothetical.
No contract valuation, realised benefit, dispatch or LLM benchmark.
"""

from copy import deepcopy

import matplotlib.pyplot as plt

from energy_agents.business.tolling import audit, reference_case, run_workflow

case = reference_case()
report = audit(case)
run = run_workflow(case)
assert run["success"] and run["results"]["check"]["report"] == report
print("SYNTHETIC, EUR; full months only; before tax, debt, capex and financing")
print("Month | Merchant | Screened swap | Signed change | Naive add-fixed error")
for row in report["rows"]:
    print(" | ".join(row[k] for k in ("month", "merchant_margin_eur", "screened_margin_eur",
                                     "change_vs_merchant_eur", "naive_minus_screened_eur")))
print("Quarter totals:", report["totals"])
print("Break-even EUR/MW/month:", report["algebraic_break_even_fixed_eur_per_mw_month"])
print("Direct/scripted numerical parity: True; LLM metrics unknown; EDI execution: False")
fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
names = ["Merchant", "Screened swap", "Naive add-fixed"]
keys = ["merchant_margin_eur", "screened_margin_eur", "naive_add_fixed_margin_eur"]
values = [float(report["totals"][k]) / 1e6 for k in keys]
bars = axes[0].bar(names, values, color=["#56758c", "#16806a", "#bb704d"])
axes[0].bar_label(bars, fmt="%.3f")
axes[0].set(ylabel="Quarter margin (EUR million)", title="Omitting reference settlement adds EUR 1.320m",
            ylim=(0, 3.9))
rates = [2000, 3000, 4000, 5000, 6000]
for ref_shift, label in [(0, "Base reference"), (100000, "+EUR 100k reference each month")]:
    changes = []
    for rate in rates:
        altered = deepcopy(case)
        altered["fixed_eur_per_mw_month"] = str(rate)
        for row in altered["months"]:
            row["reference_net_da_eur"] = str(int(row["reference_net_da_eur"]) + ref_shift)
        changes.append(float(audit(altered)["totals"]["change_vs_merchant_eur"]) / 1e6)
    axes[1].plot(rates, changes, marker="o", label=label)
axes[1].axhline(0, color="black", linewidth=.8)
axes[1].set(xlabel="Assumed fixed rate (EUR/MW/month)", ylabel="Change vs merchant (EUR million)",
            title="Holding actual operation and other costs fixed")
axes[1].legend(fontsize=8)
axes[1].grid(alpha=.25)
fig.suptitle("SYNTHETIC partial day-ahead swap — conditional arithmetic, not realised benefit")
fig.tight_layout()
