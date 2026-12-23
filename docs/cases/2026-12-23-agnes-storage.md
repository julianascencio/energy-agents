# 23 December 2026 — AgNes storage financing-fee allowance

## News selection and source checkpoint

The [Bundesnetzagentur announcement of 23 December](https://www.bundesnetzagentur.de/SharedDocs/Pressemitteilungen/DE/2026/20261223_Agnes.html) follows its [AgNes decision of 22 December](https://www.bundesnetzagentur.de/1059162). This advances the previous unresolved final-determination partition. The decision's notification date is 1 January 2027; financing-fee implementation begins in 2029. Publication, notification and implementation are not interchangeable. No trending claim is made.

Retrieved the 377-page binding German PDF over verified HTTPS on 23 December. SHA-256: `5e65423d0d493a5f35a79fb4f32b57f22beec4becb149793eddd60ec6631be3f`. The web reader failed for this file, but direct download and local text extraction succeeded. Reviewed Tenor 1.2, 2(4), 10.1, 17.6 and 21 and reasons paragraphs 388–389/921–926, not the entire decision. The 48-page English courtesy translation is not legally binding. Exact retrieval URL and reviewed scope are saved in `data/agnes/evidence.json`.

The case distinguishes component-order commitments from a board approval; the 50% binding-order criterion and 25% material-loss indicator serve different purposes. Losses below 25% require individual assessment and are not an automatic rejection. The deadline for documentary evidence is 31 March 2027. The tool does not evaluate all statutory exemption criteria, the auction route or pumped-storage expansions. It cannot grant an exemption or recommend hurried orders. The initial EUR4–7/kW/year press estimate is not a fixed tariff schedule.

Compared new and changed candidates within the last 72 hours:

| Candidate | Verified evidence and decision |
| --- | --- |
| AgNes | Final primary rule resolves a recorded source gap; imminent evidence planning and a distinct storage-financing-fee capability. Selected. |
| [Scatec Buciumi](https://www.scatec.com/en/scatec-has-reached-financial-close-and-starts-construction-of-battery-storage-project-in-romania/) | Financial close/construction release 22 December, 88 MW/176 MWh, EUR52m capex and EUR23.4m EBRD debt. Prices and debt terms absent; existing merchant/debt/completion cases cover adjacent decisions. EPC contract share is not profit. |
| [China grid-connection operating rules](https://xxgk.jcgov.gov.cn/szfgzbm/jcsnyj/fdzdgknr_31618/fgwj_31628/202612/t20261223_2425989.shtml) | Government republication 23 December of a 10 December instrument. Read opening scope/dispatch provisions; regional penalty economics and remaining chapters are unprocessed. Do not recast republication as the event date. |
| [SSE Berwick Bank](https://www.sse.com/) and Entech financing | Reused the morning's verified transaction/guarantee-versus-cash distinctions. No changed commercial terms verified; adjacent capabilities already exist. |

Previously recorded customer-specific eligibility, final tariffs and other unrelated source gaps remain unresolved. The AgNes checkpoint advances only for the reviewed final-rule scope and completed implementation/validation; it does not mark the entire 377-page decision processed.

## Business decision and economics

Potential buyer: German battery developer, infrastructure investor or project-finance adviser. Proposed offering: a documented tariff-risk and capital-commitment evidence review supporting an investment-model allowance. Willingness to pay, service cost and realised customer benefit are unknown. No purchases, contracts, communications, filings, trades or physical controls are performed.

All project and contract inputs are **synthetic**. A 50 MW contracted withdrawal connection and 70 MW feed-in connection are modelled over 2029–2043 with no verified exemption, flat nominal annual prices, year-end cash payments and an 8% discount rate to end-2028. The 70 MW export capacity does not enter the standalone-storage financing-fee basis. The annual allowance is EUR200,000 / EUR275,000 / EUR350,000 at assumed rates of EUR4 / EUR5.5 / EUR7 per kW/year. Corresponding PVs are EUR1,711,895.74 / EUR2,353,856.64 / EUR2,995,817.54. These are modelled cost allowances, not project NPV, realised losses or savings.

Baseline: a model with zero financing fees throughout the horizon. Intervention: make the omitted allowance explicit while exemption is unconfirmed. At the midpoint the omitted PV is EUR2,353,856.64. A second incorrect baseline charges both directions, producing EUR660,000/year and a EUR385,000/year overstatement. The gallery compares these calculations and varies nominal discount rates from 0% to 12%; it makes no agent-superiority claim. No exemption is subtracted even when the evidence threshold screen passes. Other grid charges, dynamic prices, taxes, connection costs, inflation and actual exemption duration are not established.

The synthetic evidence has EUR11m binding orders against EUR20m component acquisition/manufacturing cost (55%), dated 20 December, and EUR4m assessed exit losses (20%). The output is `case_by_case_loss_review`. The component-cost denominator is not total project capex. Amounts and documentary references are invented, and orders/losses are assumed assessed as of the input date. No actual contracts or losses are certified.

## Capability, prompts and EDI reuse

Default branches inspected: energy-agents `93aca7194007fde19afef86ab2a8c6f9b76568c4`; energy-data-insights `f4751cccf55ce444e965657841b8e10d517d6436`. No AGENTS.md exists in the retrieved target tree. Reused the verified unchanged professional-role/awareness status: #2/#21/#22 merged into main, #3 merged into the professional-role branch. Open PR39–46 were refreshed and are distinct unfinished cases with unchanged heads; no duplicate is created. No active competing worker or authorized integration claim was observed in current company state.

The implementation reuses the project-finance analyst role, dependency-aware orchestrator and input digest. `src/energy_agents/data/agnes/skill.json` saves the actual reusable user request, mandates, input schema, tools, evidence requirements, handoffs, output contract and acceptance criteria. No new role or personal skill is created. Evidence -> finance -> complete-report recomputation binds the original input to the output, blocks finance after invalid evidence and rejects unavailable actions. Recomputation is not independent review. Default execution is deterministic, offline and key-free; no LLM run, benchmark or field validation is claimed. Model tokens/cost/latency are unknown.

Inspected EDI `methods/src/energy_methods/bess_merchant_finance.py` at the recorded commit: Git blob `993330daa80b50c66805b555f7e519baaf9bfe23`, SHA-256 `9f1e7a10f229d55487c284b490848f6b47cb37ba14b564c26df504fab2b55c19`. The existing pinned `energy-methods==0.1.1` wheel contains exactly these module bytes. The explicit `edi_margin_bridge` adapter verifies that hash, then calls upstream annual-discharge and required-margin methods; no method is copied. Core calculations require Python >=3.11 only; optional EDI execution uses Python >=3.12 and `requirements/operations.txt`.

An actual local optional EDI run used synthetic 100 MWh purchased/cycle, one cycle/day, 90% round-trip efficiency, 95% availability and 98% annual retention. It produced 31,207.5 MWh in year one and a EUR10.112023/MWh additional captured-margin hurdle to fund the midpoint's EUR4.125m undiscounted fees over 15 years. This excludes fees already in baseline captured margin. It is not a forecast, DSCR or physically validated dispatch result; the upstream model assumes 365-day years. Discovery metadata (`execution: false`) and the separate actual execution receipt are distinct.

## Reproduction, validation and publication

```bash
python -m pip install -e '.[dev,docs,quantum,mcp]' pandas
python -m pip install --no-deps --require-hashes -r requirements/operations.txt
energy-agents-agnes --output outputs/agnes
energy-agents-agnes --edi --output outputs/agnes_edi
python -m pytest
ruff check .
python -m build
MPLBACKEND=Agg sphinx-build -W --keep-going -b html docs/sphinx/source docs/sphinx/build/html
```

Optional quantum-backend tests additionally require the repository's quantum-hybrid extra and CPU torch. No live market/account run is needed. A source refresh should retrieve the recorded decision URL, verify its hash and review changes before updating the evidence fixture; never silently treat a changed source as equivalent. Real-customer use needs a separately reviewed input/evidence adapter.

The synthetic input SHA-256 is `c642aaedd64cfe2c7fe57a87ee0b1c8a198da6c360eb81fd39d6394794443194`. The focused PR will be available through this [stable branch lookup](https://github.com/julianascencio/energy-agents/pulls?q=is%3Apr+head%3Ascheduled%2Fagnes-storage-20261223-pm). Its numbered URL, final head and hosted checks are recorded in the PR body/provider result after the one source publication. No merge or deployment follows from local validation alone; independent review and a current authorized integration claim remain separate gates.

Local validation: 895 tests passed with no skips, including 51 new focused tests and the optional EDI execution tests. Ruff, sdist/wheel and the strict full Sphinx/gallery build passed. Two initial title-underline warnings were fixed before the successful strict build. Inspected the generated chart and rendered economic table, and verified installed-wheel module/data bytes and isolated no-dependency CLI parity. The actual optional EDI run reconciled the cumulative fee funding hurdle.

Before publication, main and all eight other open PR heads were rechecked unchanged. GitHub rulesets returned an empty list; branch-protection details were inaccessible (HTTP 403, Resource not accessible by integration). No authorized active integration claim or independent approval was found. Hosted checks on the final head must still be verified after publication; missing administrative visibility is not treated as a pass.
