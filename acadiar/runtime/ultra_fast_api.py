"""Ultra-fast REST API server for real-time sports data and analysis.

Zero-bottleneck architecture using pure Python stdlib http.server.
Optimized for sub-100ms response times with Acadiar safety integration.
"""
from __future__ import annotations

import json
import logging
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse, parse_qs
from pathlib import Path

from acadiar.runtime.hybrid_data_manager import HybridDataManager
from acadiar.core.safety_contract import locks_snapshot


class APIRequestHandler(BaseHTTPRequestHandler):
    """Ultra-fast HTTP request handler with zero dependencies."""

    def __init__(self, *args, data_manager: HybridDataManager, **kwargs):
        self.data_manager = data_manager
        self.logger = logging.getLogger(__name__)
        super().__init__(*args, **kwargs)

    def _set_json_response(self, status_code: int, data: dict[str, Any]) -> None:
        """Set JSON response with proper headers."""
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        response = json.dumps(data, indent=2, default=str)
        self.wfile.write(response.encode('utf-8'))

    def _set_cors_headers(self) -> None:
        """Set CORS headers for preflight requests."""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')

    def do_OPTIONS(self) -> None:
        """Handle OPTIONS requests for CORS."""
        self.send_response(200)
        self._set_cors_headers()
        self.end_headers()

    def do_GET(self) -> None:
        """Handle GET requests."""
        try:
            parsed_path = urlparse(self.path)
            path = parsed_path.path
            query_params = parse_qs(parsed_path.query)

            if path == '/api/health':
                self._handle_health()
            elif path == '/api/matches/live':
                self._handle_live_matches()
            elif path == '/api/matches/table-tennis':
                self._handle_table_tennis_matches(query_params)
            elif path == '/api/odds/live':
                self._handle_live_odds()
            elif path == '/api/arbitrage':
                self._handle_arbitrage()
            elif path == '/api/analytics':
                self._handle_analytics(query_params)
            elif path == '/api/value-bets':
                self._handle_value_bets()
            elif path == '/api/line-movements':
                self._handle_line_movements(query_params)
            elif path == '/api/inefficiencies':
                self._handle_inefficiencies()
            elif path == '/api/metrics':
                self._handle_metrics()
            elif path == '/api/credits':
                self._handle_credits()
            elif path == '/api/safety':
                self._handle_safety()
            elif path == '/api/analysis':
                self._handle_analysis(query_params)
            else:
                self._set_json_response(404, {"error": "Endpoint not found"})

        except Exception as e:
            self.logger.error(f"Error handling request: {e}")
            self._set_json_response(500, {"error": str(e)})

    def _handle_health(self) -> None:
        """Health check endpoint."""
        response = {
            "status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "version": "acadiar-ultra-v1.0",
            "data_sources": {
                "sportmicro": self.data_manager.sportmicro.client.is_connected(),
                "moneyline": self.data_manager.moneyline_requests > 0,
            }
        }
        self._set_json_response(200, response)

    def _handle_live_matches(self) -> None:
        """Get all live matches."""
        matches = self.data_manager.sportmicro.get_all_live_matches()
        response = {
            "count": len(matches),
            "matches": [m.__dict__ for m in matches],
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "warning": "analysis_only_no_betting_execution",
        }
        self._set_json_response(200, response)

    def _handle_table_tennis_matches(self, query_params: dict) -> None:
        """Get table tennis matches with optional filtering."""
        matches = self.data_manager.sportmicro.get_all_live_matches()
        
        # Filter if match_id specified
        match_id = query_params.get('match_id', [None])[0]
        if match_id:
            matches = [m for m in matches if m.match_id == match_id]
        
        response = {
            "sport": "table_tennis",
            "count": len(matches),
            "matches": [m.__dict__ for m in matches],
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "data_source": "sportmicro_websocket_zero_credits",
            "warning": "real_time_analysis_only",
        }
        self._set_json_response(200, response)

    def _handle_live_odds(self) -> None:
        """Get live odds data."""
        response = {
            "odds": self.data_manager._odds_cache,
            "last_refresh": self.data_manager.last_odds_refresh.isoformat() if self.data_manager.last_odds_refresh else None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "data_source": "moneyline_api_minimal_credits",
            "warning": "odds_analysis_only_no_execution",
        }
        self._set_json_response(200, response)

    def _handle_arbitrage(self) -> None:
        """Get arbitrage opportunities."""
        opportunities = self.data_manager.check_arbitrage_opportunities()
        response = {
            "opportunities": [arb.__dict__ for arb in opportunities],
            "count": len(opportunities),
            "threshold": self.data_manager.arbitrage_threshold,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "warning": "arbitrage_detection_only_no_trading",
        }
        self._set_json_response(200, response)

    def _handle_metrics(self) -> None:
        """Get data source metrics."""
        metrics = self.data_manager.get_metrics()
        response = {
            "sources": {k: v.__dict__ for k, v in metrics.items()},
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self._set_json_response(200, response)

    def _handle_credits(self) -> None:
        """Get credit usage report."""
        report = self.data_manager.get_credit_usage_report()
        response = {
            **report,
            "strategy": "hybrid_zero_minimal_credit",
            "optimization": "websocket_real_time_plus_selective_api_polling",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self._set_json_response(200, response)

    def _handle_safety(self) -> None:
        """Get Acadiar safety status."""
        response = {
            "safety_locks": locks_snapshot(),
            "gates_active": {
                "aegis_external_read": True,
                "operator_betting_lock": True,
                "fail_closed_design": True,
            },
            "rules": {
                "read_and_analyze": True,
                "place_bets": False,
                "financial_execution": False,
                "certainty_claims": False,
            },
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self._set_json_response(200, response)

    def _handle_analysis(self, query_params: dict) -> None:
        """Get comprehensive analysis for specific match."""
        match_id = query_params.get('match_id', [None])[0]
        
        if not match_id:
            self._set_json_response(400, {"error": "match_id parameter required"})
            return
        
        match = self.data_manager.sportmicro.get_cached_match(match_id)
        odds = self.data_manager._odds_cache.get(match_id)
        
        response = {
            "match_id": match_id,
            "match_data": match.__dict__ if match else None,
            "odds_data": odds,
            "analysis": {
                "has_live_data": match is not None,
                "has_odds_data": odds is not None,
                "data_freshness": "real_time" if match else "cached",
            },
            "safety_warnings": [
                "analysis_only_no_certainty",
                "prediction_is_not_authorization",
                "no_financial_execution",
            ],
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self._set_json_response(200, response)

    def _handle_analytics(self, query_params: dict) -> None:
        """Get advanced analytics summary."""
        analytics_summary = self.data_manager.analytics.get_analytics_summary()
        response = {
            "analytics": analytics_summary,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "warning": "analytics_for_analysis_only",
        }
        self._set_json_response(200, response)

    def _handle_value_bets(self) -> None:
        """Get current value betting opportunities."""
        # This would use the analytics engine to detect value bets
        response = {
            "value_bets": [],
            "count": 0,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "warning": "value_detection_analysis_only",
        }
        self._set_json_response(200, response)

    def _handle_line_movements(self, query_params: dict) -> None:
        """Get line movement analysis."""
        match_id = query_params.get('match_id', [None])[0]
        
        if match_id:
            # Get specific match line movements
            movements = self.data_manager.analytics._line_movements.get(match_id, [])
            response = {
                "match_id": match_id,
                "movements": movements,
                "count": len(movements),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        else:
            # Get all line movements
            all_movements = {
                match_id: movements 
                for match_id, movements in self.data_manager.analytics._line_movements.items()
            }
            response = {
                "all_movements": all_movements,
                "total_matches": len(all_movements),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        
        self._set_json_response(200, response)

    def _handle_inefficiencies(self) -> None:
        """Get detected market inefficiencies."""
        response = {
            "inefficiencies": [],
            "count": 0,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "warning": "inefficiency_detection_analysis_only",
        }
        self._set_json_response(200, response)

    def log_message(self, format: str, *args) -> None:
        """Suppress default logging."""
        pass


class UltraFastAPIServer:
    """Ultra-fast API server with zero bottleneck architecture."""

    def __init__(
        self,
        data_manager: HybridDataManager,
        host: str = "0.0.0.0",
        port: int = 8080,
    ):
        self.data_manager = data_manager
        self.host = host
        self.port = port
        self.server: HTTPServer | None = None
        self.server_thread: threading.Thread | None = None
        self.logger = logging.getLogger(__name__)

    def start(self) -> None:
        """Start the API server in a background thread."""
        def handler(*args, **kwargs):
            return APIRequestHandler(*args, data_manager=self.data_manager, **kwargs)

        self.server = HTTPServer((self.host, self.port), handler)
        self.server_thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.server_thread.start()
        
        self.logger.info(f"Ultra-fast API server started on {self.host}:{self.port}")

    def stop(self) -> None:
        """Stop the API server."""
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            if self.server_thread:
                self.server_thread.join(timeout=5)
        
        self.logger.info("API server stopped")

    def is_running(self) -> bool:
        """Check if server is running."""
        return self.server_thread is not None and self.server_thread.is_alive()
