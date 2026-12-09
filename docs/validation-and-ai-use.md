# Validation and AI use | December 7 decision snapshot, updated December 8, 2026

## Decision and sources

| Claim or input | Observation and availability | Transformation, check and limitation |
|---|---|---|
| Oracle operating cases | Project 1 model, using August 31 balances. Oracle’s quarterly filing became public September 11. Project 1 was prepared October 19. | Re-run the same pro forma and FCFF code for base and the published low case. Low reduces FY2028–31 growth by 1 percentage point and gross margin by 0.5 point. Both use 11.4% WACC, 3% perpetual growth, the same share count and financing treatment. Sources: [10-Q](https://www.sec.gov/Archives/edgar/data/1341439/000119312526389274/orcl-20260831.htm), [filing index](https://www.sec.gov/Archives/edgar/data/1341439/000119312526389274/0001193125-26-389274-index.htm), [Project 1 ledger](https://github.com/edheeres05/Project1/blob/914ffe8a853d7190011d0c24091aa58bf6672f84/ORCL_Project1/docs/source-ledger.md). |
| ORCL exposure in VOO | September 30 fund schedule, filed November 27 at 14:14:54 Eastern. VOO is the ETF share class of Series S000002839. | Oracle common equity $6,233,038 thousand divided by fund NAV $1,732,017,177 thousand gives 0.3598716%. The form separately reports 0.3598564% for Oracle. Difference 0.0000152 percentage point. The two presentations have different displayed positions. Use numerator and denominator from the exhibit together. The exact reason for the difference is unresolved. [Schedule](https://www.sec.gov/Archives/edgar/data/36405/000003640526000657/vg_500index.htm) · [Form C.2, ORCL ISIN US68389X1054](https://www.sec.gov/Archives/edgar/data/36405/000003640526000657/xslFormNPORT-P_X01/primary_doc.xml) · [filing date and ETF class](https://www.sec.gov/Archives/edgar/data/1671933/000003640526000657/0000036405-26-000657-index.htm). |
| ETF universe and investability | Project 2 froze 60 monthly returns through October, captured Nov 24. DGS3MO 4.37% on Nov 23, available Nov 24. | Six historical series converted from percent to decimal once. Recover source hashes in engine.py. Fees 10 bps per dollar traded. 5% allocation increments, 53,130 candidates, 1,082 feasible. No partial November observations enter the optimizer. [Original source reconciliation](https://github.com/edheeres05/Project2_FIN439/blob/c042b2db243793ee7602a17718c38658fc869132/docs/data-provenance.md). |
| Broad technology check | Two completed months, Oct and Nov, read Dec 7. XLK −8.3%, −9.8%. RSPT −4.4%, −7.5%. | Dividend-reinvested series rounded to 0.1 pp. Both months must be negative for both funds. Neither is a new portfolio holding. RSPT’s separately published −4.42% and −7.48% round to the same values. These monitors partly overlap and both cover S&P 500 technology. [XLK](https://chartrow.com/quote/xlk/monthly-returns) · [RSPT](https://chartrow.com/quote/rspt/monthly-returns) · [RSPT comparison](https://portfolioslab.com/symbol/RSPT). |
| Filing interpretation | Oracle 10-Q Note 1 and MD&A, publicly available Sept 11. | sources/filing.json holds analyst-prepared factual paraphrases. The AI quotes those cards. The reviewer checks their meaning and numbers against the actual filing. Backlog, quarterly prepayments, future receipts and available financing answer different questions. |
 
The integrated decision is frozen as of December 7. The November 27 fund filing was unavailable on Project 2’s November 24 decision date. The capstone reruns that engine on December 7. October 30 was the last trading observation used by the ETF engine, 38 days before the review, within the inherited 45-day limit. November sector returns enter only the December review. The sector packet is marked available on its actual retrieval date. The app is a frozen research exercise. Any later decision requires refreshed evidence.

## Verification completed in development

1. Both Project 1 published per-share outputs reproduce to the cent. The ratio of unrounded case to base implies −12.6493%. Applying that as a hypothetical price shock is an explicit modeling choice. The October Oracle market price never enters the computation.
2. Independent units check using rounded figures: $10,000 × 40% × 0.35987% × (−12.6493%) = −$1.82. For a 50% VOO weight, the loss rounds to $2.28. These are conditional scenario dollars on total paper NAV. Adding the shock to expected annual returns would mix measures.
3. Cross-component failure: substitute MSFT as the issuer of the holding while retaining the ORCL valuation. Project 2 still returns PILOT. The integrated decision holds new action, withholds the dollar estimate and returns DEFER. A deliberately invalid financing response also withholds the amount, rather than silently filling zero.
4. Availability test: reject the September holding on November 26, accept it November 27 and 28 for an end-of-day decision. Sector return −0.1%, 0.0% and +0.1% at the decision boundary activate, clear and clear the warning, respectively, when the other three observations are negative.
5. AI guard: controlled fixtures with a fabricated citation, a claimed proof of pre-funding, missing cash/spending evidence or a changed prompt are rejected. A valid reviewed fixture permits the paper-monitoring route. These are software tests. No test fixture is an actual Purdue reply or Ethan’s personal challenge.
6. The education mandate is unchanged. The system can flag an issuer problem in a passing ETF book. It does not infer that VOO, QQQ or SOXX must be sold because of Oracle. Realized ETF performance, full look-through exposure, diversification in a crisis and the sensitivity’s validity as a stock-price shock remain unknown.

[Cross-component failure output](../outputs/cross-component-test.json) · [Test results](../outputs/test-results.txt) · [numerical output](../outputs/baseline.json).

## Named AI use and dispositions

| Interaction | Use | Disposition and evidence |
|---|---|---|
| OpenAI ChatGPT, Codex (GPT-6 family; no finer build ID exposed here), Dec 7 | Retrieved course instructions and prior commits, adapted both models, researched EDGAR and sector data, wrote and ran checks, drafted the interface and documents. | Kept prior finance code and checked reproduced values. Qualified VOO-only exposure. Corrected the draft evidence boundary to the later November 27 holdings publication date. The older November 24 date cannot support that claim. |
| Ethan Heeres, Dec 7 | Policy judgment | Ethan stated that an ORCL move alone would not justify leaving an ETF, but sector-wide weakness would warrant concern. The two-fund, two-month operational rule is a proposed implementation. The two-fund, two-month threshold remains a proposed governance implementation; no separate student confirmation of that exact threshold is claimed. |
| Purdue GenAI Studio, `gemma4:26b-a4b`, Dec 8 | Filing interpretation via manual fallback after Purdue returned HTTP 400. | Actual response saved verbatim with the prompt, source-card citations, model, route, and reviewer note in [filing-review.json](../outputs/filing-review.json). The validated finding is `insufficient_evidence`. |
| OpenAI ChatGPT (GPT-6.2), Dec 7–8 | Asked for the experiment fields, assembled Ethan’s answers into JSON and edited their wording, recovered the filing receipt, troubleshot Git and Windows encoding, and drafted the post-run documentation. | Ethan supplied his own financial expectations and DEFER decision before execution. The recorded prediction distinguishes his judgments from the assistance used to prepare the file. The original committed prediction is preserved unchanged. |

### Actual AI challenge and disposition

On December 8 the Purdue API returned HTTP 400. The manual Purdue Studio route used `gemma4:26b-a4b` with the same two messages and preserved the actual response. The model concluded that available evidence was insufficient to establish full pre-funding of remaining FY2027 capital expenditures. It cited the $11.4 billion first-quarter customer prepayments and management’s statement that FY2027 capital spending would exceed FY2026.

Ethan agreed with the finding and retaining Oracle on watch while tracking the existing paper positions. The saved reviewer note documents an AI-assisted check of Note 1 and MD&A: the disclosed prepayments do not establish that the same cash remained unrestricted and available for all remaining capital spending. Management also discusses future operating cash flow and financing arrangements. The conclusion is accepted with that qualification; the review does not establish full cash coverage, a funding shortfall, or a stock-price prediction. The source-card citations were validated by the application, and the model's response is retained in its original form. The reviewer check was AI-assisted, not represented as a wholly AI-free independent source audit.

The [filing-review receipt](../outputs/filing-review.json) preserves the exact prompt, raw response, parsed finding, review timestamp (2026-12-08T22:33:16.046221+00:00), and reviewer note. Its prompt digest is `1a25042ea903fcc2dca0afe85aa655e00e0163f695a9cbcbf00650bd4502bb71`. The [reviewed baseline](../outputs/reviewed-baseline.json) and both locked cases use this same receipt. The filing decision remains insufficient evidence, the issuer conclusion is held for review, and committee use remains DEFER. No live capital is authorized.

## Locked Changed-Input Record | December 8, 2026

- Baseline commit: [a4330f6](https://github.com/edheeres05/FIN439_Capstone_Project/commit/a4330f6), the parent of the prediction commit; [reviewed numerical baseline](../outputs/reviewed-baseline.json).
- Prediction: [original committed JSON](https://github.com/edheeres05/FIN439_Capstone_Project/blob/4740a6ac30ca879c244adc748d4a7ed3d8f620f6/docs/locked-prediction.json), commit `4740a6ac30ca879c244adc748d4a7ed3d8f620f6`. Recorded December 8 at 18:24:55.8955840 EST. The prediction was pushed before the successful run, as observed in the local terminal. Its recorded time is the file-preparation time, not a claim about when Ethan first formed his views.
- Run: December 8 at 18:39:03.779294 EST (23:39:03.779294 UTC). [Preserved result](../outputs/locked-result.json). Decision date remains December 7. The run used `python -X utf8 locked_run.py (git rev-parse HEAD)` in PowerShell. The earlier attempt failed at receipt comparison because of Windows default text encoding; a proposed source patch failed from shell quoting and changed nothing. Python UTF-8 mode resolved the failure. No financial inputs, source code, filing receipt, or prediction were modified between the prediction commit and successful execution. AI assisted with troubleshooting before the successful command; the runner itself is offline and does not call a generative model. Whether AI assistants were closed during execution must be confirmed by Ethan, not inferred from the output.
- Single changed input: `growth_shift_pp`, −1.0 to −2.0 percentage points (FY2028–31 revenue growth adjustment). Gross-margin adjustment stays −0.5 pp, FY2028 capex adjustment stays 0%, portfolio estimates and constraints, source data, and review receipt remain fixed.

| Evidence | Before | After | Expected vs. actual |
|---|---:|---:|---|
| Oracle modeled downside value/share | $50.42 | $45.02 | Decreased, as predicted |
| Oracle hypothetical shock vs. unchanged $57.72 base | −12.65% | −22.00% | More negative |
| Benchmark impact, bps / dollars per $10,000 | −2.28 | −3.96 | Small incremental loss |
| Minimum-volatility impact, bps / dollars per $10,000 | −1.82 | −3.17 | Small incremental loss |
| Maximum-estimated-Sharpe impact, bps / dollars per $10,000 | −2.28 | −3.96 | Small incremental loss |
| Feasible allocation grid | 1,082 | 1,082 | Unchanged |
| All ETF weights, net estimates, volatilities and turnover | Unchanged baseline | Identical | No reallocation, contrary to part of prediction |
| Portfolio engine | PILOT, paper only | PILOT, paper only | Unchanged |
| Filing finding | insufficient_evidence | insufficient_evidence | Fixed |
| System committee use | DEFER | DEFER | Correct |
| Live allocation | 0 | 0 | Unchanged |

The downside valuation decreased $5.40 per share (10.70% relative to the before-case value). The minimum-volatility portfolio’s incremental modeled loss was about $1.35 per $10,000; the maximum-Sharpe and benchmark losses increased about $1.68 per $10,000. The result supports the original prediction that the measured portfolio impact would be small, because Oracle equity through VOO is only 0.144% or 0.180% of portfolio value. The predicted slight change in paper positions did not occur: the portfolio engine uses the same historical estimates and mandate in both cases. The integration multiplies the corporate shock by the fixed exposure; it does not feed the Oracle scenario into the optimizer or automatically offset it by buying another ETF. This is the explanation for the prediction discrepancy, not an adjustment to the original prediction.

Both candidates still pass the inherited constraints, sector review remains active, and the filing finding remains insufficient. The action is unchanged: continue tracking existing paper positions and review broad technology weakness before adding risk. No issues or funding failures were returned in either run. System use stays DEFER. The results cover the VOO common-equity channel only and do not establish realized returns or total Oracle exposure.

## Independent cold run and final freeze

The development machine launched the web server and received HTTP 200 for the dashboard, baseline recalculation and manual-review page. A missing credential produced a controlled error, and a local test response downloaded a structured receipt. The later actual Purdue API request failed with HTTP 400; the manual Purdue Studio response is recorded above. No successful authenticated API call is claimed. Visual browser rendering remains unverified on this machine because its Chromium executable is missing. Development tests belong to this capstone. Project 2’s family cold run belongs to the older project. The genuine filing-review receipt and locked experiment now exist. The videos, transcripts and final freeze remain pending.

### Separate-machine cold-run record — December 8, 2026

| Field | Reported evidence |
|---|---|
| Operator and device | Ethan Heeres on his friend Michael’s Windows computer |
| Elapsed time | Approximately 19 minutes including troubleshooting |
| Setup | Fresh-download README setup; Python 3.12 prerequisite initially unavailable, `py` unrecognized, and the terminal initially in the wrong folder |
| Setup failures | Python installation reported exit code 5 / `0x80070005` (access denied); virtual environment setup could not proceed before Python was installed |
| Resolution | Python installed; correct project directory and environment setup used; no financial-model change was needed |
| Result | Application launched and displayed expected results, as reported by Ethan. No numerical discrepancy reported. |
| Evidence boundary | Student-reported separate-machine cold run; Ethan operated the computer. No independent operator or separate reviewer sign-off is claimed. |

The setup failures show that the Python prerequisite and project-directory instructions matter for a clean Windows installation. The observed launch supports portability; it does not resolve the insufficient filing evidence or establish independent-operator reproduction. The system decision remains DEFER.
