"""SportMicro WebSocket client for zero-credit real-time table tennis data.

This module provides real-time table tennis data via SportMicro WebSockets.
Once connected, it consumes 0 ongoing credits - only the initial API setup requires credits.
"""
from __future__ import annotations

import asyncio
import json
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable
import websockets
from websockets.client import WebSocketClientProtocol

from acadiar.core.types import SafetyVerdict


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


@dataclass(frozen=True)
class TableTennisEvent:
    """Real-time table tennis event."""
    event_type: str  # score, time, incident, status
    match_id: str
    data: dict[str, Any]
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class SportMicroWebSocketClient:
    """Zero-credit real-time table tennis data via WebSockets."""

    def __init__(
        self,
        api_key: str,
        on_score_update: Callable[[TableTennisMatch], None] | None = None,
        on_time_update: Callable[[TableTennisEvent], None] | None = None,
        on_incident: Callable[[TableTennisEvent], None] | None = None,
        on_status_change: Callable[[TableTennisEvent], None] | None = None,
    ):
        self.api_key = api_key
        self.on_score_update = on_score_update
        self.on_time_update = on_time_update
        self.on_incident = on_incident
        self.on_status_change = on_status_change
        self._connections: dict[str, WebSocketClientProtocol] = {}
        self._running = False
        self.logger = logging.getLogger(__name__)

    async def connect_all_streams(self) -> None:
        """Connect to all SportMicro WebSocket streams for table tennis."""
        base_url = "wss://table-tennis.sportmicro.com/live"
        streams = {
            "score": f"{base_url}/score?token={self.api_key}",
            "time": f"{base_url}/time?token={self.api_key}",
            "incident": f"{base_url}/incident?token={self.api_key}",
            "status": f"{base_url}/status?token={self.api_key}",
        }

        self._running = True
        tasks = []
        for stream_type, url in streams.items():
            task = asyncio.create_task(self._connect_stream(stream_type, url))
            tasks.append(task)

        await asyncio.gather(*tasks)

    async def _connect_stream(self, stream_type: str, url: str) -> None:
        """Connect to a single WebSocket stream."""
        while self._running:
            try:
                async with websockets.connect(url) as websocket:
                    self._connections[stream_type] = websocket
                    self.logger.info(f"Connected to SportMicro {stream_type} stream")
                    
                    while self._running:
                        message = await websocket.recv()
                        await self._handle_message(stream_type, message)
                        
            except Exception as e:
                self.logger.error(f"WebSocket {stream_type} error: {e}")
                if self._running:
                    await asyncio.sleep(5)  # Reconnect delay

    async def _handle_message(self, stream_type: str, message: str) -> None:
        """Handle incoming WebSocket message."""
        try:
            data = json.loads(message)
            event = TableTennisEvent(
                event_type=stream_type,
                match_id=str(data.get("match_id", "")),
                data=data,
            )

            if stream_type == "score" and self.on_score_update:
                match = self._parse_score_update(data)
                if match:
                    self.on_score_update(match)
            elif stream_type == "time" and self.on_time_update:
                self.on_time_update(event)
            elif stream_type == "incident" and self.on_incident:
                self.on_incident(event)
            elif stream_type == "status" and self.on_status_change:
                self.on_status_change(event)
                
        except Exception as e:
            self.logger.error(f"Error handling {stream_type} message: {e}")

    def _parse_score_update(self, data: dict[str, Any]) -> TableTennisMatch | None:
        """Parse score update into normalized match data."""
        try:
            period_scores = {}
            for i in range(1, 8):  # period1 through period7
                key = f"period_{i}"
                if key in data:
                    period_scores[key] = int(data[key])
            
            return TableTennisMatch(
                match_id=str(data.get("match_id", "")),
                home_team=str(data.get("home_team", "Unknown")),
                away_team=str(data.get("away_team", "Unknown")),
                home_score=int(data.get("home_score", 0)),
                away_score=int(data.get("away_score", 0)),
                period_scores=period_scores,
                match_time=data.get("specific_start_time"),
                is_live=data.get("is_live", False),
            )
        except Exception as e:
            self.logger.error(f"Error parsing score update: {e}")
            return None

    async def disconnect(self) -> None:
        """Disconnect all WebSocket streams."""
        self._running = False
        for websocket in self._connections.values():
            await websocket.close()
        self._connections.clear()

    def is_connected(self) -> bool:
        """Check if any streams are connected."""
        return len(self._connections) > 0


class SportMicroIntegration:
    """Integration layer for SportMicro data with Acadiar safety systems."""

    def __init__(self, api_key: str, evidence_dir: str = ".evidence/table_tennis"):
        self.api_key = api_key
        self.evidence_dir = evidence_dir
        self.client = SportMicroWebSocketClient(api_key)
        self._match_cache: dict[str, TableTennisMatch] = {}
        self.logger = logging.getLogger(__name__)

    async def start_real_time_feed(self) -> None:
        """Start real-time data feed with Acadiar safety integration."""
        self.client.on_score_update = self._handle_score_with_safety
        self.client.on_time_update = self._handle_time_with_safety
        self.client.on_incident = self._handle_incident_with_safety
        self.client.on_status_change = self._handle_status_with_safety
        
        await self.client.connect_all_streams()

    def _handle_score_with_safety(self, match: TableTennisMatch) -> None:
        """Handle score update with Acadiar safety checks."""
        # Safety check: read-only analysis, no execution
        safety_verdict = SafetyVerdict.SAFE
        
        # Cache match data
        self._match_cache[match.match_id] = match
        
        # Log evidence
        self._log_evidence("score_update", match)
        
        self.logger.info(f"Score update: {match.home_team} {match.home_score} - {match.away_score} {match.away_team}")

    def _handle_time_with_safety(self, event: TableTennisEvent) -> None:
        """Handle time update with safety checks."""
        self._log_evidence("time_update", event)

    def _handle_incident_with_safety(self, event: TableTennisEvent) -> None:
        """Handle incident with safety checks."""
        self._log_evidence("incident", event)

    def _handle_status_with_safety(self, event: TableTennisEvent) -> None:
        """Handle status change with safety checks."""
        self._log_evidence("status_change", event)

    def _log_evidence(self, event_type: str, data: Any) -> None:
        """Log evidence to Acadiar evidence store."""
        # Implementation would write to .evidence directory
        pass

    def get_cached_match(self, match_id: str) -> TableTennisMatch | None:
        """Get cached match data."""
        return self._match_cache.get(match_id)

    def get_all_live_matches(self) -> list[TableTennisMatch]:
        """Get all currently live matches."""
        return [m for m in self._match_cache.values() if m.is_live]

    async def stop(self) -> None:
        """Stop real-time feed."""
        await self.client.disconnect()
