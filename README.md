I used OpenAI ChatGPT (Codex) to adapt and test my prior models, check calculations, and draft and edit the text. Purdue GenAI Studio (`gemma4:26b-a4b`) reviewed the financing claim. I used Gemini to cross-check numerical validation fixtures. I own the analysis and the decision. I made my locked prediction myself, without AI help.

This project is for education and is not investment advice.

# Portfolio Risk Lens | FIN 439 capstone

**December 7, 2026 research snapshot. Supporting evidence updated December 10.** The committee oversees two paper portfolios for a college student or young adult with a flexible five-year goal. Continue tracking the existing ETF positions. Bring new technology risk to the committee because both sector monitors weakened. The current working decision is **DEFER** use of the integrated report because the Purdue review found insufficient evidence of full pre-funding and independent-operator reproduction of the final revision has not been demonstrated. The committee is asked to authorize paper monitoring only. Its mandate targets at least 6% estimated annual net return, holds at least 5% in BIL, caps estimated annual volatility at 15% and rolling one-way turnover at 25%, and pauses new risk at a 15% drawdown. The forward comparison tests a separate 6.25% hurdle.

**Research boundary.** Under the [capstone instructions](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/projects/capstone-integrated-financial-analysis-system.md), Editions A and B stay with the student. My starting rule was to review broader technology weakness before changing diversified ETF exposure. The dated holding translated Oracle's modeled downside into just $2.28 per $10,000 for the higher-Sharpe target. Both sector monitors weakened for two months, which sent proposed additions to committee review. The December 8 [prediction and result](docs/validation-and-ai-use.md#locked-changed-input-record--december-8-2026) separately document what I expected and what happened.

## Run locally

Start with Python 3.12 and a terminal in this folder. On Windows, extract the whole ZIP, open the extracted FIN439_Capstone folder in File Explorer, type powershell into its address bar and press Enter.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
~~~

On macOS or Linux:

~~~bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
~~~

Open **http://127.0.0.1:8501**. The forward-looking allocation challenge appears below the risk simulator. Stop with Ctrl+C. If the port is in use, add `--port 8502` and visit port 8502. Dependency installation needs internet. Baseline, examples and tests run locally with no API credential. The app reads the included dated snapshots.

The first screen shows two committee questions, the three paper targets, issuer stress and sector evidence. The published low operating case is the default. Expand “Explore an Oracle operating case” for ordinary analysis. The completed locked experiment is preserved separately. Restore the baseline using the link in that panel.

## Reproduce the visible output

Using the same Python executable as above, run `python -X utf8 capstone.py` and `python -X utf8 -m unittest -v`. On Windows substitute `.\.venv\Scripts\python.exe` for `python`. Compare against [the reviewed baseline](outputs/reviewed-baseline.json) and [current verification log](outputs/submission-check.txt). The published low case returns −$1.82 and −$2.28 per $10,000 through VOO for minimum volatility and maximum estimated Sharpe, respectively. Both sector monitors were down in both completed months. The [actual filing-review receipt](outputs/filing-review.json) records the manual Purdue Studio response after an HTTP 400 API failure. Its finding is `insufficient_evidence`; the system remains DEFER. Use the [reviewed baseline](outputs/reviewed-baseline.json) for comparison and the [locked result](outputs/locked-result.json) for the completed sensitivity. A fresh Windows cold run on Michael’s computer on December 8 took about 19 minutes including Python installation troubleshooting. I operated the computer and reported the expected application output. Michael independently followed the README and got version 2 running in 17 minutes, as I clarified December 10. The subsequent revision has automated verification but no independent human launch record. See the validation record.

## Reuse and data flow

