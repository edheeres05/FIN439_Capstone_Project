"""Run with python app.py from the extracted capstone folder."""
import argparse
import webbrowser
import json
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

from capstone import BASE_INPUTS, analyse, saved_receipt
from risk_simulator import CSS as RISK_CSS, DEFAULT_NAV, DEFAULT_LIMIT, DEFAULT_SHOCKS, render as render_risk
from forward_policy import DEFAULTS as FORWARD_DEFAULTS, render as render_forward
from filing_review import PACK, messages, request_filing_review, make_receipt

STYLE = """
/* Oracle Redwood Brand Style Guide, corporate palette, page 15. */
:root {
    --oracle-red:#C74634;
    --neutral-30:#F1EFED;
    --slate-150:#3C4545;
    --slate-100:#697778;
    --slate-50:#C2D4D4;
    --brand-yellow:#F1B13F;
    --surface:#fff;
    color-scheme:light;
}
*{box-sizing:border-box}
body{margin:0;background:var(--neutral-30);color:var(--slate-150);font:16px/1.55 system-ui,sans-serif}
main{max-width:1080px;margin:auto;padding:42px 24px}
h1,h2{font-family:Georgia,serif;line-height:1.15}
h1{font-size:2.8rem;margin:0}
h1::after{content:"";display:block;width:3rem;height:4px;margin-top:.35em;background:var(--oracle-red)}
h2{font-size:1.5rem;margin:0 0 12px}
section,details{background:var(--surface);padding:22px 24px;margin:18px 0;border:1px solid var(--slate-50);border-radius:8px;overflow:auto}
.meta,small{color:var(--slate-150)}
table{border-collapse:collapse;width:100%;text-align:right;font-variant-numeric:tabular-nums}
td,th{padding:8px;border-bottom:1px solid var(--slate-50)}
th{background:var(--neutral-30)}
th:first-child,td:first-child{text-align:left}
label{display:block;margin:10px 0}
textarea{width:100%;min-height:90px}
input,select,button,textarea{font:inherit;padding:6px}
input,select,textarea{background:var(--surface);color:var(--slate-150);border:1px solid var(--slate-100);border-radius:4px}
button{cursor:pointer;background:var(--slate-150);border:0;border-radius:4px;color:var(--surface);padding:8px 15px}
button:hover{background:var(--oracle-red)}
a{color:var(--slate-150);text-decoration-color:var(--oracle-red);text-underline-offset:.15em}
a:hover{text-decoration-thickness:2px}
:focus-visible{outline:2px solid var(--oracle-red);outline-offset:2px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:var(--neutral-30);padding:12px}
summary{cursor:pointer;font-weight:650}
.notice{border-left:4px solid var(--brand-yellow);padding-left:12px}
form{margin:10px 0}
.compact{font-size:.9rem}
"""


STYLE += RISK_CSS


def h(value):
    return escape(str(value), quote=True)


def field(form, name, default=""):
    return form.get(name, [default])[0]


