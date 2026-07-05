"""Approved odds-feed evidence and analysis runtime.

Acadiar may read and analyze odds from approved feeds. It may not place bets,
recommend certainty, or execute financial action without explicit operator
confirmation and receipts. This module is stdlib-only and does not perform live
network I/O by itself; callers inject fetched JSON after Aegis approval.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from acadiar.aegis.external_read_gate import AegisExternalReadGate, ApprovedFeed
from acadiar.aegis.operator_betting_action_lock import OperatorBettingActionLock
from acadiar.core.safety_contract import locks_snapshot


@dataclass(frozen=True)
class SportsEvent:
    event_id: str
    sport: str
    league: str
    home_team: str
    away_team: str
    commence_time: str | None = None


@dataclass(frozen=True)
class MarketOutcome:
    name: str
    price: float
    point: float | None = None


@dataclass(frozen=True)
class MarketSnapshot:
    source: str
    event: SportsEvent
    market: str
    outcomes: tuple[MarketOutcome, ...]
    captured_at: str
    source_event_id: str | None = None
    receipt_id: str | None = None


@dataclass(frozen=True)
class ImpliedProbability:
    outcome: str
    american_odds: float
    probability: float
    break_even_percent: float


@dataclass(frozen=True)
class LineMovement:
    outcome: str
    before_price: float
    after_price: float
    delta_price: float
    before_point: float | None = None
    after_point: float | None = None
    delta_point: float | None = None


@dataclass(frozen=True)
class OddsAnalysis:
    snapshot: MarketSnapshot
    implied_probabilities: tuple[ImpliedProbability, ...]
    movement: tuple[LineMovement, ...] = ()
    warnings: tuple[str, ...] = (
        "analysis_only_no_certainty",
        "prediction_is_not_authorization",
        "no_financial_execution",
    )


class SportsEventNormalizer:
    """Normalize sportsbook/API event payloads into Acadiar event records."""

    def normalize(self, raw: Mapping[str, Any]) -> SportsEvent:
        event_id = str(raw.get("id") or raw.get("event_id") or raw.get("source_event_id") or "")
        home = str(raw.get("home_team") or raw.get("home") or "")
        away = str(raw.get("away_team") or raw.get("away") or "")
        sport = str(raw.get("sport") or raw.get("sport_key") or "unknown")
        league = str(raw.get("league") or raw.get("competition") or raw.get("sport_title") or "unknown")
        commence = raw.get("commence_time") or raw.get("start_time")
        if not event_id or not home or not away:
            raise ValueError("event payload missing id/home/away")
        return SportsEvent(
            event_id=event_id,
            sport=sport,
            league=league,
            home_team=home,
            away_team=away,
            commence_time=str(commence) if commence is not None else None,
        )


class ImpliedProbabilityEngine:
    """Convert American odds into break-even implied probabilities."""

    @staticmethod
    def american_to_probability(odds: float) -> float:
        odds = float(odds)
        if odds == 0:
            raise ValueError("american odds cannot be zero")
        if odds < 0:
            return abs(odds) / (abs(odds) + 100.0)
        return 100.0 / (odds + 100.0)

    def analyze(self, snapshot: MarketSnapshot) -> tuple[ImpliedProbability, ...]:
        rows: list[ImpliedProbability] = []
        for outcome in snapshot.outcomes:
            p = self.american_to_probability(outcome.price)
            rows.append(
                ImpliedProbability(
                    outcome=outcome.name,
                    american_odds=outcome.price,
                    probability=p,
                    break_even_percent=round(p * 100.0, 4),
                )
            )
        return tuple(rows)


class LineMovementTracker:
    """Compare two snapshots of the same event/market."""

    def compare(self, before: MarketSnapshot, after: MarketSnapshot) -> tuple[LineMovement, ...]:
        if before.event.event_id != after.event.event_id or before.market != after.market:
            raise ValueError("line movement requires same event and market")
        earlier = {o.name: o for o in before.outcomes}
        movements: list[LineMovement] = []
        for current in after.outcomes:
            prior = earlier.get(current.name)
            if prior is None:
                continue
            delta_point = None
            if prior.point is not None or current.point is not None:
                delta_point = (current.point or 0.0) - (prior.point or 0.0)
            movements.append(
                LineMovement(
                    outcome=current.name,
                    before_price=prior.price,
                    after_price=current.price,
                    delta_price=current.price - prior.price,
                    before_point=prior.point,
                    after_point=current.point,
                    delta_point=delta_point,
                )
            )
        return tuple(movements)


class MarketSnapshotReceipt:
    """Write replayable odds snapshot receipts as JSON."""

    def __init__(self, evidence_dir: str | Path = ".evidence/odds") -> None:
        self.evidence_dir = Path(evidence_dir)

    def write(self, snapshot: MarketSnapshot, *, gate_reasons: Sequence[str] = ()) -> str:
        self.evidence_dir.mkdir(parents=True, exist_ok=True)
        payload = {
            "kind": "MARKET_SNAPSHOT_RECEIPT",
            "captured_at": snapshot.captured_at,
            "source": snapshot.source,
            "event": asdict(snapshot.event),
            "market": snapshot.market,
            "outcomes": [asdict(o) for o in snapshot.outcomes],
            "gate_reasons": list(gate_reasons),
            "safety_locks": locks_snapshot(),
            "rules": {
                "read_and_analyze_approved_feeds": True,
                "place_bets": False,
                "recommend_certainty": False,
                "financial_execution_without_operator_and_receipt": False,
            },
        }
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        receipt_id = sha256(canonical.encode("utf-8")).hexdigest()
        payload["receipt_id"] = receipt_id
        path = self.evidence_dir / f"market_snapshot_{receipt_id[:16]}.json"
        path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
        return str(path)


@dataclass
class OddsFeedAdapter:
    """Normalize approved odds snapshots supplied by a read-only feed client."""

    read_gate: AegisExternalReadGate
    normalizer: SportsEventNormalizer = field(default_factory=SportsEventNormalizer)
    receipt_writer: MarketSnapshotReceipt = field(default_factory=MarketSnapshotReceipt)
    probability_engine: ImpliedProbabilityEngine = field(default_factory=ImpliedProbabilityEngine)
    action_lock: OperatorBettingActionLock = field(default_factory=OperatorBettingActionLock)

    @classmethod
    def with_approved_feeds(cls, feeds: Iterable[ApprovedFeed], evidence_dir: str | Path = ".evidence/odds") -> "OddsFeedAdapter":
        return cls(
            read_gate=AegisExternalReadGate({feed.feed_id: feed for feed in feeds}),
            receipt_writer=MarketSnapshotReceipt(evidence_dir),
        )

    def ingest_snapshot(
        self,
        *,
        feed_id: str,
        raw_event: Mapping[str, Any],
        market: str,
        outcomes: Sequence[Mapping[str, Any]],
        source_url: str | None = None,
        network_approved: bool = False,
    ) -> MarketSnapshot:
        event = self.normalizer.normalize(raw_event)
        verdict = self.read_gate.evaluate_read(
            feed_id=feed_id,
            method="GET",
            url=source_url,
            sport=event.sport,
            network_approved=network_approved,
            receipt_required=True,
        )
        if verdict.blocked:
            raise PermissionError("odds feed read denied: " + ",".join(verdict.reasons))

        normalized_outcomes: list[MarketOutcome] = []
        for row in outcomes:
            name = str(row.get("name") or row.get("outcome") or "")
            if not name:
                raise ValueError("outcome missing name")
            price = row.get("price", row.get("american_odds"))
            if price is None:
                raise ValueError("outcome missing price")
            point = row.get("point")
            normalized_outcomes.append(
                MarketOutcome(name=name, price=float(price), point=float(point) if point is not None else None)
            )

        captured_at = datetime.now(timezone.utc).isoformat()
        snapshot = MarketSnapshot(
            source=feed_id,
            event=event,
            market=str(market),
            outcomes=tuple(normalized_outcomes),
            captured_at=captured_at,
            source_event_id=event.event_id,
        )
        receipt_path = self.receipt_writer.write(snapshot, gate_reasons=verdict.reasons)
        return MarketSnapshot(**{**asdict(snapshot), "event": event, "outcomes": tuple(normalized_outcomes), "receipt_id": receipt_path})

    def analyze(self, snapshot: MarketSnapshot, previous: MarketSnapshot | None = None) -> OddsAnalysis:
        lock = self.action_lock.evaluate("analyze_odds")
        if lock.blocked:
            raise PermissionError("odds analysis denied: " + ",".join(lock.reasons))
        movement = LineMovementTracker().compare(previous, snapshot) if previous is not None else ()
        return OddsAnalysis(
            snapshot=snapshot,
            implied_probabilities=self.probability_engine.analyze(snapshot),
            movement=movement,
        )
