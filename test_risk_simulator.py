import copy
import json
import unittest
from pathlib import Path
from risk_simulator import DEFAULT_SHOCKS, simulate, render


class RiskSimulatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((Path(__file__).resolve().parent / 'outputs' / 'locked-result.json').read_text(encoding='utf-8'))['before']

    def test_default_known_answer(self):
        rows = simulate(self.data)['rows']
        for r, oracle, sector in zip(rows, (-2.28, -1.82, -2.28), (-250, -200, -505)):
            self.assertAlmostEqual(r['oracle_impact_usd'], oracle, places=2)
            self.assertAlmostEqual(r['etf_stress_usd'], sector, places=8)
        self.assertEqual([r['etf_threshold_met'] for r in rows], [False, False, True])

    def test_scaling_and_original_unchanged(self):
        old = copy.deepcopy(self.data)
        a, b = simulate(self.data), simulate(self.data, 20000)
        for x,y in zip(a['rows'],b['rows']):
            self.assertAlmostEqual(2*x['oracle_impact_usd'],y['oracle_impact_usd'])
            self.assertAlmostEqual(2*x['etf_stress_usd'],y['etf_stress_usd'])
            self.assertEqual(x['paper_review'],y['paper_review'])
        self.assertEqual(self.data,old)

    def test_threshold_boundary_and_clear_warning(self):
        data = copy.deepcopy(self.data)
        data['sector_review'] = False
        below = simulate(data, limit_pct=5.051)['rows'][2]
        equal = simulate(data, limit_pct=5.05)['rows'][2]
        self.assertTrue(below['paper_review'].startswith('MONITOR'))
        self.assertTrue(equal['etf_threshold_met'])
        self.assertTrue(equal['paper_review'].startswith('REVIEW'))
        self.assertTrue(simulate(self.data, limit_pct=100)['rows'][0]['paper_review'].startswith('REVIEW'))

    def test_zero_and_total_loss(self):
        zeros = {k:0 for k in DEFAULT_SHOCKS}
        result = simulate(self.data, shocks=zeros)
        self.assertTrue(all(r['etf_stress_pct']==0 for r in result['rows']))
        data = copy.deepcopy(self.data)
        data['scenario_return'] = -1
        for r in simulate(data)['rows']:
            self.assertAlmostEqual(-r['oracle_impact_pct'],r['max_oracle_only_loss_pct'])
        for r in simulate(self.data, shocks={k:-100 for k in DEFAULT_SHOCKS})['rows']:
            self.assertAlmostEqual(r['etf_stress_pct'],-100)

    def test_invalid_inputs_and_failed_gate(self):
        for nav,limit,shocks in [(float('nan'),5,None),(10000,0,None),(10000,5,{'VOO':-5}), (10000,5,{**DEFAULT_SHOCKS,'VOO':-101})]:
            with self.assertRaises(ValueError):
                simulate(self.data,nav,limit,shocks)
        data = copy.deepcopy(self.data)
        data['issues'] = ['test gate failure']
        self.assertEqual(simulate(data)['rows'],[])
        self.assertIn('withheld',simulate(data)['status'])

    def test_render_and_scope(self):
        html = render(self.data,self.data['case_inputs'])
        for phrase in ('risk_nav','risk_SOXX','DEFER','Not reachable','must not be added','−$505.00'):
            self.assertIn(phrase,html)
        self.assertEqual(html.count('class="risk-tick"'),6)


if __name__ == '__main__':
    unittest.main()
