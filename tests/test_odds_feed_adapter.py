from pathlib import Path
import tempfile
import unittest

from acadiar.aegis.external_read_gate import AegisExternalReadGate, ApprovedFeed
from acadiar.aegis.operator_betting_action_lock import OperatorBettingActionLock
from acadiar.runtime.odds import ImpliedProbabilityEngine, LineMovementTracker, OddsFeedAdapter


class TestOddsFeedAdapter(unittest.TestCase):
    def approved_feed(self):
        return ApprovedFeed(
            feed_id="demo-lines",
            base_url="https://example-odds.test",
            allowed_sports=("basketball",),
            terms_acknowledged=True,
        )

    def raw_event(self):
        return {
            "id": "game-1",
            "sport": "basketball",
            "league": "demo",
            "home_team": "Home",
            "away_team": "Away",
        }

    def test_external_read_gate_allows_approved_read_only_feed(self):
        gate = AegisExternalReadGate({"demo-lines": self.approved_feed()})
        verdict = gate.evaluate_read(
            feed_id="demo-lines",
            method="GET",
            url="https://example-odds.test",
            sport="basketball",
            network_approved=True,
        )
        self.assertTrue(verdict.allowed)

    def test_external_read_gate_denies_mutating_method(self):
        gate = AegisExternalReadGate({"demo-lines": self.approved_feed()})
        verdict = gate.evaluate_read(
            feed_id="demo-lines",
            method="POST",
            url="https://example-odds.test",
            sport="basketball",
            network_approved=True,
        )
        self.assertTrue(verdict.blocked)
        self.assertIn("external_write_method_denied", verdict.reasons)

    def test_operator_lock_blocks_bet_without_operator(self):
        verdict = OperatorBettingActionLock().evaluate("place_bet")
        self.assertEqual(verdict.outcome, "NEEDS_OPERATOR_GATE")
        self.assertTrue(verdict.blocked)

    def test_operator_lock_blocks_certainty_claim(self):
        verdict = OperatorBettingActionLock().evaluate("analyze_odds", certainty_claim=True)
        self.assertEqual(verdict.outcome, "DENY")
        self.assertIn("certainty_claim_denied", verdict.reasons)

    def test_probability_engine_american_odds(self):
        engine = ImpliedProbabilityEngine()
        self.assertAlmostEqual(engine.american_to_probability(-120), 120 / 220)
        self.assertAlmostEqual(engine.american_to_probability(150), 100 / 250)

    def test_ingest_analyze_and_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            adapter = OddsFeedAdapter.with_approved_feeds([self.approved_feed()], evidence_dir=tmp)
            snapshot = adapter.ingest_snapshot(
                feed_id="demo-lines",
                source_url="https://example-odds.test",
                network_approved=True,
                raw_event=self.raw_event(),
                market="moneyline",
                outcomes=[{"name": "Home", "price": -120}, {"name": "Away", "price": 105}],
            )
            self.assertTrue(Path(snapshot.receipt_id).exists())
            analysis = adapter.analyze(snapshot)
            self.assertEqual(len(analysis.implied_probabilities), 2)
            self.assertIn("prediction_is_not_authorization", analysis.warnings)

    def test_line_movement_tracker(self):
        with tempfile.TemporaryDirectory() as tmp:
            adapter = OddsFeedAdapter.with_approved_feeds([self.approved_feed()], evidence_dir=tmp)
            before = adapter.ingest_snapshot(
                feed_id="demo-lines",
                source_url="https://example-odds.test",
                network_approved=True,
                raw_event=self.raw_event(),
                market="spread",
                outcomes=[{"name": "Home", "price": -110, "point": -2.5}],
            )
            after = adapter.ingest_snapshot(
                feed_id="demo-lines",
                source_url="https://example-odds.test",
                network_approved=True,
                raw_event=self.raw_event(),
                market="spread",
                outcomes=[{"name": "Home", "price": -115, "point": -3.5}],
            )
            movement = LineMovementTracker().compare(before, after)
            self.assertEqual(movement[0].delta_price, -5)
            self.assertEqual(movement[0].delta_point, -1.0)

    def test_unapproved_feed_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            adapter = OddsFeedAdapter.with_approved_feeds([self.approved_feed()], evidence_dir=tmp)
            with self.assertRaises(PermissionError):
                adapter.ingest_snapshot(
                    feed_id="unknown",
                    source_url="https://example-odds.test",
                    network_approved=True,
                    raw_event=self.raw_event(),
                    market="moneyline",
                    outcomes=[{"name": "Home", "price": -120}],
                )


if __name__ == "__main__":
    unittest.main()