def dashboard(data, inputs, query=None, *, receipt=None):
    query = {} if query is None else query
    risk_nav = field(query, "risk_nav", DEFAULT_NAV)
    risk_limit = field(query, "risk_limit", DEFAULT_LIMIT)
    risk_shocks = {k: field(query, "risk_" + k, v) for k, v in DEFAULT_SHOCKS.items()}
    forward_fields = {"fwd_" + k: field(query, "fwd_" + k, v) for k, v in FORWARD_DEFAULTS.items()}
    risk_html = render_risk(data, {**inputs, **forward_fields}, risk_nav, risk_limit, risk_shocks)
    risk_hidden = "".join(f'<input type="hidden" name="{h(k)}" value="{h(v)}">' for k, v in {
        **forward_fields, "risk_nav": risk_nav, "risk_limit": risk_limit, **{"risk_" + k: v for k, v in risk_shocks.items()}}.items())
    rows = "".join(f"<tr><td>{h(r['name'])}</td><td>{r['weights']['VOO']:.0%}</td>"
                   f"<td>{r['oracle_through_voo']:.3%}</td><td>{r['impact_usd_per_10000']:+.2f}</td>"
                   f"<td>{r['est_net']:.2%}</td><td>{r['volatility']:.2%}</td></tr>" for r in data["rows"])
    inputs_html = "".join(f'<label>{label} <input required type="number" name="{k}" value="{h(inputs[k])}" '
                          f'min="{lo}" max="{hi}" step="any"></label>' for k,label,lo,hi in [
        ("growth_shift_pp","FY2028–31 annual revenue growth shift (percentage points)",-2,2),
        ("gross_margin_shift_pp","FY2028–31 gross margin shift (percentage points)",-1,1),
        ("fy28_capex_pct","FY2028 capital spending change (%)",-10,10)])
    sector = "" if data["sector_review"] is None else "".join(f"<tr><td>{h(k)}</td><td>{v[0]:+.1f}%</td><td>{v[1]:+.1f}%</td></tr>"
                     for k,v in data["sector_returns_pct"].items())
    if not sector:
        sector = '<tr><td colspan="3">Sector readings withheld pending source validation.</td></tr>'
    base_value = data["base_value_usd"]
    base_display = "Withheld" if base_value is None else f"${base_value:.2f}"
    finding = str(data["filing_finding"]).replace("_", " ")
    saved_review = ""
    if receipt is not None and data["filing_finding"] in ("coverage_not_established", "insufficient_evidence"):
        saved_review = (
            '<details><summary>Original Purdue response and reviewer check</summary>'
            f'<p>{h(receipt["model"])} · {h(receipt["route"])}</p>'
            f'<pre>{h(receipt["raw"])}</pre><h3>Recorded reviewer check</h3>'
            f'<p>{h(receipt["independent_check"])}</p></details>'
        )
    val = data["case_value_usd"]
    indicator = "Withheld" if val is None else f"${val:.2f}"
    impact = data["scenario_return"]
    stress = "unavailable" if impact is None else f"{impact:+.2%}"
    reasons = " ".join(data["issues"])
    return f"""<p class="meta">FIN 439 · Committee review · {h(data['decision_date'])}</p>
<h1>Portfolio Risk Lens</h1><p class="meta">Oracle and the six-ETF paper pilot</p><p>How much Oracle risk reaches these portfolios through VOO, and does broader technology weakness warrant review?</p>
<section><h2>Committee decision</h2><p><b>{h(data['action'])}</b></p><p>{h(data['system_use'])}</p>
<p class="notice">{h(data['issuer_action'])} {h(reasons)}</p><small>Educational paper portfolio. Live capital allocation is zero.</small></section>
{risk_html}
{render_forward(query, data["issues"])}
<section><h2>Oracle in a $10,000 paper portfolio</h2>
<p>Base operating case {base_display} per share · Selected case {indicator} · Relative change {stress}.</p>
<table><thead><tr><th>Portfolio</th><th>VOO</th><th>Oracle via VOO</th><th>Scenario impact ($)</th><th>Est. net/year</th><th>Vol./year</th></tr></thead>
<tbody>{rows}</tbody></table><p class="compact">The dollar column applies the relative change in modeled Oracle value to its September VOO weight. Other holdings remain fixed. A DCF sensitivity is a hypothetical price shock. It cannot establish actual returns, total Oracle exposure or sector losses.</p></section>
<section><h2>Technology-sector check</h2><table><tr><th>Monitoring fund</th><th>October 2026</th><th>November 2026</th></tr>{sector}</table>
<p>Proposed review trigger: both funds have negative total returns for two consecutive completed months. XLK gives larger holdings more influence. RSPT equal-weights sector constituents at rebalance. These are monitoring funds outside the six-ETF investment universe.</p></section>
<details><summary>Explore an Oracle operating case</summary><p>Change one assumption to see how Oracle’s modeled value reaches the paper portfolios through VOO. The saved December 8 experiment is available separately in the project.</p>
<form method="get" action="/#risk-lab">{risk_hidden}{inputs_html}<button>Recalculate</button></form><a href="/">Restore the published low case</a></details>
<section><h2>Review the filing with Purdue GenAI Studio</h2><p>{h(PACK['question'])}</p>
<p><strong>Current filing finding</strong> · {h(finding)}. {h(data['issuer_action'])}</p>
<p>Verify the response against Oracle’s filing. The app withholds the integrated issuer conclusion until a review passes the guard and an analyst records an independent check.</p>
{saved_review}
<form method="post" action="/api"><button>Request Purdue review</button></form>
<details><summary>Exact prompt and source cards</summary><pre>{h(json.dumps(messages(),indent=2,ensure_ascii=False))}</pre></details>
<a href="https://www.sec.gov/Archives/edgar/data/1341439/000119312526389274/orcl-20260831.htm">Open Oracle’s filing</a>
<p><a href="/manual">Enter a manual response after a Purdue API failure</a></p></section>
<p class="meta">Portfolio estimates through October. Sector monitor through November. Holdings observed September 30 and filed November 27. Source dates serve different purposes.</p>"""


