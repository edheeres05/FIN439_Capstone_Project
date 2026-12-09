I used OpenAI ChatGPT (Codex) to retrieve sources, adapt my prior code, test the app and draft this memo. I also used Purdue GenAI Studio (`gemma4:26b-a4b`) for filing interpretation and ChatGPT for technical documentation, including recording my own pre-run answers in JSON, and documenting the completed test. The financial predictions and DEFER decision were my own. See the validation record for the specific AI uses.

This is for education, not investment advice.

# Committee memo | Oracle and the six-ETF paper pilot | December 7, 2026

**Recommendation: DEFER integrated system use; continue paper monitoring.** Continue tracking both paper portfolios. Keep the existing ETF positions, put additional technology risk on the committee agenda and allocate zero live capital. **Defer the integrated system for committee decision use** because the completed Purdue review found insufficient evidence of full pre-funding and the separate-machine run was student-operated, not an independent operator check. The locked run is complete and supports the unchanged committee action. The current system can demonstrate the calculation.

## Why keep the ETFs?

The intended investor is a student or young adult with a flexible five-year goal and separate emergency reserves. A change in Oracle alone does not justify leaving a diversified ETF. Project 1’s operating downside moves modeled Oracle value from $57.72 to $50.42 a share. If the market moved by the same 12.65% and every other holding stayed flat, the Oracle common-stock position inside VOO would cost the minimum-volatility portfolio about **$1.82 per $10,000**. The maximum-estimated-Sharpe portfolio and the benchmark would each lose **$2.28** through that same channel.

| Paper portfolio | VOO weight | Oracle equity through VOO | Estimated annual net return | Annual volatility |
|---|---:|---:|---:|---:|
| Minimum volatility | 40% | 0.144% | 6.28% | 7.35% |
| Maximum estimated Sharpe | 50% | 0.180% | 12.24% | 14.18% |
| Benchmark | 50% | 0.180% | 6.68% | 9.58% |

Both targets meet the 6% nominal net return floor, 15% volatility ceiling and 5% BIL minimum under the historical estimates. Both use the full 25% annual one-way turnover budget. The maximum-Sharpe portfolio also holds 15% SOXX. The dollar estimate covers one security within VOO. It excludes Oracle bonds, any other fund positions, and moves in other technology companies.

## Locked sensitivity | December 8

Reducing the growth adjustment from −1 to −2 percentage points lowered Oracle's downside value from $50.42 to $45.02 (10.70%). The minimum-volatility stress loss increased from $1.82 to $3.17 per $10,000, while the maximum-Sharpe and benchmark losses increased from $2.28 to $3.96. ETF weights, historical return and volatility estimates, turnover, and the 1,082 feasible grid allocations were unchanged. The original prediction of a small portfolio impact and unchanged DEFER decision was supported; the anticipated slight change in ETF positions was not. No reallocation is built into this stress calculation.

Purdue Studio's manual filing review, after the API returned HTTP 400, found insufficient evidence to conclude that Oracle had already collected unrestricted cash to cover all remaining FY2027 capex. The $11.4 billion first-quarter prepayments are not proof of full coverage. The issuer conclusion remains held for filing review. See [the review receipt](../outputs/filing-review.json) and [locked output](../outputs/locked-result.json).

## What warrants action now?

The broader market evidence raises a different question. XLK returned −8.3% in October and −9.8% in November. RSPT, which equal-weights large US technology stocks at rebalance, returned −4.4% and −7.5%. The proposed implementation of Ethan’s sector concern calls for review when both funds decline in both completed months. This is a governance rule proposed during development. Two negative sector proxies cannot establish that every company fell or that technology will keep falling.

**Conditions and reversals.** Keep the ETF targets in the paper comparison. Review new technology exposure before authorizing an increase. At the next completed month, recalculate the two-month signal from updated, dated sector data. If the signal clears and the portfolio mandate and source checks pass, return additions to ordinary committee review. A 15% account drawdown, stale inputs, nonpositive trailing VOO signal or infeasibility stops new simulated risk. Reassess the Oracle downside when a new filing quantifies cash collections and capex on a comparable basis.

**Decision-use boundary.** About 95.8% of base modeled enterprise value comes from terminal value. WACC is assumed and the equity bridge uses cover shares. The paired operating cases measure sensitivity. They establish neither current fair value nor an actual price response. Reconsider supervised integrated committee use only after independent reproduction and after the filing issue is resolved or appropriately limited. The completed filing review remains insufficient, even though the numerical locked experiment supports the paper-monitoring recommendation. Live capital requires a separate decision.

Evidence and AI dispositions are in [the validation record](validation-and-ai-use.md). The [reviewed baseline](../outputs/reviewed-baseline.json) and [locked result](../outputs/locked-result.json) preserve the exact inputs and output. The decision snapshot is December 7; validation was updated December 8. A separate-machine Windows cold run on Michael’s computer succeeded in approximately 19 minutes on December 8 after Python setup troubleshooting. Ethan operated the computer; independent-operator reproduction and final student review are not yet documented.
