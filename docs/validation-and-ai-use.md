# Validation and AI use | December 7 decision snapshot, updated December 10, 2026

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
5. AI guard: controlled fixtures with a fabricated citation, a claimed proof of pre-funding, missing cash/spending evidence or a changed prompt are rejected. A valid reviewed fixture permits the paper-monitoring route. These are software tests. No test fixture is an actual Purdue reply or my personal challenge.
6. The education mandate is unchanged. The system can flag an issuer problem in a passing ETF book. It does not infer that VOO, QQQ or SOXX must be sold because of Oracle. Realized ETF performance, full look-through exposure, diversification in a crisis and the sensitivity’s validity as a stock-price shock remain unknown.

[Cross-component failure output](../outputs/cross-component-test.json) · [Test results](../outputs/test-results.txt) · [numerical output](../outputs/baseline.json).

## Named AI use and dispositions

| Interaction | Use | Disposition and evidence |
|---|---|---|
| OpenAI ChatGPT, Codex (GPT-6 family; no finer build ID exposed here), Dec 7 | Retrieved course instructions and prior commits, adapted both models, researched EDGAR and sector data, wrote and ran checks, drafted the interface and documents. | Kept prior finance code and checked reproduced values. Qualified VOO-only exposure. Corrected the draft evidence boundary to the later November 27 holdings publication date. The older November 24 date cannot support that claim. |
| My policy judgment, Dec 7 | Policy judgment | I stated that an ORCL move alone would not justify leaving an ETF, but sector-wide weakness would warrant concern. The two-fund, two-month rule is a proposed way to implement that judgment. |
| Purdue GenAI Studio, `gemma4:26b-a4b`, Dec 8 | Filing interpretation via manual fallback after Purdue returned HTTP 400. | Actual response saved verbatim with the prompt, source-card citations, model, route, and reviewer note in [filing-review.json](../outputs/filing-review.json). The validated finding is `insufficient_evidence`. |
| OpenAI ChatGPT (GPT-6.2), Dec 7–8 | Asked for the experiment fields, assembled my answers into JSON and edited their wording, recovered the filing receipt, troubleshot Git and Windows encoding, and drafted the post-run documentation. | I made the prediction without AI help. I gave ChatGPT my expectations and DEFER decision after I had formed them. The original committed prediction is preserved unchanged. |

### Actual AI challenge and disposition

On December 8 the Purdue API returned HTTP 400. The manual Purdue Studio route used `gemma4:26b-a4b` with the same two messages and preserved the actual response. The model concluded that available evidence was insufficient to establish full pre-funding of remaining FY2027 capital expenditures. It cited the $11.4 billion first-quarter customer prepayments and management’s statement that FY2027 capital spending would exceed FY2026.

I agreed with the finding and retaining Oracle on watch while tracking the existing paper positions. The saved reviewer note documents an AI-assisted check of Note 1 and MD&A: the disclosed prepayments do not establish that the same cash remained unrestricted and available for all remaining capital spending. Management also discusses future operating cash flow and financing arrangements. The conclusion is accepted with that qualification; the review does not establish full cash coverage, a funding shortfall, or a stock-price prediction. The source-card citations were validated by the application, and the model's response is retained in its original form. The reviewer check was AI-assisted, not represented as a wholly AI-free independent source audit.

The [filing-review receipt](../outputs/filing-review.json) preserves the exact prompt, raw response, parsed finding, review timestamp (2026-12-08T22:33:16.046221+00:00), and reviewer note. Its prompt digest is `1a25042ea903fcc2dca0afe85aa655e00e0163f695a9cbcbf00650bd4502bb71`. The [reviewed baseline](../outputs/reviewed-baseline.json) and both locked cases use this same receipt. The filing decision remains insufficient evidence, the issuer conclusion is held for review, and committee use remains DEFER. No live capital is authorized.

### Follow-up check against the annual and quarterly filings | December 10