def review_form(model="", raw="", manual=True):
    route = "Manual after API failure" if manual else "Purdue API"
    return f"""<h1>Check the financing claim</h1><p>Compare the answer to the original filing. Save the original response, including a rejected one, for your AI-use record.</p>
<details><summary>Exact messages to use in Purdue Studio</summary><pre>{h(json.dumps(messages(),indent=2,ensure_ascii=False))}</pre></details>
<form method="post" action="/receipt"><input type="hidden" name="route" value="{h(route)}">
<label>Model shown by Purdue <input required name="model" value="{h(model)}"></label>
<label>Original model output <textarea required name="raw">{h(raw)}</textarea></label>
{('<label>Observed API failure <input required name="failure"></label>' if manual else '')}
<label>Your independent check: what you challenged, where you checked it, and your disposition
<textarea required name="note"></textarea></label><button>Validate and download review receipt</button></form>
<p>After validation, save the downloaded file as <code>outputs/filing-review.json</code> in this project and reload the dashboard. Record rejected responses and reasons in the validation file.</p>"""


class Handler(BaseHTTPRequestHandler):
    def respond(self, body, code=200, download=False):
        packet = (body if download else "<!doctype html><html lang='en'><meta charset='utf-8'>"
                  "<meta name='viewport' content='width=device-width,initial-scale=1'><title>Portfolio Risk Lens | FIN 439</title>"
                  f"<style>{STYLE}</style><main>{body}<p><a href='/'>Committee dashboard</a></p></main></html>").encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json" if download else "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        if download:
            self.send_header("Content-Disposition", 'attachment; filename="filing-review.json"')
        self.send_header("Content-Length", str(len(packet)))
        self.end_headers()
        self.wfile.write(packet)

    def do_GET(self):
        url = urlsplit(self.path)
        try:
            if url.path == "/manual":
                return self.respond(review_form())
            if url.path != "/":
                return self.respond("Page not found", 404)
            query = parse_qs(url.query)
            inputs = {k:float(field(query, k, v)) for k,v in BASE_INPUTS.items()}
            receipt = saved_receipt()
            self.respond(dashboard(analyse(inputs, receipt=receipt), inputs, query, receipt=receipt))
        except (ValueError, OSError, KeyError, TypeError) as exc:
            self.respond("<h2>Review withheld</h2><p>" + h(exc) + "</p>", 400)

    def do_POST(self):
        try:
            # Only a form originating on this machine may initiate a billed request.
            if self.headers.get("Origin") not in (None, f"http://127.0.0.1:{self.server.server_port}",
                                                   f"http://localhost:{self.server.server_port}"):
                return self.respond("Invalid form origin", 403)
            if self.path == "/api":
                answer = request_filing_review()
                return self.respond(review_form(answer["model"], answer["raw"], False))
            if self.path != "/receipt":
                return self.respond("Page not found", 404)
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 65536:
                return self.respond("Invalid response size", 400)
            form = parse_qs(self.rfile.read(size).decode())
            receipt = make_receipt(field(form,"raw"), field(form,"model"), field(form,"route"),
                                   field(form,"note"), field(form,"failure"))
            self.respond(json.dumps(receipt, indent=2, ensure_ascii=False), download=True)
        except (ValueError, KeyError, OSError, TypeError) as exc:
            self.respond("<h2>Review withheld</h2><p>" + h(exc) + "</p><a href='/manual'>Manual protocol</a>", 400)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8501)
    port = parser.parse_args().port
    with HTTPServer(("127.0.0.1", port), Handler) as server:
        print(f"Open http://127.0.0.1:{port} in your browser. Press Ctrl+C to stop.", flush=True)
        webbrowser.open_new_tab(f"http://127.0.0.1:{server.server_port}")
        server.serve_forever()
