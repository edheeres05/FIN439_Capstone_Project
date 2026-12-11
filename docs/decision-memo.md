I used OpenAI ChatGPT (Codex) to adapt and test my prior models, check calculations, and draft and edit the text. Purdue GenAI Studio (`gemma4:26b-a4b`) reviewed the financing claim. I used Gemini to cross-check numerical validation fixtures. I own the analysis and the decision. I made my locked prediction myself, without AI help.

This project is for education and is not investment advice.

# Committee memo | Oracle and the six-ETF paper pilot

**Decision as of December 7, 2026.** Continue tracking the existing paper portfolios. Review any increase in technology exposure at the next committee meeting. Defer use of the integrated system for allocation decisions and authorize zero live capital. I would reconsider supervised use if the committee resolves the financing question or explicitly limits the system to measuring ETF exposure, with reproducibility evidence reviewed.

**Who this serves.** For a student with a flexible five-year goal and separate emergency savings, a change in Oracle alone would not make me exit a diversified ETF. The size of the actual holding determines how much a single-company concern can cost. Weakness across the sector would give me a reason to review the portfolio.

| Per $10,000 paper account | Minimum volatility | Maximum estimated Sharpe |
|---|---:|---:|
| Allocation to VOO | 40% | 50% |
| Oracle common stock measured through VOO | $14.39 | $17.99 |
| Loss if Oracle follows the modeled low case | $1.82 | $2.28 |
| Loss in a separate broad ETF stress | $200 | $505 |

**How a company loss reaches the investor.** Oracle represented 0.35987% of VOO’s underlying fund in the September 30 schedule, published November 27. The low operating case cuts annual revenue growth by one percentage point and gross margin by half a point. It moves modeled equity value from $57.72 to $50.42 per share. Applying the 12.65% decline to $17.99 gives a $2.28 loss. Other holdings are fixed. Oracle debt, exposure through other funds and spillovers remain unmeasured. Terminal value accounts for about 95.8% of base enterprise value, so the result depends heavily on the 11.4% discount rate and 3% perpetual growth assumption.

**What changes the paper decision.** In the separate ETF stress, VOO falls 5%, QQQ 10%, SOXX 15% and SCHD 3%, while BIL and BND are flat. Only the higher-Sharpe target crosses an illustrative $500 loss threshold. The actual sector monitors also triggered review. In October and November, XLK returned −8.3% and −9.8%, and equal-weighted RSPT returned −4.4% and −7.5%. At the next completed month, review additions under the ordinary mandate if the two-month signal clears and the data and risk checks pass. The mandate requires at least 5% in BIL, caps estimated annual volatility at 15% and pauses new risk at a 15% drawdown.

**Would I change the weights?** The AI-proposed forward screen compares targets against 6% net plus a 0.25-point buffer. The original minimum-volatility target earns 6.21% in the adverse case. Moving five points from VOO to QQQ and five from BIL to BND raises that estimate to 6.30%, with volatility rising from 7.35% to 7.78%. I prefer retaining the original minimum-volatility paper target: both are close, and the 0.09-point return gain is not worth the 0.43-point volatility increase to me. The original meets my 6% mandate; the optional buffer does not authorize trades. Reconsider if the original falls below 6% or the risk-return tradeoff materially improves. The original maximum-Sharpe target clears the buffer at 10.01%. The bond return is an illustrative Treasury-rate proxy. This comparison uses historical covariance and the existing 25% one-way turnover ceiling.

**Why defer the system.** The Purdue review found insufficient evidence that Oracle’s $11.4 billion in quarterly customer prepayments remained unrestricted and covered all remaining FY2027 capital expenditures. If management’s FY2027 spending outlook held, remaining capex after the first quarter would exceed $27.164 billion. The prepayments alone could not cover that amount. Revisit when a filing identifies unrestricted funds available for the remaining spending. The December 8 locked change lowered the downside value to $45.02. I expected a small portfolio effect and slight changes to positions. Losses through VOO rose to $3.17 and $3.96, but the ETF weights stayed fixed because the issuer shock enters after optimization. Michael independently followed the README and launched version 2 in 17 minutes. I subsequently confirmed that the later revision was also run independently; the exact revision, operator and duration of that additional run were not supplied.

[Source and AI-use record](validation-and-ai-use.md) · [Reviewed baseline](../outputs/reviewed-baseline.json) · [Locked result](../outputs/locked-result.json) · [Forward comparison](../outputs/forward-policy-example.json)
