"""Main entry point for Acadiar Ultra-Fast Sports Data System.

Combines zero-credit WebSocket streams with minimal-credit API calls
for unbeatable real-time sports data with maximum efficiency.
"""
from __future__ import annotations

import asyncio
import argparse
import logging
import signal
import sys
from pathlib import Path

from acadiar.runtime.hybrid_data_manager import HybridDataManager
from acadiar.runtime.ultra_fast_api import UltraFastAPIServer


def setup_logging(level: str = "INFO") -> None:
    """Configure logging."""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('.evidence/system.log'),
        ]
    )


async def main_async(
    sportmicro_key: str,
    moneyline_key: str,
    api_host: str = "0.0.0.0",
    api_port: int = 8080,
    log_level: str = "INFO",
) -> None:
    """Main async entry point."""
    setup_logging(log_level)
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 60)
    logger.info("ACADIAR ULTRA-FAST SPORTS DATA SYSTEM - ENHANCED")
    logger.info("=" * 60)
    logger.info("Strategy: Hybrid Enhanced Architecture")
    logger.info("Primary: SportMicro WebSocket (0 ongoing credits)")
    logger.info("Secondary: MoneyLine API (enhanced 3,222 credit budget)")
    logger.info("Analytics: Advanced ML-like detection capabilities")
    logger.info("=" * 60)
    
    # Initialize hybrid data manager
    data_manager = HybridDataManager(
        sportmicro_api_key=sportmicro_key,
        moneyline_api_key=moneyline_key,
        evidence_dir=".evidence/hybrid",
    )
    
    # Start data streams
    await data_manager.start()
    
    # Start API server
    api_server = UltraFastAPIServer(
        data_manager=data_manager,
        host=api_host,
        port=api_port,
    )
    api_server.start()
    
    logger.info(f"System fully operational")
    logger.info(f"API endpoint: http://{api_host}:{api_port}")
    logger.info(f"Health check: http://{api_host}:{api_port}/api/health")
    logger.info(f"Live matches: http://{api_host}:{api_port}/api/matches/live")
    logger.info(f"Credit usage: http://{api_host}:{api_port}/api/credits")
    
    # Setup graceful shutdown
    shutdown_event = asyncio.Event()
    
    def signal_handler():
        logger.info("Shutdown signal received")
        shutdown_event.set()
    
    signal.signal(signal.SIGINT, lambda s, f: signal_handler())
    signal.signal(signal.SIGTERM, lambda s, f: signal_handler())
    
    # Main loop
    try:
        while not shutdown_event.is_set():
            await asyncio.sleep(1)
            
            # Periodic status logging
            if asyncio.get_event_loop().time() % 60 < 1:  # Every ~60 seconds
                metrics = data_manager.get_metrics()
                logger.info(f"System status - SportMicro: {metrics['sportmicro_websocket'].is_real_time}, "
                          f"MoneyLine requests: {data_manager.moneyline_requests}, "
                          f"Credits used: {data_manager.credits_used}/1000")
    
    finally:
        logger.info("Shutting down...")
        api_server.stop()
        await data_manager.stop()
        logger.info("System shutdown complete")


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Acadiar Ultra-Fast Sports Data System"
    )
    parser.add_argument(
        "--sportmicro-key",
        required=True,
        help="SportMicro API key for WebSocket streams"
    )
    parser.add_argument(
        "--moneyline-key",
        required=True,
        help="MoneyLine API key for odds data"
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="API server host (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8080,
        help="API server port (default: 8080)"
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level (default: INFO)"
    )
    
    args = parser.parse_args()
    
    try:
        asyncio.run(main_async(
            sportmicro_key=args.sportmicro_key,
            moneyline_key=args.moneyline_key,
            api_host=args.host,
            api_port=args.port,
            log_level=args.log_level,
        ))
    except KeyboardInterrupt:
        print("\nShutdown complete")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
