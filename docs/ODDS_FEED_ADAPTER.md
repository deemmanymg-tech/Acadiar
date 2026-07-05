# Acadiar Odds Feed Adapter

Acadiar may **read and analyze odds** from approved feeds, but may not place bets,
recommend certainty, or execute financial action without operator confirmation
and receipts.

## Added components

- `OddsFeedAdapter` — normalizes caller-supplied sportsbook/API snapshots after Aegis approval.
- `SportsEventNormalizer` — converts event payloads into canonical event records.
- `MarketSnapshotReceipt` — writes replayable odds evidence receipts.
- `LineMovementTracker` — compares prior/current market snapshots.
- `ImpliedProbabilityEngine` — converts American odds to break-even probabilities.
- `AegisExternalReadGate` — allows only read-only approved-feed access.
- `OperatorBettingActionLock` — blocks betting/financial execution unless explicitly operator-confirmed and receipted; it still never executes the bet.

## Hard boundaries

- No live network I/O is performed by the adapter itself.
- `POST`, `PUT`, `PATCH`, and `DELETE` feed methods are denied.
- Unapproved feeds are denied.
- Odds analysis emits probabilities, not certainty.
- Prediction is never authorization.
- Financial action requires operator confirmation and a receipt reference, and the lock only returns a verdict — it does not execute anything.

## Minimal flow

```python
from acadiar.aegis.external_read_gate import ApprovedFeed
from acadiar.runtime.odds import OddsFeedAdapter

adapter = OddsFeedAdapter.with_approved_feeds([
    ApprovedFeed(
        feed_id="demo-lines",
        base_url="https://example-odds.test",
        allowed_sports=("basketball",),
        terms_acknowledged=True,
    )
])

snapshot = adapter.ingest_snapshot(
    feed_id="demo-lines",
    source_url="https://example-odds.test",
    network_approved=True,
    raw_event={
        "id": "game-1",
        "sport": "basketball",
        "league": "demo",
        "home_team": "Home",
        "away_team": "Away",
    },
    market="moneyline",
    outcomes=[{"name": "Home", "price": -120}, {"name": "Away", "price": 105}],
)
analysis = adapter.analyze(snapshot)
```
