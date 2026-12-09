I used OpenAI ChatGPT (Codex) to help retrieve sources, integrate and test my two prior projects, and draft the documentation. I also used Purdue GenAI Studio (`gemma4:26b-a4b`) for filing interpretation and ChatGPT for technical documentation, including recording my own pre-run answers in JSON, and documenting the completed test. The financial predictions and DEFER decision were my own. See the validation record for the specific AI uses.

This is for education, not investment advice.

# Oracle and the ETF pilot | FIN 439 capstone

**December 7, 2026 research snapshot; evidence updated December 8.** The committee oversees two paper portfolios for a college student or young adult with a flexible five-year goal. Continue tracking the existing ETF positions. Bring new technology risk to the committee because both sector monitors weakened. The current working decision is **DEFER** use of the integrated report because the Purdue review found insufficient evidence of full pre-funding and independent-operator reproduction has not been demonstrated. The precommitted experiment has now been executed and preserved. No live capital is authorized.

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

Open **http://127.0.0.1:8501**. Stop with Ctrl+C. If the port is in use, add `--port 8502` and visit port 8502. Dependency installation needs internet. Baseline, examples and tests run locally with no API credential. The app reads the included dated snapshots.

The first screen shows two committee questions, the three paper targets, issuer stress and sector evidence. The published low operating case is the default. Expand “Explore an Oracle operating case” for ordinary analysis. Reserve a fresh input choice for the later AI-off experiment. Restore the baseline using the link in that panel.

## Reproduce the visible output

Using the same Python executable as above, run `python capstone.py` and `python -m unittest -v test_capstone`. On Windows substitute `.\.venv\Scripts\python.exe` for `python`. Compare against [the saved baseline](outputs/baseline.json) and [test log](outputs/test-results.txt). The published low case returns −$1.82 and −$2.28 per $10,000 through VOO for minimum volatility and maximum estimated Sharpe, respectively. Both sector monitors were down in both completed months. The [actual filing-review receipt](outputs/filing-review.json) records the manual Purdue Studio response after an HTTP 400 API failure. Its finding is `insufficient_evidence`; the system remains DEFER. Use the [reviewed baseline](outputs/reviewed-baseline.json) for comparison and the [locked result](outputs/locked-result.json) for the completed sensitivity. A fresh Windows cold run on Michael’s computer on December 8 took about 19 minutes including Python installation troubleshooting. Ethan operated the computer and reported the expected application output. This establishes separate-machine reproducibility, not an independent operator test. See the validation record.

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

Select **Request Purdue review**. Check cited passages against Oracle’s original filing and enter your own disposition. Download the receipt to outputs/filing-review.json, then reload. A missing receipt or insufficient finding withholds committee use. If the request actually fails, follow the manual panel and document the failure. Use the same two messages in Purdue Studio, paste the original response, record the displayed model and complete the same checks. Preserve any rejected response and your correction. The app never places trades. [Purdue API instructions](https://docs.rcac.purdue.edu/services/genai/api/).

## Run the new locked experiment with AI off

After GitHub posting is authorized, capture the reviewed baseline and prepare your prediction **before looking at the changed result**. With AI off, create docs/locked-prediction.json. Supply keys `written_at` (ISO time with offset), `input`, `old`, `new`, `units`, `fixed`, `expected_corporate`, `expected_portfolio`, `expected_action`, `expected_system` and `reason`. Write your own words. Numeric inputs and units are shown below. Neither a new value nor a prediction is supplied here.

| Input | Baseline | Units | Supported domain |
|---|---:|---|---|
| growth_shift_pp | −1.0 | percentage points | −2 to +2 |
| gross_margin_shift_pp | −0.5 | percentage points | −1 to +1 |
| fy28_capex_pct | 0 | percent of baseline FY2028 capex | −10 to +10 |

Freeze the app, data, filing receipt and prediction in GitHub. Verify the prediction file opens at that exact commit. Use a clean checkout of that commit. With AI off run `python -X utf8 locked_run.py FULL_PREDICTION_SHA`. The UTF-8 flag is needed on Windows to decode the committed review consistently. The runner reads the committed prediction, runs both cases offline and writes outputs/locked-result.json once. Add it in a **later** commit and reconcile actual versus expected in the validation record. A local commit by itself does not demonstrate GitHub publication before the run. The completed experiment used [prediction commit 4740a6a](https://github.com/edheeres05/FIN439_Capstone_Project/commit/4740a6ac30ca879c244adc748d4a7ed3d8f620f6). To replicate, use a separate checkout at that commit with dependencies installed and no existing `outputs/locked-result.json`; never overwrite the preserved result. The original run initially failed at the filing-receipt comparison on Windows; UTF-8 mode resolved it without changing any tracked code or inputs.

## Scope

This system measures Oracle common equity in VOO. Debt exposure in BND, holdings elsewhere, indirect customer or supplier effects and correlated repricing remain unmeasured. XLK and RSPT are monitors; the investable universe remains VOO, QQQ, SOXX, SCHD, BIL and BND. Cash-flow models and historical ETF estimates cannot establish future results. Recheck exposure, filings, sector returns and ETF statistics for any later decision. Data attribution and reuse limits are recorded in the validation file and the original Project 2 provenance record.
