"""Run with python app.py from the extracted capstone folder."""
import argparse
import webbrowser
import json
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

from capstone import BASE_INPUTS, analyse, saved_receipt
from filing_review import PACK, messages, request_filing_review, make_receipt

STYLE = """
*{box-sizing:border-box}body{margin:0;background:#f4f4ef;color:#182a27;font:16px/1.55 system-ui,sans-serif}
main{max-width:1080px;margin:auto;padding:42px 24px}h1,h2{font-family:Georgia,serif;line-height:1.15}
h1{font-size:2.8rem;margin:0}h2{font-size:1.5rem;margin:0 0 12px}section,details{background:white;padding:22px 24px;margin:18px 0;border:1px solid #cbd2c9;border-radius:8px;overflow:auto}
.meta,small{color:#52645c}table{border-collapse:collapse;width:100%;text-align:right;font-variant-numeric:tabular-nums}
td,th{padding:8px;border-bottom:1px solid #dce1dc}th:first-child,td:first-child{text-align:left}
label{display:block;margin:10px 0}textarea{width:100%;min-height:90px}input,select,button,textarea{font:inherit;padding:6px}
button{cursor:pointer;background:#185644;border:0;border-radius:4px;color:white;padding:8px 15px}a{color:#185644}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f2f4f1;padding:12px}summary{cursor:pointer;font-weight:650}
.notice{border-left:4px solid #af702d;padding-left:12px}form{margin:10px 0}.compact{font-size:.9rem}
"""


def h(value):
    return escape(str(value), quote=True)


def field(form, name, default=""):
    return form.get(name, [default])[0]


def dashboard(data, inputs):
    rows = "".join(f"<tr><td>{h(r['name'])}</td><td>{r['weights']['VOO']:.0%}</td>"
                   f"<td>{r['oracle_through_voo']:.3%}</td><td>{r['impact_usd_per_10000']:+.2f}</td>"
                   f"<td>{r['est_net']:.2%}</td><td>{r['volatility']:.2%}</td></tr>" for r in data["rows"])
    inputs_html = "".join(f'<label>{label} <input required type="number" name="{k}" value="{h(inputs[k])}" '
                          f'min="{lo}" max="{hi}" step="any"></label>' for k,label,lo,hi in [
        ("growth_shift_pp","FY2028–31 annual revenue growth shift (percentage points)",-2,2),
        ("gross_margin_shift_pp","FY2028–31 gross margin shift (percentage points)",-1,1),
        ("fy28_capex_pct","FY2028 capital spending change (%)",-10,10)])
    sector = "".join(f"<tr><td>{h(k)}</td><td>{v[0]:+.1f}%</td><td>{v[1]:+.1f}%</td></tr>"
                     for k,v in data["sector_returns_pct"].items())
    val = data["case_value_usd"]
    indicator = "Withheld" if val is None else f"${val:.2f}"
    impact = data["scenario_return"]
    stress = "unavailable" if impact is None else f"{impact:+.2%}"
    reasons = " ".join(data["issues"])
    return f"""<p class="meta">FIN 439 · Committee review · {h(data['decision_date'])}</p>
<h1>Oracle and the ETF pilot</h1><p>How much Oracle risk reaches these portfolios through VOO, and does broader technology weakness warrant review?</p>
<section><h2>Committee decision</h2><p><b>{h(data['action'])}</b></p><p>{h(data['system_use'])}</p>
<p class="notice">{h(data['issuer_action'])} {h(reasons)}</p><small>Educational paper portfolio. Live capital allocation is zero.</small></section>
<section><h2>Oracle in a $10,000 paper portfolio</h2>
<p>Base operating case ${data['base_value_usd']:.2f} per share · Selected case {indicator} · Relative change {stress}.</p>
<table><thead><tr><th>Portfolio</th><th>VOO</th><th>Oracle via VOO</th><th>Scenario impact ($)</th><th>Est. net/year</th><th>Vol./year</th></tr></thead>
<tbody>{rows}</tbody></table><p class="compact">The dollar column applies the relative change in modeled Oracle value to its September VOO weight. Other holdings remain fixed. A DCF sensitivity is a hypothetical price shock. It cannot establish actual returns, total Oracle exposure or sector losses.</p></section>
<section><h2>Technology-sector check</h2><table><tr><th>Monitoring fund</th><th>October 2026</th><th>November 2026</th></tr>{sector}</table>
<p>Proposed review trigger: both funds have negative total returns for two consecutive completed months. XLK gives larger holdings more influence. RSPT equal-weights sector constituents at rebalance. These are monitoring funds outside the six-ETF investment universe.</p></section>
<details><summary>Explore an Oracle operating case</summary><p>For ordinary sensitivity analysis. Reserve a separate unrun change for the student’s locked experiment.</p>
<form method="get" action="/">{inputs_html}<button>Recalculate</button></form><a href="/">Restore the published low case</a></details>
<section><h2>Review the filing with Purdue GenAI Studio</h2><p>{h(PACK['question'])}</p>
<p>Verify the response against Oracle’s filing. The app withholds the integrated issuer conclusion until a review passes the guard and an analyst records an independent check.</p>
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
                  "<meta name='viewport' content='width=device-width,initial-scale=1'><title>Oracle and the ETF pilot</title>"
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
            self.respond(dashboard(analyse(inputs, receipt=saved_receipt()), inputs))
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
