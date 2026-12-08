"""
Battery auction: selection price is not the fixed-revenue rate
===============================================================================

Observed, provisional CCEE rows from 4 December 2026. Amounts are BRL per year,
not earned revenue. The locational factor affects the selection index; it must
be reversed when reconstructing fixed revenue. No agent superiority is claimed.
"""
import matplotlib.pyplot as plt

from energy_agents.business.award import audit_awards, reference_case, run_workflow

case = reference_case()
report = audit_awards(case)
run = run_workflow(case)
assert run['success'] and run['results']['check']['report'] == report
print('OBSERVED PROVISIONAL ROWS — calculation, not realised customer benefit')
print('Project | Naive BRL/year | Reconstructed BRL/year | Reported BRL/year | Gap')
for row in report['rows']:
    print(' | '.join(str(row[k]) for k in ('name', 'naive_brl_year',
          'reconstructed_brl_year', 'reported_brl_year', 'interpretation_gap_brl_year')))
print('Combined interpretation gap BRL/year:', report['interpretation_gap_brl_year'])
print('Deterministic/workflow parity:', run['success'])
print('LLM cost, latency, tokens: unknown; no LLM run')
fig, axes = plt.subplots(1, 2, figsize=(10, 4.8))
x = list(range(len(report['rows'])))
axes[0].bar([i-.18 for i in x], [float(r['naive_brl_year'])/1e6 for r in report['rows']],
            width=.36, label='Naive price × MW')
axes[0].bar([i+.18 for i in x], [float(r['reported_brl_year'])/1e6 for r in report['rows']],
            width=.36, label='Reconciled reported RF')
axes[0].set(xticks=x, xticklabels=[r['name'] for r in report['rows']],
            ylabel='BRL million/year', title='Provisional auction amounts')
axes[0].legend(fontsize=8)
# Explicit hypothetical operational-payment sensitivity, not a rule implementation.
# Holding base reported RF fixed, proportional reductions of 0..20% are assumptions.
reductions = [0, 5, 10, 15, 20]
base = float(report['reported_total_brl_year'])
axes[1].plot(reductions, [base*(1-r/100)/1e6 for r in reductions], marker='o')
axes[1].set(xlabel='Assumed uniform payment reduction (%)',
            ylabel='BRL million/year', title='Hypothetical payment sensitivity')
axes[1].grid(alpha=.25)
fig.suptitle('Revenue interpretation audit — not profit, NPV or realised savings')
fig.tight_layout()
