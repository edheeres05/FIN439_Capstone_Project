"""Forward-looking paper allocation challenge, separate from the locked historical run."""
import math
import numpy as np
from investment import engine as e

# Illustrative, adjustable research assumptions, not market quotes or forecasts.
DEFAULTS = dict(cash_pct=4.37, bond_pct=4.37, equity_cut_pp=2., soxx_extra_cut_pp=8., rate_band_pp=1., buffer_pp=.25)

def evaluate(cash_pct=4.37,bond_pct=4.37,equity_cut_pp=2.,soxx_extra_cut_pp=8.,rate_band_pp=1.,buffer_pp=.25, *, base=None):
    raw=[cash_pct,bond_pct,equity_cut_pp,soxx_extra_cut_pp,rate_band_pp,buffer_pp]
    if any(not math.isfinite(float(x)) for x in raw): raise ValueError('Finite inputs required')
    cash,bond,cut,extra,band,buffer=map(float,raw)
    if not (0<=cash<=15 and -10<=bond<=15 and 0<=cut<=20 and 0<=extra<=30 and 0<=band<=5 and 0<=buffer<=5): raise ValueError('Forward assumptions outside allowed bounds')
    base=e.review(decision_date='2026-12-07') if base is None else base
    hist,cov=e.estimates(); central=hist.copy(); central[:4]-=cut/100; central[2]-=extra/100; central[4:]=[cash/100,bond/100]
    lower=central.copy(); lower[4:]-=band/100
    # Low cash/bond returns are adverse for expected return, not a bond price/duration shock.
    cases={'Historical':hist,'Forward central':central,'Forward adverse rates':lower}
    grid=e.grid(); current=e.BENCH; cost=10.; floor=.06; reserve=.05; vol_cap=.15; turn_cap=.25
    arrays={k:e.metrics(grid,mu,cov,current,cost) for k,mu in cases.items()}
    vol=arrays['Historical'][2]; turn=arrays['Historical'][3]
    historical_net=arrays['Historical'][1]; center_net=arrays['Forward central'][1]; adverse_net=arrays['Forward adverse rates'][1]
    worst=np.minimum(center_net,adverse_net)
    feasible=(grid[:,4]>=reserve-e.EPS)&(vol<=vol_cap+e.EPS)&(turn<=turn_cap+e.EPS)&(vol>e.EPS)&(worst>=floor+buffer/100-e.EPS)
    ids=np.flatnonzero(feasible)
    robust_sharpe=(worst-e.RISK_FREE)/np.maximum(vol,e.EPS)
    choices={}
    if ids.size:
        m=ids[np.lexsort((ids,turn[ids],-worst[ids],vol[ids]))[0]]
        s=ids[np.lexsort((ids,turn[ids],vol[ids],-robust_sharpe[ids]))[0]]
        choices={'Buffered minimum volatility':grid[m],'Buffered maximum adverse Sharpe':grid[s]}
    def row(name,w):
        stats={k:e.metrics(w,mu,cov,current,cost) for k,mu in cases.items()}
        nets={k:float(v[1][0]) for k,v in stats.items()}; v=float(stats['Historical'][2][0]); t=float(stats['Historical'][3][0]); low=min(nets['Forward central'],nets['Forward adverse rates']); margin=low-floor
        passed=bool(margin>=buffer/100-e.EPS and v<=vol_cap+e.EPS and t<=turn_cap+e.EPS and w[4]>=reserve-e.EPS and v>e.EPS)
        return dict(name=name,weights=dict(zip(e.TICKERS,map(float,w))),net_returns=nets,volatility=v,turnover=t,adverse_sharpe=(low-e.RISK_FREE)/v if v>e.EPS else None,margin_to_6pct=margin,passes_buffered_mandate=passed)
    rows=[row(x['portfolio'],np.array([x['weights'][t] for t in e.TICKERS])) for x in base['rows'] if x['portfolio'] in ('Benchmark',*e.OPTIMIZERS)]
    rows += [row(k,w) for k,w in choices.items()]
    # Paper candidate selection only; stop gates in the inherited book remain controlling.
    if base['stop_reasons']: action='STOP: inherited mandate or data gate failed; no new paper risk.'
    elif not choices: action='DEFER NEW PAPER ALLOCATION: no grid candidate clears the forward buffer; review assumptions or mandate, do not relax silently.'
    elif any(not r['passes_buffered_mandate'] for r in rows if r['name'] in e.OPTIMIZERS): action='REVISE PAPER TARGETS: at least one historical target fails the forward buffer; compare the buffered candidates before new paper allocations.'
    else: action='RETAIN FOR PAPER COMPARISON: both historical targets clear the forward buffer; compare alternative weights before any new paper allocation.'
    return dict(assumptions=dict(zip(DEFAULTS,map(float,raw))),asset_returns={k:dict(zip(e.TICKERS,map(float,v))) for k,v in cases.items()},target=floor,required_buffer=buffer/100,risk_free=e.RISK_FREE,feasible_count=int(ids.size),rows=rows,action=action,live_allocation=0,limitations='BIL central uses frozen Nov 23 Treasury proxy (not fund yield); BND central is an illustrative equal-rate proxy (not observed BND yield); rate band and equity cuts are assumptions; covariance remains historical. No duration shock or forecast, no trade, no change to original locked analysis.')

