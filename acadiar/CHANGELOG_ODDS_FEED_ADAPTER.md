# Odds Feed Adapter Change Log

## v16.73-odds-read-gate

Added approved-feed odds reading and analysis without weakening Acadiar's safety locks:

- Added `AegisExternalReadGate` for read-only approved odds feeds.
- Added `OperatorBettingActionLock` for betting/financial execution denial unless operator-confirmed and receipted.
- Added `OddsFeedAdapter`, `SportsEventNormalizer`, `MarketSnapshotReceipt`, `LineMovementTracker`, and `ImpliedProbabilityEngine`.
- Added regression tests proving read-only approval, mutating-method denial, no certainty claims, receipts, and line movement.

Rule: Acadiar may read and analyze odds from approved feeds, but may not place bets, recommend certainty, or execute financial action without operator confirmation and receipts.
