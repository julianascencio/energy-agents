"""
Battery STC changes: stress installer quotes before promising discounts
====================================================================================================

Published policy snapshot; **synthetic** quotes, certificate price and recovery.
December 2026 proposals are conditional on regulations being made. This does not
establish eligibility, authorise repricing or estimate battery operating savings.
"""
from copy import deepcopy

import matplotlib.pyplot as plt

from energy_agents.business.stc_quote import reference_case, run_workflow, screen_quotes

case = reference_case()
report = screen_quotes(case)
assert run_workflow(case)['results']['check']['report'] == report
print('SYNTHETIC conditional exposure, March-April 2027; no realised savings')
print('Quote group | units | baseline STCs/unit | proposal STCs/unit | exposure AUD')
for row in report['rows']:
    print(row['id'], row['installations'], row['baseline_stcs_per_installation'],
          row['proposed_stcs_per_installation'], row['conditional_margin_exposure_aud'], sep=' | ')
for key in ('stc_reduction', 'conditional_margin_exposure_aud', 'assumed_review_cost_aud',
            'conditional_net_recovery_aud', 'break_even_recovery_fraction'):
    print(key, report[key])

fig, ax = plt.subplots(figsize=(8, 4.5))
labels = ['20 kWh / March\n10 installations', '28 kWh / April\n5 installations',
          '50 kWh / April\n2 installations']
values = [float(r['conditional_margin_exposure_aud']) for r in report['rows']]
bars = ax.bar(labels, values, color=['#156082', '#e97132', '#196b24'])
ax.bar_label(bars, fmt='AUD %.0f', padding=3)
ax.set(ylabel='Conditional margin exposure (AUD)', ylim=(0, 9000),
       title='If proposed rules take effect: synthetic fixed-price quote exposure')
fig.tight_layout()

# Recovery is a separate assumption; discovering exposure does not recover cash.
fig, ax = plt.subplots(figsize=(8, 4.5))
fractions = [i/10 for i in range(11)]
for price in ('30', '38', '40'):
    values = []
    for fraction in fractions:
        c = deepcopy(case)
        c['assumed_recovery_fraction'] = str(fraction)
        c['assumed_net_aud_per_stc'] = price
        values.append(float(screen_quotes(c)['conditional_net_recovery_aud']))
    ax.plot(fractions, values, marker='o', label=f'Assumed net AUD{price}/STC')
ax.axhline(0, color='black', linewidth=.8)
ax.set(xlabel='Assumed fraction of policy exposure recovered after human review',
       ylabel='Conditional net recovery after AUD850 review cost',
       title='Synthetic sensitivity: no recovery means an AUD850 cost')
ax.legend()
fig.tight_layout()