FIELD_LABELS = {
    "cash_pct": ("Assumed annual BIL return (%)", 0, 15),
    "bond_pct": ("Assumed annual BND return (%)", -10, 15),
    "equity_cut_pp": ("Reduction in annual equity returns (pp)", 0, 20),
    "soxx_extra_cut_pp": ("Additional SOXX reduction (pp)", 0, 30),
    "rate_band_pp": ("Adverse reduction in BIL and BND returns (pp)", 0, 5),
    "buffer_pp": ("Required margin above 6% (pp)", 0, 5),
}


def render(query, blocking_issues=()):
    from html import escape
    def h(x):return escape(str(x),quote=True)
    if blocking_issues:
        return ('<section id="forward-policy"><h2>Forward-looking allocation challenge</h2>'
                '<p class="notice">Paper target comparison withheld until the failed input or mandate '
                'is resolved.</p></section>')
    vals={k:float(query.get('fwd_'+k,[v])[0]) for k,v in DEFAULTS.items()}
    r=evaluate(**vals)
    fields = ''.join(
        f'<label>{h(label)}<input required type="number" step="any" min="{lo}" max="{hi}" '
        f'name="fwd_{k}" value="{vals[k]:g}"></label>'
        for k, (label, lo, hi) in FIELD_LABELS.items()
    )
    hidden=''.join(f'<input type="hidden" name="{h(k)}" value="{h(v[0])}">' for k,v in query.items() if not k.startswith('fwd_') and v)
    def pct(v):return f'{v:.2%}'
    rows=''.join('<tr><td>'+h(x['name'])+'</td>'+''.join('<td>'+pct(x['net_returns'][k])+'</td>' for k in ('Historical','Forward central','Forward adverse rates'))+f'<td>{pct(x["margin_to_6pct"])}</td><td>{pct(x["volatility"])}</td><td>{pct(x["turnover"])}</td><td>{"PASS" if x["passes_buffered_mandate"] else "FAIL"}</td></tr>' for x in r['rows'])
    weights=''.join('<tr><td>'+h(x['name'])+'</td>'+''.join('<td>'+pct(x['weights'][k])+'</td>' for k in e.TICKERS)+'</tr>' for x in r['rows'])
    return f'''<section id="forward-policy"><h2>Forward-looking allocation challenge</h2><p>Can historical targets meet a 6% net return floor with an additional safety margin if returns disappoint? This separate paper scenario reoptimizes the six-ETF grid, not the locked experiment.</p><form method="get" action="/#forward-policy">{hidden}<div class="risk-grid">{fields}</div><button>Recalculate buffered targets</button></form><p class="notice"><b>{h(r['action'])}</b> {r['feasible_count']:,} buffered allocations. Live allocation remains zero; the original system-use gate is unchanged.</p><table><tr><th>Portfolio</th><th>Historical net</th><th>Forward net</th><th>Adverse net</th><th>Margin vs 6%</th><th>Volatility</th><th>Turnover</th><th>Buffer</th></tr>{rows}</table><h3>Allocation comparison</h3><table><tr><th>Portfolio</th>{''.join('<th>'+k+'</th>' for k in e.TICKERS)}</tr>{weights}</table><p class="compact">{h(r['limitations'])} The Treasury hurdle stays at 4.37% for consistent Sharpe comparison; the lower-rate scenario changes expected cash and bond returns only. All rates and cuts are percentages or percentage points as labeled.</p></section>'''