| Component | Original work and capstone change |
|---|---|
| Oracle operating model | [Project 1](https://github.com/edheeres05/Project1/tree/914ffe8a853d7190011d0c24091aa58bf6672f84/ORCL_Project1). The six modules in corporate/ are the earlier forecast, financing audit, FCFF discounting and equity bridge. Call run_case twice. Compare like-dated model values. The October market quote is excluded from the signal. |
| Constrained ETF engine | [Project 2](https://github.com/edheeres05/Project2_FIN439/tree/c042b2db243793ee7602a17718c38658fc869132). Reuse investment/engine.py and its two hashed inputs. Compare min-vol and max-estimated-Sharpe with the original 50/40/10 VOO/BND/BIL benchmark. Both use the same return, reserve, risk, turnover and stop rules. |
| Integration | capstone.py computes percentage change in Oracle value. Multiply by the SEC holding fraction and each candidate’s VOO weight to obtain portfolio stress. issuer_weight validates identity, units, filing availability and the reported percentage. sector_warning checks two separate benchmarks for broader weakness. Numeric estimates are isolated from any model prose. |
| AI and interface | filing_review.py, **request_filing_review()**, interprets a qualitative cash-coverage claim. validate_response() checks evidence; review_status() verifies the saved response and drives the filing decision and eligibility for supervised use. app.py serves the local interface. The exact prompt, verbatim returned answer, model and independent check travel together in the downloaded receipt. |

See [sources, tests, limitations and AI record](docs/validation-and-ai-use.md), [committee memo](docs/decision-memo.md), [launch draft](docs/launch-post.md), and [submission manifest](docs/submission-manifest.md).

## Operate the Purdue component

Use the account’s actual model ID from the Purdue model list. Configure GENAI_API_KEY and GENAI_MODEL as local environment variables before starting the app. The .env.example lists variable names. The app reads the process environment. It does not load a .env file. In PowerShell, the following prompts avoid putting the key into command history.

~~~powershell
$secureKey = Read-Host "Purdue key" -AsSecureString
$env:GENAI_API_KEY = [System.Net.NetworkCredential]::new('', $secureKey).Password
$env:GENAI_MODEL = Read-Host "Purdue model ID"
.\.venv\Scripts\python.exe app.py
~~~

Expand **Original Purdue response and reviewer check** to inspect the saved model reply and its disposition offline. To request a new review, select **Request Purdue review**. Check cited passages against Oracle’s original filing and enter your own disposition. Download the receipt to outputs/filing-review.json, then reload. A missing receipt or insufficient finding withholds committee use. If the request actually fails, follow the manual panel and document the failure. Use the same two messages in Purdue Studio, paste the original response, record the displayed model and complete the same checks. Preserve any rejected response and your correction. The app never places trades. [Purdue API instructions](https://docs.rcac.purdue.edu/services/genai/api/).

## Reproduce the December 8 locked experiment

The completed record pairs [the original prediction](docs/locked-prediction.json) with [the observed result](outputs/locked-result.json). It used the published downside case, changed FY2028–31 revenue growth from −1 to −2 percentage points and retained all other inputs. Oracle’s modeled value fell from $50.42 to $45.02. The portfolio weights held steady. I expected slight changes to the ETF positions. The validation record explains why the weights stayed fixed.

For historical replication only, start from a separate clean checkout of [the prediction commit](https://github.com/edheeres05/FIN439_Capstone_Project/commit/4740a6ac30ca879c244adc748d4a7ed3d8f620f6), install its requirements, and run `python -X utf8 locked_run.py 4740a6ac30ca879c244adc748d4a7ed3d8f620f6`. This works at the original commit before the result existed. Normal use of this app requires only the launch command above.

## Scope

This system measures Oracle common equity in VOO. Debt exposure in BND, holdings elsewhere, indirect customer or supplier effects and correlated repricing remain unmeasured. XLK and RSPT are monitors; the investable universe remains VOO, QQQ, SOXX, SCHD, BIL and BND. Cash-flow models and historical ETF estimates cannot establish future results. Recheck exposure, filings, sector returns and ETF statistics for any later decision. Data attribution and reuse limits are recorded in the validation file and the original Project 2 provenance record.

## Portfolio Risk Lens — personalized decision simulator (post-lock extension)

The personalized simulator compares two **separate** hypothetical scenarios at the existing ETF target weights: (1) the selected Oracle valuation change applied only to measured Oracle common equity through VOO and (2) an illustrative simultaneous ETF-level stress. Enter a paper account value in USD, a loss threshold for review, and separate hypothetical returns for VOO, QQQ, SOXX, SCHD, BIL and BND. Recalculate to compare signed losses, threshold flags, a common-scale chart, ETF contributions and the Oracle decline necessary to reach the threshold. The default $10,000 account, 5% review threshold and ETF returns of −5%, −10%, −15%, −3%, 0% and 0% respectively are illustrative UI assumptions, not forecasts, calibrated shocks, or my stated personal limits. ETF stress is not a measured technology-sector look-through. Do not add the scenarios, and do not interpret a review flag as an order to trade. The original 15% annual volatility ceiling, 15% drawdown pause, existing decision gates and DEFER verdict are unchanged.

**Demonstration:** default Oracle-only losses for minimum volatility and maximum estimated Sharpe are $1.82 and $2.28 per $10,000. The separate illustrative ETF stress gives $200 and $505 losses respectively; the latter meets the 5% threshold. Both still carry the observed two-monitor technology warning. Increasing account value to $20,000 doubles dollar impacts, not percentage impacts. Set the threshold to 0.02% to see the isolated Oracle stress trigger review for the 50%-VOO target but not the 40%-VOO target. The reverse stress identifies when even a total loss of measured Oracle equity cannot reach a user's threshold.

See [executed simulator example](outputs/risk-simulator-example.json), [extension test log](outputs/risk-simulator-test-results.txt), [implementation](risk_simulator.py) and [tests](test_risk_simulator.py). Run `python -X utf8 -m unittest -v test_capstone test_risk_simulator` to repeat the numerical tests. The original locked experiment remains reproducible at its existing commit; this later feature does not change its prediction or outcomes. My December 8 Windows cold run preceded this extension and is not evidence that an independent operator verified the new feature.

If Windows does not recognize `py`, install Python 3.12 from https://www.python.org/downloads/ and enable the PATH option. Open a new terminal, verify `python --version` reports 3.12, then create the environment with `python -m venv .venv` and continue with the install and launch commands above.

## Forward allocation and reproduction

I use a separate forward-return comparison with cash/bond proxies, equity haircuts and a binding safety buffer. It reoptimizes the grid under the forward assumptions rather than merely showing a stress. Read [the method and actual results](docs/validation-and-ai-use.md#forward-looking-allocation-challenge--december-9-extension) and [output](outputs/forward-policy-example.json). Run `python -X utf8 -m unittest -v test_capstone test_risk_simulator test_forward_policy` for all numerical tests. See [cold-run collector](cold_run.py) for recording exact revision, Python/packages, setup and automated evidence. The earlier separate-machine run did not test these later features.

## Student decision after the forward challenge — December 10

I prefer retaining the original minimum-volatility paper portfolio. Both candidates are viable and very close, but I do not think increasing estimated volatility from 7.35% to 7.78% is worth the additional 0.09 percentage points of adverse-scenario estimated annual net return (6.21% to 6.30%). The original meets my 6% mandate; the 0.25 percentage-point buffer is an AI-proposed sensitivity, not a mandate amendment or trade authorization. The strict screen still identifies alternatives for comparison; my committee action is to continue existing paper monitoring and DEFER integrated decision use. See [decision memo](docs/decision-memo.md), [Gemini comparison](docs/gemini-comparison.md), and [AI-operated reproduction](outputs/ai-operated-reproduction.json).
