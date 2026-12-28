"""
Conditional captive-solar battery budget
========================================

CSERC's worked illustration and an additive-clause reading produce different
sizes. Effectivity and interpretation are unresolved. Costs are synthetic,
not supplier quotes, realised savings or project investment recommendations.
"""
from copy import deepcopy

import matplotlib.pyplot as plt

from energy_agents.business.cserc_sizing import audit, reference_case, run_workflow

c = reference_case()
r = audit(c)
assert run_workflow(c)['results']['check']['report'] == r
print('Conditional scenarios; legal interpretation and Gazette status unresolved')
print('Scenario | MW | MWh | Indicative equipment budget INR')
for row in r['scenarios']:
    print(row['scenario'], row['bess_mw'], row['bess_mwh'], row['equipment_budget_inr'])
print('Separate assumed review cost INR:', r['review_cost_inr'])
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].bar(['Flat quote', 'Worked recipe', 'Additive reading'],
            [float(s['bess_mwh']) for s in r['scenarios']], color=['gray', '#247ba0', '#e18a28'])
axes[0].set(ylabel='Battery sizing arithmetic, MWh', title='25 MW solar, explicit 10 MW demand basis')
for i, row in enumerate(r['scenarios']):
    axes[0].text(i, float(row['bess_mwh']) + .4, f"{float(row['bess_mwh']):g}", ha='center')
axes[0].set_ylim(0, 29)
costs = ['12000', '18000', '24000']
for key, label in [('worked_minus_flat_budget_inr', 'Worked recipe minus flat'),
                   ('additive_minus_worked_budget_inr', 'Additive minus worked')]:
    values = []
    for cost in costs:
        varied = deepcopy(c)
        varied['unit_cost_inr_per_kwh'] = cost
        values.append(float(audit(varied)[key]) / 1e6)
    axes[1].plot([int(x) for x in costs], values, marker='o', label=label)
axes[1].set(xlabel='Assumed equipment INR/kWh', ylabel='Budget difference, INR million',
            title='Synthetic cost sensitivity; sizes fixed')
axes[1].legend(fontsize=8)
fig.tight_layout()
