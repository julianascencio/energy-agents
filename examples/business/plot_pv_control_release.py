"""
PV control completion: value the last prerequisite, not meter delivery
======================================================================

SYNTHETIC conditional 92-day EUR scenario inspired by Germany's December 18
energy-package announcement. No verified legal eligibility, tariff or field result.
"""
from copy import deepcopy

import matplotlib.pyplot as plt

from energy_agents.business.pv_release import reference_case, run_workflow, screen_release

case = reference_case()
report = screen_release(case)
assert run_workflow(case)['results']['check']['report'] == report
print('SYNTHETIC 2027-07-01 through 2027-09-30; not realised revenue')
print('Plan       Export kWh    Clipped kWh')
for name, plan in report['plans'].items():
    print(name, plan['export_kwh'], plan['curtailed_kwh'])
for key in ('incremental_export_kwh', 'gross_increment_eur', 'incremental_cost_eur',
            'net_increment_eur', 'break_even_incremental_cost_eur'):
    print(key, report[key])

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
axes[0].bar(['Baseline', 'Earlier completion'],
            [float(p['export_kwh']) for p in report['plans'].values()], label='Exported')
axes[0].bar(['Baseline', 'Earlier completion'],
            [float(p['curtailed_kwh']) for p in report['plans'].values()],
            bottom=[float(p['export_kwh']) for p in report['plans'].values()], label='Clipped')
axes[0].set(ylabel='Synthetic kWh over 92 days', title='Same PV and self-consumption')
axes[0].legend()
rates = [0, .035, .07, .105, .14]
for capacity in ['18', '20']:
    values = []
    for rate in rates:
        c = deepcopy(case)
        c['installed_kw'] = capacity
        c['assumed_export_value_eur_kwh'] = str(rate)
        values.append(float(screen_release(c)['net_increment_eur']))
    axes[1].plot(rates, values, marker='o', label=f'{capacity} kW installed')
axes[1].axhline(0, color='black', linewidth=.8)
axes[1].set(xlabel='Assumed net export value EUR/kWh', ylabel='Conditional net EUR',
            title='EUR100 incremental cost; permanent cap at 20 kW')
axes[1].legend()
fig.suptitle('Illustrative inputs; no seasonal forecast or field validation')
fig.tight_layout()
