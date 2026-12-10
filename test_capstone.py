import json
import unittest
from datetime import date, timedelta
from unittest.mock import patch
from capstone import REVIEW_DATE, analyse, issuer_weight, sector_warning, source_file
from filing_review import PACK, make_receipt, review_status, validate_response


def test_reply(finding="coverage_not_established"):
    # Deliberate fixture for code tests. Never evidence of an actual model interaction.
    return json.dumps({"finding": finding, "citations": [
        {"id": k, "quote": PACK["cards"][k]} for k in ("PREPAY", "CAPEX")],
        "reasoning": "Past collections and spending do not establish full future spending coverage."})


class InterfaceTests(unittest.TestCase):
    def test_known_at_boundary(self):
        card = source_file("voo.json")
        filed = date.fromisoformat(card["filed"])
        with self.assertRaisesRegex(ValueError, "available"):
            issuer_weight(card, (filed-timedelta(days=1)).isoformat())
        for d in (filed, filed+timedelta(days=1)):
            self.assertAlmostEqual(issuer_weight(card, d.isoformat()), 0.003598716042063825)

    def test_sector_snapshot_must_include_the_completed_month(self):
        card = source_file("sector.json")
        for captured, expected in [("2026-11-29", False), ("2026-11-30", True),
                                   ("2026-12-01", True)]:
            with self.subTest(captured=captured):
                card["captured"] = captured
                if expected:
                    self.assertTrue(sector_warning(card, REVIEW_DATE))
                else:
                    with self.assertRaisesRegex(ValueError, "closed"):
                        sector_warning(card, REVIEW_DATE)

    def test_forward_fields_survive_recalculation_in_other_panels(self):
        from app import dashboard
        from capstone import BASE_INPUTS
        page = dashboard(analyse(), BASE_INPUTS, {"fwd_buffer_pp": ["0.75"]})
        # Both forms that edit other inputs carry the selected buffer as hidden state.
        self.assertEqual(page.count('type="hidden" name="fwd_buffer_pp" value="0.75"'), 2)
        self.assertIn('fwd_buffer_pp=0.75', page)

    def test_cross_component_failure_withholds_forward_decision_on_dashboard(self):
        from app import dashboard
        from capstone import BASE_INPUTS
        data = analyse(holding={**source_file("voo.json"), "issuer":"MSFT"})
        page = dashboard(data, BASE_INPUTS)
        self.assertIn("target comparison withheld", page)
        self.assertNotIn("REVISE PAPER TARGETS", page)
        self.assertNotIn("RETAIN FOR PAPER COMPARISON", page)

    def test_wrong_issuer_blocks_even_when_etfs_pass(self):
        card = source_file("voo.json")
        card["issuer"] = "MSFT"
        data = analyse(holding=card)
        self.assertEqual(data["book_status"], "PILOT: paper trading only")
        self.assertIn("DEFER", data["system_use"])
        self.assertTrue(data["action"].startswith("Hold"))
        self.assertTrue(data["issues"])
        self.assertIsNone(data["scenario_return"])
        self.assertEqual(data["rows"], [])

    def test_same_filing_two_presentations(self):
        card = source_file("voo.json")
        self.assertLess(abs(100*issuer_weight(card, REVIEW_DATE)-card["form_reported_percent"]), 0.00002)
        card["position"] *= 1000
        with self.assertRaises(ValueError):
            issuer_weight(card, REVIEW_DATE)

    def test_two_month_rule_and_zero_boundary(self):
        for value, expected in [(-0.1, True), (0., False), (0.1, False)]:
            card = source_file("sector.json")
            card["returns"]["RSPT"][1] = value
            self.assertEqual(sector_warning(card, REVIEW_DATE), expected)

    def test_sector_confirmation_and_scope(self):
        card = source_file("sector.json")
        with self.assertRaisesRegex(ValueError, "available"):
            sector_warning(card, "2026-12-06")
        data = analyse(sector=card)
        self.assertTrue(data["sector_review"])
        self.assertIn("before adding", data["action"])
        card["returns"]["RSPT"][1] = 0
        ordinary = analyse(sector=card)
        self.assertIn("Continue both", ordinary["action"])
        self.assertEqual(ordinary["rows"], data["rows"])

    def test_bad_corporate_output_withholds_loss(self):
        with patch("capstone.run_case", side_effect=[
                {"status": "PASS", "indicative_per_share": 60},
                {"status": "INVALID", "failure": "Funding floor failed"}]):
            data = analyse()
        self.assertEqual(data["funding_failure"], "Funding floor failed")
        self.assertEqual(data["rows"], [])
        self.assertTrue(data["issues"])

    def test_benchmark_hand_calculation_and_mandate(self):
        data = analyse()
        by_name = {r["name"]:r for r in data["rows"]}
        self.assertEqual(data["portfolio_grid_feasible"], 1082)
        for name, expected in [("Minimum volatility", -1.82), ("Maximum estimated Sharpe", -2.28)]:
            row = by_name[name]
            self.assertAlmostEqual(row["impact_usd_per_10000"], expected, places=2)
            self.assertAlmostEqual(sum(row["weights"].values()), 1)
            self.assertGreaterEqual(row["est_net"], 0.06)
            self.assertLessEqual(row["volatility"], 0.15)
            self.assertAlmostEqual(row["turnover"], 0.25)

    def test_ai_absence_and_validated_routing(self):
        self.assertTrue(analyse()["system_use"].startswith("DEFER"))
        for label, release in [("insufficient_evidence",False), ("coverage_not_established",True)]:
            record = make_receipt(test_reply(label), "TEST FIXTURE", "Purdue API", "Test harness only")
            self.assertEqual(review_status(record), label)
            result = analyse(receipt=record)
            self.assertTrue(result["system_use"].startswith("DEFER"))
            self.assertEqual(result["issuer_action"].startswith("Release"), release)
        record["messages"][0]["content"] += "modified"
        with self.assertRaisesRegex(ValueError, "different"):
            review_status(record)

    def test_dashboard_exposes_only_an_accepted_receipt(self):
        from app import dashboard
        from capstone import BASE_INPUTS, saved_receipt
        receipt = saved_receipt()
        page = dashboard(analyse(receipt=receipt), BASE_INPUTS, receipt=receipt)
        self.assertIn("Original Purdue response and reviewer check", page)
        self.assertIn(receipt["model"], page)
        for bad in ([], {**receipt, "independent_check": None}, {**receipt, "model": 42}):
            data = analyse(receipt=bad)
            self.assertEqual(data["filing_finding"], "unavailable")
            self.assertTrue(data["issues"])
            self.assertNotIn("Original Purdue response and reviewer check",
                             dashboard(data, BASE_INPUTS, receipt=bad))

    def test_fabricated_quote_and_unsupported_funding_claim(self):
        parsed = json.loads(test_reply())
        parsed["citations"][0]["quote"] = "the missing cash was received"
        with self.assertRaisesRegex(ValueError, "match"):
            validate_response(json.dumps(parsed))
        with self.assertRaisesRegex(ValueError, "pre-funding"):
            validate_response(test_reply("coverage_established"))

    def test_requires_cash_and_spending_citations(self):
        parsed = json.loads(test_reply())
        parsed["citations"][0] = {"id":"RPO", "quote":PACK["cards"]["RPO"]}
        with self.assertRaisesRegex(ValueError, "receipts and spending"):
            validate_response(json.dumps(parsed))

    def test_mandate_stop_overrides_sector_monitor(self):
        data = analyse(decision_date="2026-12-15")
        self.assertTrue(data["action"].startswith("Hold"))
        self.assertTrue(any("45 days" in x for x in data["issues"]))


if __name__ == "__main__":
    unittest.main()
