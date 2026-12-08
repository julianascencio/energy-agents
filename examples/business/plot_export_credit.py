"""
Solar export credits: audit rate mix before estimating benefit
====================================================================

Published WA announcement rates; synthetic exported-kWh bins and costs.
This does not validate customer eligibility, peak time windows or export limits.
"""
from copy import deepcopy

import matplotlib.pyplot as plt

from energy_agents.business.export_credit import reference_case, run_workflow, screen_credit

case = reference_case()
report = screen_credit(case)
assert run_workflow(case)['results']['check']['report'] == report
print('SYNTHETIC conditional AUD/year, not a bill or realised savings')
for key in ('baseline_no_credit_aud', 'gross_credit_aud', 'naive_all_peak_credit_aud',
            'overstatement_aud', 'conditional_net_increment_aud',
            'break_even_incremental_cost_aud'):
    print(key, report[key])
shares = [i/10 for i in range(11)]
values = []
for share in shares:
    c = deepcopy(case)
    c['exports'][0]['kwh'] = str(round(4000*share))
    c['exports'][1]['kwh'] = str(round(4000*(1-share)))
    values.append(float(screen_credit(c)['conditional_net_increment_aud']))
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(shares, values, marker='o')
ax.axhline(0, color='black', linewidth=.8)
ax.scatter([.2],[28], color='red', label='Reference synthetic allocation')
ax.set(xlabel='Assumed peak share of fixed 4,000 kWh exports',
       ylabel='Conditional net AUD/year after assumed AUD60 cost',
       title='Rate-mix sensitivity; no change in physical exports modelled')
ax.legend()
fig.tight_layout()
