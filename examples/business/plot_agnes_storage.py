"""
AgNes storage financing-fee allowance
================================================================================

Synthetic 50 MW contracted withdrawal connection, 2029–2043. No exemption
is assumed. The regulator's initial EUR4–7/kW/year estimate is a sensitivity
range, not a confirmed tariff. Flat future rates are assumptions.
"""

from copy import deepcopy

import matplotlib.pyplot as plt

from energy_agents.business.agnes import audit, reference_case, run_workflow

c = reference_case()
r = audit(c)
assert run_workflow(c)["results"]["check"]["report"] == r
print("SYNTHETIC — not realised costs, savings or an exemption determination")
print("Evidence triage:", r["screen"]["status"])
print("EUR/kW/year | annual EUR | PV EUR at end-2028")
for row in r["scenarios"]:
    print(row["assumed_rate_eur_kw_year"], row["annual_fee_eur"], row["present_value_eur"])

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
rates = [float(s["assumed_rate_eur_kw_year"]) for s in r["scenarios"]]
axes[0].plot(rates, [float(s["annual_fee_eur"]) / 1000 for s in r["scenarios"]],
             marker="o", label="Withdrawal capacity only")
axes[0].plot(rates, [float(s["incorrect_two_direction_fee_eur_year"]) / 1000
                    for s in r["scenarios"]], linestyle="--", label="Incorrect: both directions")
axes[0].axhline(0, color="gray", linestyle=":", label="Zero-fee baseline")
axes[0].set(xlabel="Assumed EUR/kW/year", ylabel="Annual allowance, EUR thousand",
            title="Financing fee, no exemption assumed")
axes[0].legend(fontsize=8)
for rate in c["assumed_rates_eur_kw_year"]:
    values = []
    for discount in ["0", "0.04", "0.08", "0.12"]:
        s = deepcopy(c)
        s.update(discount_rate=discount, assumed_rates_eur_kw_year=[rate])
        values.append(float(audit(s)["scenarios"][0]["present_value_eur"]) / 1e6)
    axes[1].plot([0, 4, 8, 12], values, marker="o", label=f"EUR {rate}/kW/year")
axes[1].set(xlabel="Nominal discount rate, %", ylabel="15-year allowance PV, EUR million",
            title="Synthetic tariff and discount sensitivity")
axes[1].legend(fontsize=8)
fig.tight_layout()
