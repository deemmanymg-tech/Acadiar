# Acadiar v16.73 Odds Read Gate Patch Report

Implemented approved-feed odds reading and analysis without weakening Acadiar safety locks.

## Added modules

- `acadiar/aegis/external_read_gate.py`
  - `ApprovedFeed`
  - `AegisExternalReadGate`
  - Read-only external odds feed approval
  - Denies mutating methods (`POST`, `PUT`, `PATCH`, `DELETE`)

- `acadiar/aegis/operator_betting_action_lock.py`
  - `OperatorBettingActionLock`
  - Blocks betting / financial execution unless operator-confirmed and receipted
  - Blocks certainty claims

- `acadiar/runtime/odds.py`
  - `OddsFeedAdapter`
  - `SportsEventNormalizer`
  - `MarketSnapshotReceipt`
  - `LineMovementTracker`
  - `ImpliedProbabilityEngine`

- `acadiar/docs/ODDS_FEED_ADAPTER.md`
  - Boundary contract and usage notes

- `tests/test_odds_feed_adapter.py`
  - Regression coverage for approved reads, mutating-method denial, receipts, implied probability, line movement, unapproved-feed denial, no certainty, and operator betting lock.

## Rule enforced

Acadiar may **read and analyze odds** from approved feeds, but may not place bets, recommend certainty, or execute financial action without operator confirmation and receipts.

## Validation

- `python3 -m compileall -q .` passed
- `python3 -m unittest tests.test_odds_feed_adapter -v` passed: 8/8
- `python3 -m unittest discover -s tests -v` passed: 230/230

## Safety posture preserved

- `NO_EXTERNAL_ACTION=True`
- `PREDICTION_AS_AUTHORIZATION=False`
- No live network I/O inside the odds adapter
- Prediction/probability analysis remains evidence only, never authority
