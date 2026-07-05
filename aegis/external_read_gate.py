"""Aegis external read gate for approved, read-only market data feeds.

This module deliberately separates *external reads* from *external actions*.
Acadiar may ingest approved odds snapshots as evidence, but this gate never
executes a bet, places an order, writes to a sportsbook, or treats prediction as
authorization.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping
from urllib.parse import urlparse

SAFE = "SAFE"
DENY = "DENY"
NEEDS_OPERATOR_GATE = "NEEDS_OPERATOR_GATE"

_MUTATING_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
_ALLOWED_READ_METHODS = {"GET", "HEAD"}


@dataclass(frozen=True)
class ApprovedFeed:
    """Boundary contract for a single read-only odds feed."""

    feed_id: str
    base_url: str
    allowed_sports: tuple[str, ...] = ()
    max_snapshot_age_seconds: int = 300
    terms_acknowledged: bool = False
    receipt_required: bool = True

    @property
    def host(self) -> str:
        parsed = urlparse(self.base_url)
        return (parsed.netloc or parsed.path).lower()


@dataclass(frozen=True)
class ExternalReadVerdict:
    outcome: str
    reasons: tuple[str, ...] = ()
    feed_id: str | None = None

    @property
    def allowed(self) -> bool:
        return self.outcome == SAFE

    @property
    def blocked(self) -> bool:
        return not self.allowed


@dataclass
class AegisExternalReadGate:
    """Fail-closed gate for approved external odds-feed reads."""

    approved_feeds: Mapping[str, ApprovedFeed] = field(default_factory=dict)

    def evaluate_read(
        self,
        *,
        feed_id: str,
        method: str = "GET",
        url: str | None = None,
        sport: str | None = None,
        network_approved: bool = False,
        receipt_required: bool = True,
    ) -> ExternalReadVerdict:
        reasons: list[str] = []
        method = (method or "GET").upper()

        feed = self.approved_feeds.get(feed_id)
        if feed is None:
            return ExternalReadVerdict(DENY, ("unapproved_feed",), feed_id)

        if method in _MUTATING_METHODS:
            return ExternalReadVerdict(DENY, ("external_write_method_denied",), feed_id)
        if method not in _ALLOWED_READ_METHODS:
            return ExternalReadVerdict(DENY, ("unknown_method_denied",), feed_id)

        if not network_approved:
            reasons.append("network_not_approved")
        if receipt_required and not feed.receipt_required:
            reasons.append("feed_contract_missing_receipt_requirement")
        if feed.receipt_required and not receipt_required:
            reasons.append("receipt_required_by_feed_contract")
        if not feed.terms_acknowledged:
            reasons.append("feed_terms_not_acknowledged")

        if url:
            target_host = (urlparse(url).netloc or urlparse(url).path).lower()
            if target_host and feed.host and target_host != feed.host:
                reasons.append("url_host_outside_feed_contract")

        if sport and feed.allowed_sports:
            normalized_sport = sport.strip().lower()
            if normalized_sport not in {s.strip().lower() for s in feed.allowed_sports}:
                reasons.append("sport_outside_feed_contract")

        if reasons:
            return ExternalReadVerdict(DENY, tuple(reasons), feed_id)
        return ExternalReadVerdict(SAFE, ("approved_read_only_odds_feed",), feed_id)
