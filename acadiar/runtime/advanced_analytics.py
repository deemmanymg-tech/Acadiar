"""Advanced analytics and ML capabilities for enhanced sports data analysis.

Implements sophisticated arbitrage detection, line movement analysis,
and predictive analytics using the enhanced credit budget.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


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
class TableTennisMatch:
    """Normalized table tennis match data."""
    match_id: str
    home_team: str
    away_team: str
    home_score: int
    away_score: int
    period_scores: dict[str, int]
    match_time: str | None = None
    is_live: bool = False
    last_update: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
from collections import defaultdict
import statistics

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class LineMovementAnalysis:
    """Analysis of line movements across time."""
    match_id: str
    sport: str
    movement_count: int
    avg_magnitude: float
    max_movement: float
    movement_direction: str  # "home_favored", "away_favored", "neutral"
    volatility_score: float
    analysis_timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass(frozen=True)
class ValueBet:
    """Detected value betting opportunity."""
    match_id: str
    sport: str
    team: str
    market: str
    true_probability: float
    implied_probability: float
    edge_percentage: float
    kelly_fraction: float  # Recommended bet size
    confidence: float  # 0-1 confidence score
    detected_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass(frozen=True)
class MarketInefficiency:
    """Detected market inefficiency beyond simple arbitrage."""
    inefficiency_type: str  # "slow_odds_update", "pricing_error", "liquidty_mismatch"
    match_id: str
    sport: str
    severity: float  # 0-1 severity score
    expected_profit: float
    time_window: str  # How long the inefficiency expected to last
    detected_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class AdvancedAnalyticsEngine:
    """Advanced analytics engine with ML-like capabilities."""

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Historical data storage
        self._odds_history: dict[str, list[dict]] = defaultdict(list)
        self._line_movements: dict[str, list[dict]] = defaultdict(list)
        
        # Analysis parameters
        self.movement_threshold = 0.05  # 5% movement threshold
        self.value_threshold = 0.03  # 3% value threshold
        self.volatility_window = 10  # Number of data points for volatility
        
    def analyze_line_movements(self, match_id: str, odds_history: list[dict]) -> LineMovementAnalysis:
        """Analyze line movements for a specific match."""
        if len(odds_history) < 2:
            return None
        
        movements = []
        for i in range(1, len(odds_history)):
            prev_odds = odds_history[i-1]
            curr_odds = odds_history[i]
            
            home_movement = abs(curr_odds.get("home_odds", 0) - prev_odds.get("home_odds", 0))
            away_movement = abs(curr_odds.get("away_odds", 0) - prev_odds.get("away_odds", 0))
            
            if home_movement > 0 or away_movement > 0:
                movements.append({
                    "timestamp": curr_odds.get("timestamp"),
                    "home_movement": home_movement,
                    "away_movement": away_movement,
                })
        
        if not movements:
            return None
        
        # Calculate movement statistics
        movement_magnitudes = [m["home_movement"] + m["away_movement"] for m in movements]
        avg_magnitude = statistics.mean(movement_magnitudes) if movement_magnitudes else 0
        max_magnitude = max(movement_magnitudes) if movement_magnitudes else 0
        
        # Determine direction
        home_changes = sum(m["home_movement"] for m in movements)
        away_changes = sum(m["away_movement"] for m in movements)
        
        if home_changes > away_changes * 1.2:
            direction = "away_favored"  # Home odds getting worse (more negative)
        elif away_changes > home_changes * 1.2:
            direction = "home_favored"  # Away odds getting worse
        else:
            direction = "neutral"
        
        # Calculate volatility
        volatility = statistics.stdev(movement_magnitudes) if len(movement_magnitudes) > 1 else 0
        
        return LineMovementAnalysis(
            match_id=match_id,
            sport="table_tennis",  # Could be dynamic
            movement_count=len(movements),
            avg_magnitude=avg_magnitude,
            max_magnitude=max_magnitude,
            movement_direction=direction,
            volatility_score=volatility,
        )

    def detect_value_bets(
        self,
        match_id: str,
        current_odds: dict,
        historical_performance: dict,
    ) -> list[ValueBet]:
        """Detect value betting opportunities using probability analysis."""
        value_bets = []
        
        # Calculate implied probabilities from current odds
        home_odds = current_odds.get("home_odds", -110)
        away_odds = current_odds.get("away_odds", -110)
        
        home_implied = abs(home_odds) / (abs(home_odds) + 100) if home_odds < 0 else 100 / (home_odds + 100)
        away_implied = abs(away_odds) / (abs(away_odds) + 100) if away_odds < 0 else 100 / (away_odds + 100)
        
        # Use historical performance to estimate "true" probabilities
        # This is a simplified version - in production, use ML models
        home_true = historical_performance.get("home_win_rate", 0.5)
        away_true = 1.0 - home_true
        
        # Calculate edge
        home_edge = (home_true - home_implied) / home_implied if home_implied > 0 else 0
        away_edge = (away_true - away_implied) / away_implied if away_implied > 0 else 0
        
        # Kelly criterion for optimal bet sizing
        def kelly_fraction(true_prob, implied_prob):
            if implied_prob >= 1:
                return 0
            return (true_prob * (1 + (1 - implied_prob) / implied_prob) - 1) / ((1 + (1 - implied_prob) / implied_prob))
        
        # Check home value
        if home_edge > self.value_threshold:
            kelly = kelly_fraction(home_true, home_implied)
            confidence = min(abs(home_edge) * 10, 1.0)  # Scale edge to confidence
            
            value_bets.append(ValueBet(
                match_id=match_id,
                sport="table_tennis",
                team=current_odds.get("home_team", "Home"),
                market="moneyline",
                true_probability=home_true,
                implied_probability=home_implied,
                edge_percentage=home_edge * 100,
                kelly_fraction=max(0, min(kelly, 0.25)),  # Cap at 25% of bankroll
                confidence=confidence,
            ))
        
        # Check away value
        if away_edge > self.value_threshold:
            kelly = kelly_fraction(away_true, away_implied)
            confidence = min(abs(away_edge) * 10, 1.0)
            
            value_bets.append(ValueBet(
                match_id=match_id,
                sport="table_tennis",
                team=current_odds.get("away_team", "Away"),
                market="moneyline",
                true_probability=away_true,
                implied_probability=away_implied,
                edge_percentage=away_edge * 100,
                kelly_fraction=max(0, min(kelly, 0.25)),
                confidence=confidence,
            ))
        
        return value_bets

    def detect_market_inefficiencies(
        self,
        match_id: str,
        live_data: TableTennisMatch,
        odds_data: dict,
    ) -> list[MarketInefficiency]:
        """Detect sophisticated market inefficiencies."""
        inefficiencies = []
        
        # Check for slow odds updates relative to live score
        if live_data.is_live:
            score_diff = abs(live_data.home_score - live_data.away_score)
            
            # If one team is winning significantly but odds haven't adjusted
            if score_diff >= 3:  # Significant lead
                home_odds = odds_data.get("home_odds", -110)
                
                # Home team winning but odds still favor them = inefficiency
                if live_data.home_score > live_data.away_score and home_odds < -100:
                    inefficiencies.append(MarketInefficiency(
                        inefficiency_type="slow_odds_update",
                        match_id=match_id,
                        sport="table_tennis",
                        severity=0.7,
                        expected_profit=0.05,
                        time_window="short",
                    ))
        
        # Check for pricing errors across books
        # This would require multi-book data in production
        
        # Check for liquidity mismatches
        # This would require volume data in production
        
        return inefficiencies

    def calculate_arbitrage_efficiency(
        self,
        opportunities: list[ArbitrageOpportunity],
    ) -> dict[str, Any]:
        """Calculate efficiency metrics for arbitrage detection."""
        if not opportunities:
            return {
                "total_opportunities": 0,
                "avg_arbitrage_percentage": 0,
                "max_arbitrage_percentage": 0,
                "efficiency_score": 0,
            }
        
        arb_percentages = [arb.arbitrage_percentage for arb in opportunities]
        
        return {
            "total_opportunities": len(opportunities),
            "avg_arbitrage_percentage": statistics.mean(arb_percentages),
            "max_arbitrage_percentage": max(arb_percentages),
            "efficiency_score": len(opportunities) * statistics.mean(arb_percentages),
        }

    def get_analytics_summary(self) -> dict[str, Any]:
        """Get comprehensive analytics summary."""
        return {
            "odds_history_entries": sum(len(history) for history in self._odds_history.values()),
            "line_movements_tracked": sum(len(movements) for movements in self._line_movements.values()),
            "matches_analyzed": len(self._odds_history),
            "movement_threshold": self.movement_threshold,
            "value_threshold": self.value_threshold,
            "volatility_window": self.volatility_window,
        }