The Purdue response correctly identified a missing input in its four source cards. Oracle had already published that input. OpenAI ChatGPT (Codex) checked the original filings after the locked experiment. The June 22 annual filing reports $55.663 billion of FY2026 cash capital expenditures. The September quarterly filing reports $28.499 billion spent in Q1 FY2027 and management’s expectation that FY2027 spending would exceed FY2026. If that expectation held, expected spending in the remaining three quarters would exceed $27.164 billion ($55.663 billion less $28.499 billion). [FY2026 10-K, cash flow statement](https://www.sec.gov/Archives/edgar/data/1341439/000119312526277521/orcl-20260531.htm) · [Q1 FY2027 10-Q, cash flow statement and MD&A](https://www.sec.gov/Archives/edgar/data/1341439/000119312526389274/orcl-20260831.htm)

Even if all $11.4 billion of the disclosed prepayments were available, those receipts alone would fall short of that conditional spending level. Other cash and funding sources could cover the difference. The public filings sharpen the spending comparison while leaving the amount of unrestricted cash earmarked for the remaining expenditures unresolved. This follow-up supports retaining the downside review. The original prompt, model reply, student disposition and locked run remain available as dated records.

## Locked Changed-Input Record | December 8, 2026

- Baseline commit: [a4330f6](https://github.com/edheeres05/FIN439_Capstone_Project/commit/a4330f6), the parent of the prediction commit; [reviewed numerical baseline](../outputs/reviewed-baseline.json).
- Prediction: [original committed JSON](https://github.com/edheeres05/FIN439_Capstone_Project/blob/4740a6ac30ca879c244adc748d4a7ed3d8f620f6/docs/locked-prediction.json), commit `4740a6ac30ca879c244adc748d4a7ed3d8f620f6`. Recorded December 8 at 18:24:55.8955840 EST. The prediction was pushed before the successful run, as observed in the local terminal. Its recorded time is the file-preparation time, not a claim about when I first formed my views.
- Run: December 8 at 18:39:03.779294 EST (23:39:03.779294 UTC). [Preserved result](../outputs/locked-result.json). Decision date remains December 7. The run used `python -X utf8 locked_run.py (git rev-parse HEAD)` in PowerShell. The earlier attempt failed at receipt comparison because of Windows default text encoding; a proposed source patch failed from shell quoting and changed nothing. Python UTF-8 mode resolved the failure. No financial inputs, source code, filing receipt, or prediction were modified between the prediction commit and successful execution. AI assisted with troubleshooting before the successful command; the runner itself is offline and does not call a generative model.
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

The downside valuation decreased $5.40 per share (10.70% relative to the before-case value). The minimum-volatility portfolio’s incremental modeled loss was about $1.35 per $10,000; the maximum-Sharpe and benchmark losses increased about $1.68 per $10,000. The result supports my original prediction that the measured portfolio impact would be small, because Oracle equity through VOO is only 0.144% or 0.180% of portfolio value. My predicted slight change in paper positions did not occur: the portfolio engine uses the same historical estimates and mandate in both cases. The integration multiplies the corporate shock by the fixed exposure; it does not feed the Oracle scenario into the optimizer or automatically offset it by buying another ETF. This is the explanation for the prediction discrepancy, not an adjustment to the original prediction.

Both candidates still pass the inherited constraints, sector review remains active, and the filing finding remains insufficient. The action is unchanged: continue tracking existing paper positions and review broad technology weakness before adding risk. No issues or funding failures were returned in either run. System use stays DEFER. The results cover the VOO common-equity channel only and do not establish realized returns or total Oracle exposure.

## Independent cold run and final freeze

The development machine launched the web server and received HTTP 200 for the dashboard, baseline recalculation and manual-review page. A missing credential produced a controlled error, and a local test response downloaded a structured receipt. The later actual Purdue API request failed with HTTP 400; the manual Purdue Studio response is recorded above. No successful authenticated API call is claimed. Visual browser rendering remains unverified on this machine because its Chromium executable is missing. Development tests belong to this capstone. Project 2’s family cold run belongs to the older project. The genuine filing-review receipt and locked experiment now exist. The videos, transcripts and final freeze remain pending.

### Separate-machine cold-run record — December 8, 2026

| Field | Reported evidence |
|---|---|
| Operator and device | I used my friend Michael’s Windows computer |
| Elapsed time | Approximately 19 minutes including troubleshooting |
| Setup | Fresh-download README setup; Python 3.12 prerequisite initially unavailable, `py` unrecognized, and the terminal initially in the wrong folder |
| Setup failures | Python installation reported exit code 5 / `0x80070005` (access denied); virtual environment setup could not proceed before Python was installed |
| Resolution | Python installed; correct project directory and environment setup used; no financial-model change was needed |
| Result | Application launched and displayed expected results, as I reported. No numerical discrepancy reported. |
| Evidence boundary | My reported separate-machine cold run; I operated the computer. No independent operator or separate reviewer sign-off is claimed. |

The setup failures show that the Python prerequisite and project-directory instructions matter for a clean Windows installation. The observed launch supports portability; it does not resolve the insufficient filing evidence or establish independent-operator reproduction. The system decision remains DEFER.

### Version 2 launch on Michael’s computer

On December 10 I clarified that my friend Michael independently followed the README and successfully launched version 2 on his Windows computer in 17 minutes. This corrects my previous description of the version 2 operator, not the separate December 8 run that I operated. The time is for launch; exact commit, Python version, first failure and a signed operator receipt were not supplied. Later on December 10 I confirmed that the subsequent revision was also run independently. The exact commit, operator, duration and separate run log for this additional run were not supplied. This is my reported independent-run evidence, distinct from the automated checks.

## Post-lock extension — Portfolio Risk Lens

**Purpose and ownership.** I approved developing a separate personalized risk simulator to operationalize my earlier distinction between issuer-specific concerns and broad technology weakness. OpenAI ChatGPT (GPT-6.2) implemented the extension, proposed illustrative defaults, wrote its tests and drafted this documentation. These defaults are illustrative proposals from ChatGPT, not limits I independently selected. The historical ETF optimizer, Oracle operating model, original committee gates, Purdue receipt, locked prediction and locked result are unchanged. This is a later development stage, not part of the precommitted experiment.

**Method.** For paper NAV A, Oracle common-equity exposure e (VOO target weight × verified Oracle-in-VOO fraction), and relative Oracle DCF case change q, the measured issuer impact is A × e × q. For ETF weights w and user-entered return percentages s, the alternative ETF stress return in percent is the sum of w × s and the dollar impact is A × sum(w × s)/100. No allocation is optimized or changed. The two scenarios are not summed; the ETF stress may already include Oracle. The user-defined threshold is compared to each scenario loss (at or above triggers review). The observed two-monitor rule separately triggers review; clearing the hypothetical threshold cannot cancel an observed warning. Source, financing or mandate failures withhold the simulator's scenario rows. The committee-use gate is passed through unchanged. Reverse stress divides the threshold percentage by measured issuer exposure as a fraction to find the required issuer decline in percentage units; a value above 100% is not reachable through this measured channel alone.

**Known-answer check.** Default assumptions: $10,000 NAV; 5% review threshold; VOO −5%, QQQ −10%, SOXX −15%, SCHD −3%, BIL 0%, BND 0%. For the max-Sharpe target, 50% × (−5%) + 15% × (−15%) + 10% × (−3%) = −5.05% or −$505. Min-vol has 40% VOO and the other shocked equity weights are zero: −2% or −$200. Benchmark stress is −2.5% or −$250. Compare these with the preserved Oracle-only baseline of −$2.28, −$1.82 and −$2.28 for benchmark, min-vol and max-Sharpe respectively. All figures are conditional hypothetical P/L, not market forecasts. The maximum measured Oracle-only loss is 0.144% or 0.180% for the two optimized targets. A default 5% threshold is unreachable through this channel alone. The ETF stress covers explicit whole-fund assumptions, not estimated tech betas, current sector weights or a historically calibrated joint shock.

**Evidence.** [Simulator output](../outputs/risk-simulator-example.json) records the default comparison and a tighter threshold case; [test log](../outputs/risk-simulator-test-results.txt) records the existing 11 and new six numerical tests plus HTTP checks. Test cases cover known-answer losses, scale invariance, exact threshold and warning behavior, zero and total loss, invalid inputs and withholding, and rendering. The HTTP checks exercise default/custom inputs and invalid input rejection. The December 8 separate-machine test preceded this extension; Michael's version 2 launch is documented above. I subsequently confirmed independent operation of the later revision, as recorded above; exact revision-level run details were not supplied. No successful Purdue API request, real-money trade or stress calibration is claimed.


## Forward-looking allocation challenge — December 9 extension

I retain the historical model and original locked test as a separate research baseline. The new paper decision rule addresses whether historical means will repeat. The central scenario substitutes the frozen November 23 Treasury reference (4.37%) for BIL's historical return and uses 4.37% as an explicitly illustrative BND return proxy, not a quoted BND yield. It reduces annual equity estimates by 2 pp and SOXX by a further 8 pp. The adverse scenario lowers the BIL and BND assumptions by 1 pp. All settings are adjustable. The 6% net floor plus 0.25 pp buffer must be met in both forward cases. Covariance, 5% BIL reserve, 15% volatility ceiling, 25% one-way turnover ceiling, trading cost and pre-trade benchmark remain fixed. The Treasury hurdle stays at 4.37% for comparison. These are proposed sensitivity assumptions, not validated forecasts; a change in interest rates is not modeled as a bond duration price shock.

| Candidate | Historical net | Forward central | Forward adverse | Buffer passes | Weights |
|---|---:|---:|---:|---|---|
| Benchmark | 6.68% | 7.49% | 6.99% | Yes | VOO 50%, BIL 10%, BND 40% |
| Minimum volatility | 6.28% | 6.81% | 6.21% | No | VOO 40%, BIL 35%, BND 25% |
| Maximum estimated Sharpe | 12.24% | 10.26% | 10.01% | Yes | VOO 50%, SOXX 15%, SCHD 10%, BIL 10%, BND 15% |
| Buffered minimum volatility | 6.19% | 6.90% | 6.30% | Yes | VOO 35%, QQQ 5%, BIL 30%, BND 30% |
| Buffered maximum adverse Sharpe | 12.24% | 10.26% | 10.01% | Yes | VOO 50%, SOXX 15%, SCHD 10%, BIL 10%, BND 15% |

The executed rule found **1,113** buffered grid allocations. **REVISE PAPER TARGETS: at least one historical target fails the forward buffer; compare the buffered candidates before new paper allocations.** The allocation recommendation is for paper research only; the original integrated system remains DEFER with zero live capital. Under the strict illustrative screen, if no candidate clears the buffer, new paper allocation is deferred rather than silently weakening the screen. The inherited stop gates override this comparison. See [actual executed comparison](../outputs/forward-policy-example.json), [code](../forward_policy.py) and [tests](../test_forward_policy.py).

**My decision after comparing the AI-proposed buffer (December 10).** I prefer retaining the original minimum-volatility paper portfolio. Both candidates are viable and very close, but I do not think increasing estimated volatility from 7.35% to 7.78% is worth the additional 0.09 percentage points of adverse-scenario estimated annual net return (6.21% to 6.30%). The original meets my 6% mandate; the 0.25 percentage-point buffer is an AI-proposed sensitivity, not a mandate amendment or trade authorization. I would reconsider if the original target fell below 6% or the alternative offered a materially better risk-return tradeoff. The existing model outputs remain unchanged, and committee use remains DEFER with zero live capital.

## Material AI prompts, dispositions and limitations

| Material prompt or task (verbatim user prompt where available) | AI system and output | Disposition and evidence |
|---|---|---|
| “continue my capstone project here” | ChatGPT helped continue setup and evidence integration. | I kept the preexisting financial code and the saved baseline. The locked result preserves the numerical check; the prediction was my own financial judgment, recorded with technical assistance. |
| “sounds good do it” (after discussing the personalized risk simulator) | ChatGPT proposed and implemented adjustable NAV, thresholds, ETF shocks and a reverse stress test. | I authorized the feature; the illustrative settings are not my independently selected thresholds. Formula checks and saved test output support the calculations. |
| “okay so make my capstone really really really good” (after Project 2 feedback) | ChatGPT built the forward-policy module and tests, edited documentation and prepared the cold-run collector. | The installer retains the separate historical baseline and validates the new optimizer. I have not claimed to personally author AI-generated code or review all drafted prose before actually doing so. |
| Exact cash-coverage system and user messages | Purdue GenAI Studio `gemma4:26b-a4b` | [Original prompt, reply and disposition](../outputs/filing-review.json). I accepted insufficient evidence with the qualification about unrestricted remaining cash. |
| [Common numerical validation prompt](gemini-prompt.txt) | [ChatGPT calculation](chatgpt-comparison.md); [Gemini response supplied December 10](gemini-response.md). | [AI-assisted comparison](gemini-comparison.md): 12/12 selected numerical checks agree; I agree with Gemini's conclusions and identified no material omissions. |

**Where AI struggled:** ChatGPT's initial PowerShell patch used incompatible quoting; the UTF-8 execution option corrected the problem without changing the locked code. The inherited estimates used backward-looking cash/bond returns; the forward comparison explicitly challenges them. The initial documents used third-person wording about my work and left incomplete submission checks; the revised first-person record separates completed facts from missing evidence. The original Purdue API returned HTTP 400, requiring the documented manual route. AI-generated prose and code still require my substantive review; tests establish specific behavior rather than proving investment merit.

**Data-use restriction:** The inherited PortfoliosLab return snapshot has no verified permission for public republication. The capstone repository is private. Grader access still needs verification. Check the applicable redistribution terms before making this snapshot public. The snapshot is current-vintage only; earlier publication vintages were not reconstructed. Making the repo private does not undo earlier exposure.

## December 10 submission review

I made my prediction before the run without AI help. I expected a lower Oracle valuation, a small portfolio impact, slight changes in ETF positions and a continued DEFER recommendation. After I supplied those judgments, ChatGPT formatted my answers as JSON and edited the wording. The original commit and later result preserve the sequence and the expectation about positions that turned out to be wrong.

The ChatGPT numerical answer and the Purdue Gemma filing response address different questions. On December 10 I supplied Gemini's response to the [shared prompt](gemini-prompt.txt), reported the model as Gemini Neon 3 (exact provider identifier not independently verified), agreed with its conclusions and identified no material omissions. ChatGPT documented the [response](gemini-response.md) and [compared it](gemini-comparison.md) with its earlier calculations. Twelve selected numerical checks agree at displayed precision. These simplified annual returns are validation fixtures, not the application's estimated returns or independent verification of the underlying sources.

On December 10, OpenAI ChatGPT (Codex, GPT-6) checked the rubric evidence, edited the memo and launch draft, and implemented source-date and dashboard checks. Its earlier interface allowed a failed Oracle case to display a forward target recommendation and reset forward assumptions when recalculating another panel. The revised dashboard withholds target recommendations on a failed integration check and carries selected assumptions across the three forms. Development tests exercise those cases. The filing-review panel now displays the original validated reply and recorded disposition. Invalid or missing review evidence withholds that display. [Latest automated run](../outputs/submission-check.txt).

### Additional AI-operated reproduction — December 10

[Reproduction summary](../outputs/ai-operated-reproduction.json): ChatGPT extracted the package and ran 27 unit tests, the corporate/investment baseline, the forward allocation model and a local HTTP check. All passed. This used preinstalled dependencies, and is not an independent human installation or a substitute for Michael's earlier launch. This documentation update does not alter the historical locked prediction or outputs.
