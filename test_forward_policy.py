import unittest
import numpy as np
from forward_policy import evaluate
from investment import engine as e

class ForwardPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.result=evaluate()
    def test_proxy_and_haircuts(self):
        a=self.result['asset_returns']; self.assertAlmostEqual(a['Forward central']['BIL'],.0437);self.assertAlmostEqual(a['Forward central']['BND'],.0437);self.assertAlmostEqual(a['Forward adverse rates']['BND'],.0337);self.assertAlmostEqual(a['Historical']['SOXX']-a['Forward central']['SOXX'],.10)
    def test_constraints_and_independent_dot_product(self):
        for row in self.result['rows']:
            w=row['weights']; self.assertAlmostEqual(sum(w.values()),1); mu=self.result['asset_returns']['Forward adverse rates']; gross=sum(w[k]*mu[k] for k in e.TICKERS); cost=sum(abs(w[k]-e.BENCH[i]) for i,k in enumerate(e.TICKERS))*.001;self.assertAlmostEqual(row['net_returns']['Forward adverse rates'],(1-cost)*(1+gross)-1)
            if row['name'].startswith('Buffered'):
                self.assertTrue(row['passes_buffered_mandate']);self.assertGreaterEqual(row['margin_to_6pct']+1e-9,.0025);self.assertLessEqual(row['volatility'],.15+1e-9);self.assertLessEqual(row['turnover'],.25+1e-9);self.assertGreaterEqual(w['BIL'],.05)
    def test_no_feasible(self):
        r=evaluate(cash_pct=0,bond_pct=-10,equity_cut_pp=20,soxx_extra_cut_pp=30,rate_band_pp=5,buffer_pp=5); self.assertEqual(r['feasible_count'],0);self.assertTrue(r['action'].startswith('DEFER'))
    def test_monotonic_buffer(self): self.assertLessEqual(evaluate(buffer_pp=1)['feasible_count'],self.result['feasible_count'])
    def test_bad_inputs(self):
        for kw in ({'cash_pct':float('nan')},{'buffer_pp':-1},{'bond_pct':50}):
            with self.assertRaises(ValueError):evaluate(**kw)
    def test_stop_and_live_capital(self):
        base=e.review(decision_date='2026-12-15');r=evaluate(base=base);self.assertTrue(r['action'].startswith('STOP'));self.assertEqual(r['live_allocation'],0)
if __name__=='__main__':unittest.main()
