"""Separate, hypothetical paper-portfolio stress and review layer; no trades or forecasts."""
import math
from html import escape

ASSETS = ("VOO", "QQQ", "SOXX", "SCHD", "BIL", "BND")
DEFAULT_SHOCKS = dict(zip(ASSETS, (-5., -10., -15., -3., 0., 0.)))
DEFAULT_NAV = 10000.
DEFAULT_LIMIT = 5.


def _number(value, low, high, label):
    try:
        value = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{label} must be numeric.") from None
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"{label} must be between {low:g} and {high:g}.")
    return value


def simulate(data, nav=DEFAULT_NAV, limit_pct=DEFAULT_LIMIT, shocks=None):
    """Use the existing portfolio targets; apply two standalone scenarios, never add them."""
    nav = _number(nav, 1, 1e9, "Paper portfolio value ($)")
    limit_pct = _number(limit_pct, 0.001, 100, "Review threshold (%)")
    shocks = DEFAULT_SHOCKS if shocks is None else shocks
    if set(shocks) != set(ASSETS):
        raise ValueError("Enter one hypothetical return for each of the six ETFs.")
    shocks = {k: _number(shocks[k], -100, 0, k + " shock (%)") for k in ASSETS}
    result = {"nav_usd": nav, "review_threshold_pct": limit_pct,
              "review_threshold_usd": nav * limit_pct / 100,
              "hypothetical_etf_returns_pct": shocks,
              "decision_date": data["decision_date"], "system_use": data["system_use"],
              "observed_sector_warning": data["sector_review"], "rows": [],
              "status": "available"}
    if data["issues"] or not data["rows"] or data["scenario_return"] is None or data["sector_review"] is None:
        result["status"] = "withheld: resolve the underlying source/model or mandate failure"
        return result
    oracle_return = _number(data["scenario_return"], -1, 1e6, "Modeled Oracle relative return")
    for row in data["rows"]:
        if set(row["weights"]) != set(ASSETS):
            raise ValueError("Portfolio weights must match the six-ETF universe.")
        weights = {k: _number(row["weights"][k], 0, 1, k + " weight") for k in ASSETS}
        if not math.isclose(sum(weights.values()), 1., rel_tol=0, abs_tol=1e-8):
            raise ValueError("Portfolio weights must sum to 100%.")
        exposure = _number(row["oracle_through_voo"], 0, weights["VOO"], "Oracle exposure")
        oracle_pct = 100 * exposure * oracle_return
        contributions = {k: weights[k] * shocks[k] for k in ASSETS}
        sector_pct = sum(contributions.values())
        issuer_hit = -oracle_pct >= limit_pct - 1e-10
        sector_hit = -sector_pct >= limit_pct - 1e-10
        reasons = []
        if issuer_hit:
            reasons.append("issuer loss threshold met")
        if sector_hit:
            reasons.append("ETF stress loss threshold met")
        if data["sector_review"]:
            reasons.append("observed two-monitor warning")
        action = ("REVIEW: " + "; ".join(reasons)) if reasons else "MONITOR: neither stress breaches the threshold; observed sector warning is clear"
        result["rows"].append({"name": row["name"], "oracle_exposure_usd": nav * exposure,
            "oracle_impact_pct": oracle_pct, "oracle_impact_usd": nav * oracle_pct / 100,
            "etf_stress_pct": sector_pct, "etf_stress_usd": nav * sector_pct / 100,
            "etf_contributions_pct": contributions,
            "max_oracle_only_loss_pct": 100 * exposure,
            "oracle_drop_needed_pct": limit_pct / exposure if exposure else None,
            "issuer_threshold_met": issuer_hit, "etf_threshold_met": sector_hit,
            "paper_review": action})
    return result


def h(x):
    return escape(str(x), quote=True)


def money(x):
    return f"${x:,.2f}" if x >= 0 else f"−${-x:,.2f}"


CSS = """
.risk-lab{border-top:5px solid var(--slate-150)}.risk-lab .eyebrow{font-size:.76rem;letter-spacing:.12em;text-transform:uppercase;font-weight:700;color:var(--slate-150)}
.risk-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px 18px}.risk-grid label{margin:3px 0;font-size:.88rem;color:var(--slate-150)}.risk-grid input{display:block;width:100%;margin-top:4px;border:1px solid var(--slate-100);border-radius:5px;color:var(--slate-150)}
.risk-summary{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin:18px 0}.risk-tile{background:var(--neutral-30);border:1px solid var(--slate-50);border-radius:6px;padding:12px}.risk-tile b{display:block;font-size:1.35rem}.risk-tile small{display:block}
.risk-chart{margin:12px 0 22px}.risk-chart .chartline{display:grid;grid-template-columns:105px minmax(55px,1fr) 105px;gap:8px;align-items:center;margin:6px 0;font-size:.86rem}.risk-track{height:12px;position:relative;background:var(--neutral-30);border-radius:3px}.risk-bar{height:12px;display:block;border-radius:3px;background:var(--oracle-red)}.risk-bar.sector{background:var(--slate-100)}.risk-tick{position:absolute;top:-3px;bottom:-3px;background:var(--surface);border-left:2px dashed var(--slate-150)}.risk-chart .chartline span:last-child{text-align:right;font-variant-numeric:tabular-nums}.risk-lab td{vertical-align:top}.risk-lab .decision{text-align:left;min-width:210px;font-size:.88rem}.risk-lab details{padding:12px;border-radius:5px}.risk-lab h3{font-size:1rem;margin:18px 0 4px}.risk-lab .chartline .risk-track{min-width:0}
"""


