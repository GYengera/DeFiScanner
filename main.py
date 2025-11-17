"""
DeFi Scanner - Main Entry Point

Demonstrates:
- Real-time DeFi monitoring
- AMM pool tracking
- Arbitrage detection
- Production-ready async Python
"""

import asyncio
import argparse
from loguru import logger

from src.utils.web3_client import Web3Client
from src.utils.config import config
from src.utils.logger import setup_logger
from src.amm.uniswap_monitor import UniswapMonitor
from src.amm.arbitrage_detector import ArbitrageDetector


# Popular Uniswap V2 pools for demonstration
DEMO_POOLS = {
    "USDC-WETH": "0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc",
    "WETH-USDT": "0x0d4a11d5EEaaC28EC3F61d100daF4d40471f1852",
    "DAI-WETH": "0xA478c2975Ab1Ea89e8196811F51A7B7Ade33eB11",
}


async def run_amm_monitor():
    """Run AMM pool monitoring demo"""
    logger.info("🚀 Starting AMM Monitor...")
    
    # Initialize Web3 client
    web3_client = Web3Client(
        provider_url=config.web3_provider_url,
        websocket_url=config.web3_provider_wss,
        timeout=config.request_timeout_seconds,
    )

    if not web3_client.is_connected():
        logger.error("Failed to connect to Ethereum node. Check your provider URL.")
        return

    logger.info(f"✅ Connected to Ethereum {config.ethereum_network}")
    logger.info(f"📊 Monitoring {len(DEMO_POOLS)} pools...")

    # Create monitor
    monitor = UniswapMonitor(web3_client)

    # Monitor pools
    pool_addresses = list(DEMO_POOLS.values())
    await monitor.monitor_pools(
        pool_addresses,
        interval_seconds=config.poll_interval_seconds,
        max_concurrent=config.max_concurrent_requests,
    )


async def run_arbitrage_detector():
    """Run arbitrage detection demo"""
    logger.info("🔍 Starting Arbitrage Detector...")
    
    # Initialize Web3 client
    web3_client = Web3Client(
        provider_url=config.web3_provider_url,
        timeout=config.request_timeout_seconds,
    )

    if not web3_client.is_connected():
        logger.error("Failed to connect to Ethereum node. Check your provider URL.")
        return

    logger.info(f"✅ Connected to Ethereum {config.ethereum_network}")

    # Create monitors for different DEXs
    # In a real implementation, you'd have monitors for Uniswap, SushiSwap, etc.
    uniswap_monitor = UniswapMonitor(web3_client, dex_name="uniswap_v2")
    
    # Note: For a full implementation, add SushiSwap monitor here
    # sushiswap_monitor = UniswapMonitor(web3_client, dex_name="sushiswap")

    monitors = {
        "uniswap": uniswap_monitor,
        # "sushiswap": sushiswap_monitor,
    }

    # Start monitoring pools in background
    pool_addresses = list(DEMO_POOLS.values())
    monitor_task = asyncio.create_task(
        uniswap_monitor.monitor_pools(
            pool_addresses,
            interval_seconds=config.poll_interval_seconds,
        )
    )

    # Give monitors time to collect data
    await asyncio.sleep(5)

    # Create arbitrage detector
    detector = ArbitrageDetector()

    # Monitor for opportunities
    await detector.monitor_opportunities(monitors, interval_seconds=5)


async def run_simple_demo():
    """Run a simple demonstration of core features"""
    logger.info("🎯 Starting Simple Demo...")
    
    # Initialize Web3 client
    web3_client = Web3Client(provider_url=config.web3_provider_url)

    if not web3_client.is_connected():
        logger.error("Failed to connect to Ethereum node.")
        logger.info("Please set WEB3_PROVIDER_URL in your .env file")
        return

    logger.info(f"✅ Connected to Ethereum!")
    
    # Get current block number
    block_number = await web3_client.get_block_number()
    logger.info(f"📦 Current block: {block_number}")

    # Demo: Get info from one pool
    pool_address = DEMO_POOLS["USDC-WETH"]
    logger.info(f"📊 Fetching info for USDC-WETH pool...")

    monitor = UniswapMonitor(web3_client)
    pool_info = await monitor.get_pool_info(pool_address)

    logger.info(f"✨ Pool Info:")
    logger.info(f"   Token Pair: {pool_info.token0_symbol}/{pool_info.token1_symbol}")
    logger.info(f"   Price: {pool_info.price:.6f} {pool_info.token1_symbol} per {pool_info.token0_symbol}")
    logger.info(f"   Reserve0: {pool_info.reserve0:,}")
    logger.info(f"   Reserve1: {pool_info.reserve1:,}")
    logger.info(f"   DEX: {pool_info.dex}")

    logger.info("\n✅ Demo completed successfully!")


def main():
    """Main entry point with CLI arguments"""
    parser = argparse.ArgumentParser(description="DeFi Scanner - Real-time DeFi monitoring")
    parser.add_argument(
        "--mode",
        choices=["amm", "arbitrage", "demo"],
        default="demo",
        help="Operation mode (default: demo)",
    )
    
    args = parser.parse_args()

    # Setup logger
    setup_logger()

    logger.info("=" * 60)
    logger.info("🌐 DeFi Scanner - Real-time DeFi Monitoring")
    logger.info("=" * 60)
    logger.info(f"Network: {config.ethereum_network}")
    logger.info(f"Provider: {config.web3_provider_url[:50]}...")
    logger.info("=" * 60)

    # Run selected mode
    try:
        if args.mode == "amm":
            asyncio.run(run_amm_monitor())
        elif args.mode == "arbitrage":
            asyncio.run(run_arbitrage_detector())
        else:
            asyncio.run(run_simple_demo())
    except KeyboardInterrupt:
        logger.info("\n👋 Shutting down gracefully...")
    except Exception as e:
        logger.exception(f"❌ Error: {e}")


if __name__ == "__main__":
    main()
