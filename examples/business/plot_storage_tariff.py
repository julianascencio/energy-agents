"""
Battery tariff: the year hidden by an average
=============================================

Synthetic INR scenario, not an actual Indian project or a replication of IEEFA.
The fixed tariff must meet both an equity NPV hurdle and every year's cash target.
No LLM, trade, contract approval or physical dispatch is executed.
"""
from copy import deepcopy

import matplotlib.pyplot as plt

from energy_agents.business.storage_tariff import reference_case, run_workflow, screen_tariff

case = reference_case()
report = screen_tariff(case)
workflow = run_workflow(case)
assert workflow['success']
assert workflow['results']['finance']['report'] == report
print('SYNTHETIC SCENARIO — INR, pre-tax; no field validation')
print('Tariff (INR/MW/month) | Equity NPV (INR million) | Worst target shortfall (INR million)')
for key in ('bid', 'average_year_baseline', 'screened'):
    r = report[key]
    print(f"{key}: {r['tariff_inr_per_mw_month']:,.2f} | "
          f"{r['equity_npv_at_hurdle_inr']/1e6:,.2f} | {r['worst_cash_shortfall_inr']/1e6:,.2f}")

fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout='constrained')
years = range(1, 13)
for key, label in [('bid', 'Illustrative bid'), ('average_year_baseline', 'Average-year baseline'),
                   ('screened', 'All-year screen')]:
    axes[0].plot(years, [r['cash_before_debt_inr']/1e6 for r in report[key]['years']],
                 marker='o', label=label)
axes[0].plot(years, [r['debt_service_inr']*1.25/1e6 for r in report['bid']['years']],
             linestyle='--', color='black', label='Required cash before debt')
axes[0].set(xlabel='Operating year', ylabel='INR million/year', title='Year-six cost is visible')
axes[0].legend(fontsize=8)
axes[1].bar(['Average-year\nbaseline', 'Equity floor', 'All-year\nrequirement'],
             [report['average_year_baseline']['tariff_inr_per_mw_month']/1e5,
              report['equity_tariff_floor']/1e5, report['required_tariff']/1e5],
             color=['#d97706', '#0d9488', '#2563eb'])
axes[1].set(ylabel='INR lakh/MW/month', title='Synthetic tariff hurdles')
fig.suptitle('Illustration only — no bankability certification')

print('\nOne-at-a-time sensitivity: all values assumed, no probabilities')
print('Scenario | Required tariff (INR/MW/month) | Change versus base')
scenarios = [('Base', None, None), ('Debt rate 11%', 'debt_rate', .11),
             ('Equity hurdle 16%', 'equity_hurdle', .16),
             ('No upfront grant', 'upfront_grant_inr', 0),
             ('No year-six augmentation cost', 'cash_costs_inr', [40000000]*12)]
for name, key, value in scenarios:
    changed = deepcopy(case)
    if key:
        changed['assumptions'][key] = value
    tariff = screen_tariff(changed)['required_tariff']
    print(f"{name} | {tariff:,.2f} | {tariff-report['required_tariff']:+,.2f}")
plt.show()