def render(data, inputs, nav=DEFAULT_NAV, limit_pct=DEFAULT_LIMIT, shocks=None):
    result = simulate(data, nav, limit_pct, shocks)
    nav, limit_pct = result["nav_usd"], result["review_threshold_pct"]
    shocks = result["hypothetical_etf_returns_pct"]
    hidden = "".join(f'<input type="hidden" name="{h(k)}" value="{h(v)}">' for k, v in inputs.items())
    fields = "".join(f'<label>{k} return (%)<input type="number" required name="risk_{k}" min="-100" max="0" step="any" value="{h(v)}"></label>' for k,v in shocks.items())
    form = f'''<form method="get" action="/#risk-lab">{hidden}
<div class="risk-grid"><label>Paper portfolio value ($)<input type="number" name="risk_nav" min="1" max="1000000000" step="any" required value="{nav:g}"></label>
<label>Loss threshold for review (%)<input type="number" name="risk_limit" min="0.001" max="100" step="any" required value="{limit_pct:g}"></label></div>
<p class="compact">ETF shock assumptions (illustrative defaults, not forecasts or observed returns):</p><div class="risk-grid">{fields}</div>
<p><button>Compare risk scenarios</button> &nbsp; <a href="?{'&amp;'.join(f'{h(k)}={h(v)}' for k,v in inputs.items())}#risk-lab">Reset risk inputs</a></p></form>'''
    cards = f'''<div class="risk-summary"><div class="risk-tile"><small>Paper account</small><b>{money(nav)}</b></div><div class="risk-tile"><small>Loss that triggers review</small><b>{money(result['review_threshold_usd'])}</b><small>{limit_pct:g}% of account</small></div><div class="risk-tile"><small>Observed sector warning</small><b>{'ACTIVE' if result['observed_sector_warning'] is True else 'CLEAR' if result['observed_sector_warning'] is False else 'UNAVAILABLE'}</b><small>Separate from hypothetical stress</small></div></div>'''
    rows = result["rows"]
    if not rows:
        body = f'<p class="notice">{h(result["status"])}</p>'
    else:
        scale = max(limit_pct, 0.001, *[abs(r[key]) for r in rows for key in ("oracle_impact_pct", "etf_stress_pct")])
        tick = min(100, limit_pct / scale * 100)
        def bar(label, value, cls):
            width = abs(value) / scale * 100
            return (f'<div class="chartline"><span>{label}</span><div class="risk-track" aria-hidden="true">'
                    f'<span class="risk-bar {cls}" style="width:{width:.6f}%"></span><i class="risk-tick" style="left:{tick:.6f}%"></i></div><span>{value:+.3f}%</span></div>')
        charts = "".join(f'<h3>{h(r["name"])}</h3>' + bar("Oracle only",r["oracle_impact_pct"],"") + bar("ETF stress",r["etf_stress_pct"],"sector") for r in rows)
        table = "".join(f'<tr><td>{h(r["name"])}</td><td>{money(r["oracle_exposure_usd"])}</td><td>{money(r["oracle_impact_usd"])}</td><td>{money(r["etf_stress_usd"])}</td><td class="decision">{h(r["paper_review"])}</td></tr>' for r in rows)
        def needed(r):
            x = r["oracle_drop_needed_pct"]
            return "Not reachable" if x is None or x > 100 + 1e-8 else f"{min(x,100):.3f}% drop"
        limits = "".join(f'<tr><td>{h(r["name"])}</td><td>{r["max_oracle_only_loss_pct"]:.3f}%</td><td>{needed(r)}</td></tr>' for r in rows)
        contrib = "".join(f'<tr><td>{h(r["name"])}</td>' + "".join(f'<td>{r["etf_contributions_pct"][k]:+.2f}</td>' for k in ASSETS) + f'<td>{r["etf_stress_pct"]:+.2f}</td></tr>' for r in rows)
        body = f'''<div class="risk-chart"><h3>Scenario impacts · common magnitude scale</h3><p class="compact">Bar lengths show absolute impact; signed labels distinguish gains and losses. Dashed marker = your loss threshold. Scale maximum: {scale:.3f}%.</p>{charts}</div>
<table><thead><tr><th>Paper portfolio</th><th>Oracle via VOO</th><th>Oracle-only P/L</th><th>ETF stress P/L</th><th>Review decision</th></tr></thead><tbody>{table}</tbody></table>
<h3>Could Oracle alone trigger your review?</h3><p class="compact">Even if Oracle lost its entire modeled common-equity value, only its measured exposure through VOO would be lost. This calculation excludes other Oracle holdings and spillovers.</p>
<table><thead><tr><th>Paper portfolio</th><th>Maximum measured Oracle-only loss</th><th>Oracle decline needed</th></tr></thead><tbody>{limits}</tbody></table>
<details><summary>Inspect ETF stress contributions (percentage points)</summary><table><thead><tr><th>Portfolio</th>{''.join(f'<th>{k}</th>' for k in ASSETS)}<th>Total</th></tr></thead><tbody>{contrib}</tbody></table><p class="compact">Contribution = target ETF weight × hypothetical ETF return. The total assumes fixed weights, simultaneous shocks, no trading or offsetting gains.</p></details>'''
    return f'''<section class="risk-lab" id="risk-lab"><p class="eyebrow">Personalized decision simulator · paper only</p><h2>When does a company problem become a portfolio problem?</h2>
<p>Compare an isolated Oracle shock with a broader ETF stress. Set your own account value, tolerance and hypothetical returns. The scenarios are separate alternatives and must not be added together.</p>{form}{cards}{body}
<p class="notice"><b>Committee-use guard:</b> {h(result['system_use'])} A review flag is not a trade instruction. Your chosen loss threshold is not the inherited 15% realized-drawdown pause or the 15% annual volatility ceiling; neither original constraint changes.</p></section>'''
