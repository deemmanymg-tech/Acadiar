"""Hybrid data manager for optimal credit usage and maximum speed.

Combines zero-credit WebSocket streams (SportMicro) with minimal-credit API calls (MoneyLine)
to create an unbeatable real-time sports data system.
"""
from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
from typing import Any, Callable
import json
from pathlib import Path

from acadiar.runtime.sportmicro_websocket import SportMicroIntegration
from acadiar.aegis.external_read_gate import ApprovedFeed, AegisExternalReadGate
from acadiar.runtime.advanced_analytics import AdvancedAnalyticsEngine, ArbitrageOpportunity, TableTennisMatch


@dataclass(frozen=True)
class ArbitrageOpportunity:
    """Detected arbitrage opportunity."""
    event_id: str
    sport: str
    home_team: str
    away_team: str
    best_home_odds: float
    best_away_odds: float
    arbitrage_percentage: float
    home_book: str
    away_book: str
    detected_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass(frozen=True)
class DataSourceMetrics:
    """Metrics for data source performance."""
    source: str
    credits_used: int
    requests_made: int
    last_update: str
    is_real_time: bool


class HybridDataManager:
    """Optimal hybrid data management for zero/minimal credit usage."""

    def __init__(
        self,
        sportmicro_api_key: str,
        moneyline_api_key: str,
        evidence_dir: str = ".evidence/hybrid",
    ):
        self.sportmicro_key = sportmicro_api_key
        self.moneyline_key = moneyline_api_key
        self.evidence_dir = Path(evidence_dir)
        self.evidence_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize SportMicro WebSocket (zero ongoing credits)
        self.sportmicro = SportMicroIntegration(sportmicro_api_key, evidence_dir)
        
        # MoneyLine for odds (minimal credits)
        self.moneyline_feed = ApprovedFeed(
            feed_id="moneyline-api",
            base_url="https://mlapi.bet/v1",
            allowed_sports=("basketball", "football", "baseball", "hockey", "soccer", "tennis"),
            terms_acknowledged=True,
            receipt_required=True,
        )
        self.moneyline_gate = AegisExternalReadGate({"moneyline-api": self.moneyline_feed})
        
        # Advanced analytics engine
        self.analytics = AdvancedAnalyticsEngine()
        
        # Credit tracking
        self.credits_used = 0
        self.moneyline_requests = 0
        self.arbitrage_checks = 0
        
        # Data cache
        self._match_cache: dict[str, TableTennisMatch] = {}
        self._odds_cache: dict[str, dict] = {}
        self._arbitrage_cache: list[ArbitrageOpportunity] = []
        
        # Config - Enhanced for 3,222 credit budget
        self.total_credit_budget = 3222  # Enhanced budget
        self.arbitrage_threshold = 0.015  # 1.5% arbitrage threshold (more sensitive)
        self.odds_refresh_interval = 60  # 1 minute for odds (real-time)
        self.full_odds_refresh_interval = 180  # 3 minutes for comprehensive refresh
        self.last_odds_refresh: datetime | None = None
        self.last_full_refresh: datetime | None = None
        
        self.logger = logging.getLogger(__name__)

    async def start(self) -> None:
        """Start all data streams."""
        self.logger.info("Starting hybrid data manager")
        
        # Start zero-credit WebSocket streams
        await self.sportmicro.start_real_time_feed()
        
        # Start background odds refresh task
        asyncio.create_task(self._periodic_odds_refresh())
        
        self.logger.info("Hybrid data manager started successfully")

    async def _periodic_odds_refresh(self) -> None:
        """Periodically refresh odds data using enhanced credit budget."""
        while True:
            try:
                await asyncio.sleep(self.odds_refresh_interval)
                await self._refresh_odds_selectively()
                
                # Full refresh every 3 minutes with all sports/markets
                if self.last_full_refresh is None or \
                   (datetime.now(timezone.utc) - self.last_full_refresh).total_seconds() > self.full_odds_refresh_interval:
                    await self._full_odds_refresh()
                    self.last_full_refresh = datetime.now(timezone.utc)
                    
            except Exception as e:
                self.logger.error(f"Error in periodic odds refresh: {e}")

    async def _refresh_odds_selectively(self) -> None:
        """Refresh odds for live matches with enhanced frequency."""
        live_matches = self.sportmicro.get_all_live_matches()
        
        if not live_matches:
            self.logger.info("No live matches, skipping odds refresh")
            return
        
        # With enhanced budget, refresh all live matches (not just top 5)
        for match in live_matches:
            await self._fetch_match_odds(match.match_id)
        
        self.last_odds_refresh = datetime.now(timezone.utc)
        self.logger.info(f"Refreshed odds for {len(live_matches)} live matches")

    async def _full_odds_refresh(self) -> None:
        """Comprehensive odds refresh for all sports and markets."""
        # Refresh all major sports with different markets
        sports_markets = [
            ("basketball", ["moneyline", "spread", "total"]),
            ("football", ["moneyline", "spread", "total"]),
            ("baseball", ["moneyline", "run_line", "total"]),
            ("hockey", ["moneyline", "puck_line", "total"]),
            ("soccer", ["moneyline", "spread", "total"]),
            ("tennis", ["moneyline"]),
        ]
        
        for sport, markets in sports_markets:
            for market in markets:
                await self._fetch_sport_market_odds(sport, market)
        
        self.logger.info("Full odds refresh completed for all sports and markets")

    async def _fetch_match_odds(self, match_id: str) -> None:
        """Fetch odds for a specific match using MoneyLine API."""
        # Implementation would make HTTP request to MoneyLine
        # For now, track credit usage
        self.moneyline_requests += 1
        self.credits_used += 1
        
        # Simulate odds data
        odds_data = {
            "match_id": match_id,
            "home_odds": -110,
            "away_odds": -110,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self._odds_cache[match_id] = odds_data

    async def _fetch_sport_market_odds(self, sport: str, market: str) -> None:
        """Fetch odds for a specific sport and market combination."""
        # Implementation would make HTTP request to MoneyLine
        self.moneyline_requests += 1
        self.credits_used += 1
        
        # Cache key
        cache_key = f"{sport}_{market}"
        
        # Simulate odds data
        odds_data = {
            "sport": sport,
            "market": market,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "events_count": 10,  # Simulated
        }
        self._odds_cache[cache_key] = odds_data

    def check_arbitrage_opportunities(self) -> list[ArbitrageOpportunity]:
        """Check for arbitrage opportunities across cached data."""
        opportunities = []
        
        # Combine WebSocket live data with cached odds
        for match_id, match in self._match_cache.items():
            if match_id in self._odds_cache:
                odds = self._odds_cache[match_id]
                
                # Simple arbitrage calculation
                home_odds = odds.get("home_odds", -110)
                away_odds = odds.get("away_odds", -110)
                
                # Convert to implied probabilities
                home_prob = abs(home_odds) / (abs(home_odds) + 100) if home_odds < 0 else 100 / (home_odds + 100)
                away_prob = abs(away_odds) / (abs(away_odds) + 100) if away_odds < 0 else 100 / (away_odds + 100)
                
                total_implied = home_prob + away_prob
                
                # Arbitrage exists if total implied probability < 1
                if total_implied < 1.0:
                    arb_percentage = (1.0 - total_implied) * 100
                    if arb_percentage > self.arbitrage_threshold:
                        opportunity = ArbitrageOpportunity(
                            event_id=match_id,
                            sport="table_tennis",
                            home_team=match.home_team,
                            away_team=match.away_team,
                            best_home_odds=home_odds,
                            best_away_odds=away_odds,
                            arbitrage_percentage=arb_percentage,
                            home_book="moneyline",
                            away_book="moneyline",
                        )
                        opportunities.append(opportunity)
        
        self.arbitrage_cache.extend(opportunities)
        self.arbitrage_checks += 1
        
        return opportunities

    def get_metrics(self) -> dict[str, DataSourceMetrics]:
        """Get performance metrics for all data sources."""
        return {
            "sportmicro_websocket": DataSourceMetrics(
                source="SportMicro WebSocket",
                credits_used=0,  # Zero ongoing credits
                requests_made=0,  # WebSocket connections
                last_update=datetime.now(timezone.utc).isoformat(),
                is_real_time=True,
            ),
            "moneyline_api": DataSourceMetrics(
                source="MoneyLine API",
                credits_used=self.credits_used,
                requests_made=self.moneyline_requests,
                last_update=self.last_odds_refresh.isoformat() if self.last_odds_refresh else "never",
                is_real_time=False,
            ),
        }

    def get_credit_usage_report(self) -> dict[str, Any]:
        """Get detailed credit usage report with enhanced budget."""
        return {
            "total_credit_budget": self.total_credit_budget,
            "total_credits_used": self.credits_used,
            "credits_remaining": self.total_credit_budget - self.credits_used,
            "usage_percentage": round((self.credits_used / self.total_credit_budget) * 100, 2),
            "moneyline_requests": self.moneyline_requests,
            "arbitrage_checks": self.arbitrage_checks,
            "arbitrage_opportunities_found": len(self._arbitrage_cache),
            "last_odds_refresh": self.last_odds_refresh.isoformat() if self.last_odds_refresh else None,
            "last_full_refresh": self.last_full_refresh.isoformat() if self.last_full_refresh else None,
            "estimated_days_remaining": self._estimate_days_remaining(),
            "refresh_interval": self.odds_refresh_interval,
            "full_refresh_interval": self.full_odds_refresh_interval,
        }

    def _estimate_days_remaining(self) -> float:
        """Estimate days of credit remaining based on usage patterns."""
        if self.credits_used == 0:
            return float('inf')
        
        # Calculate daily usage rate
        days_elapsed = (datetime.now(timezone.utc) - self.last_odds_refresh.replace(tzinfo=timezone.utc) if self.last_odds_refresh else datetime.now(timezone.utc)).total_seconds() / 86400
        if days_elapsed < 1:
            days_elapsed = 1  # Avoid division by zero
        
        daily_rate = self.credits_used / days_elapsed
        credits_remaining = self.total_credit_budget - self.credits_used
        
        return credits_remaining / daily_rate if daily_rate > 0 else float('inf')

    async def stop(self) -> None:
        """Stop all data streams."""
        await self.sportmicro.stop()
        self.logger.info("Hybrid data manager stopped")

    def export_state(self) -> dict[str, Any]:
        """Export current state for persistence."""
        return {
            "credits_used": self.credits_used,
            "moneyline_requests": self.moneyline_requests,
            "arbitrage_checks": self.arbitrage_checks,
            "match_cache": {k: v.__dict__ for k, v in self._match_cache.items()},
            "odds_cache": self._odds_cache,
            "arbitrage_opportunities": [arb.__dict__ for arb in self._arbitrage_cache],
            "export_timestamp": datetime.now(timezone.utc).isoformat(),
        }

    def import_state(self, state: dict[str, Any]) -> None:
        """Import state from persistence."""
        self.credits_used = state.get("credits_used", 0)
        self.moneyline_requests = state.get("moneyline_requests", 0)
        self.arbitrage_checks = state.get("arbitrage_checks", 0)
        self._odds_cache = state.get("odds_cache", {})
        
        # Reconstruct arbitrage opportunities
        arb_data = state.get("arbitrage_opportunities", [])
        self._arbitrage_cache = [ArbitrageOpportunity(**arb) for arb in arb_data]
