"""
Uniswap V2 Pool Monitor
Monitors Uniswap V2 pools for real-time price data
"""

import asyncio
from datetime import datetime
from typing import List, Dict, Optional
from loguru import logger

from ..utils.web3_client import Web3Client
from .models import PoolInfo


# Uniswap V2 Pair ABI - minimal interface for getReserves
UNISWAP_V2_PAIR_ABI = [
    {
        "constant": True,
        "inputs": [],
        "name": "getReserves",
        "outputs": [
            {"name": "reserve0", "type": "uint112"},
            {"name": "reserve1", "type": "uint112"},
            {"name": "blockTimestampLast", "type": "uint32"},
        ],
        "type": "function",
    },
    {
        "constant": True,
        "inputs": [],
        "name": "token0",
        "outputs": [{"name": "", "type": "address"}],
        "type": "function",
    },
    {
        "constant": True,
        "inputs": [],
        "name": "token1",
        "outputs": [{"name": "", "type": "address"}],
        "type": "function",
    },
]


class UniswapMonitor:
    """
    Monitor Uniswap V2 pools for real-time price updates.
    
    This class demonstrates:
    - AMM pool interaction
    - Price calculation from reserves
    - Async monitoring patterns
    - Real-time DeFi data processing
    """

    def __init__(self, web3_client: Web3Client, dex_name: str = "uniswap_v2"):
        """
        Initialize Uniswap monitor.

        Args:
            web3_client: Web3Client instance for blockchain interaction
            dex_name: Name of the DEX (default: "uniswap_v2")
        """
        self.web3_client = web3_client
        self.dex_name = dex_name
        self._pool_cache: Dict[str, PoolInfo] = {}

    async def get_pool_info(self, pool_address: str) -> PoolInfo:
        """
        Get current pool information including reserves and price.

        This demonstrates understanding of:
        - AMM constant product formula (x * y = k)
        - Reserve-based pricing
        - On-chain data retrieval

        Args:
            pool_address: Uniswap V2 pair address

        Returns:
            PoolInfo with current pool state
        """
        try:
            # Get current block number
            block_number = await self.web3_client.get_block_number()

            # Get reserves from pool contract
            reserves = await self.web3_client.call_contract(
                pool_address, UNISWAP_V2_PAIR_ABI, "getReserves"
            )

            reserve0, reserve1, _ = reserves

            # Get token addresses
            token0_address = await self.web3_client.call_contract(
                pool_address, UNISWAP_V2_PAIR_ABI, "token0"
            )
            token1_address = await self.web3_client.call_contract(
                pool_address, UNISWAP_V2_PAIR_ABI, "token1"
            )

            # Get token symbols (with error handling)
            try:
                token0_symbol = await self.web3_client.get_token_symbol(token0_address)
                token1_symbol = await self.web3_client.get_token_symbol(token1_address)
            except Exception as e:
                logger.warning(f"Failed to get token symbols: {e}")
                token0_symbol = token0_address[:8]
                token1_symbol = token1_address[:8]

            # Calculate price (token1 per token0)
            # Price = reserve1 / reserve0
            price = reserve1 / reserve0 if reserve0 > 0 else 0.0

            pool_info = PoolInfo(
                pool_address=pool_address,
                token0_address=token0_address,
                token1_address=token1_address,
                token0_symbol=token0_symbol,
                token1_symbol=token1_symbol,
                reserve0=reserve0,
                reserve1=reserve1,
                price=price,
                dex=self.dex_name,
                timestamp=datetime.now(),
                block_number=block_number,
            )

            # Update cache
            self._pool_cache[pool_address] = pool_info

            return pool_info

        except Exception as e:
            logger.error(f"Failed to get pool info for {pool_address}: {e}")
            raise

    async def monitor_pool(
        self, pool_address: str, interval_seconds: int = 1
    ) -> None:
        """
        Continuously monitor a single pool.

        Args:
            pool_address: Pool address to monitor
            interval_seconds: Polling interval
        """
        logger.info(f"Starting to monitor pool {pool_address}")

        while True:
            try:
                pool_info = await self.get_pool_info(pool_address)
                logger.info(
                    f"Pool {pool_info.token0_symbol}/{pool_info.token1_symbol}: "
                    f"Price = {pool_info.price:.6f}, "
                    f"Reserve0 = {pool_info.reserve0}, "
                    f"Reserve1 = {pool_info.reserve1}"
                )

                await asyncio.sleep(interval_seconds)

            except Exception as e:
                logger.error(f"Error monitoring pool {pool_address}: {e}")
                await asyncio.sleep(interval_seconds * 2)  # Back off on error

    async def monitor_pools(
        self,
        pool_addresses: List[str],
        interval_seconds: int = 1,
        max_concurrent: int = 10,
    ) -> None:
        """
        Monitor multiple pools concurrently.

        Demonstrates:
        - Concurrent async operations
        - Efficient multi-pool monitoring
        - Production-ready async patterns

        Args:
            pool_addresses: List of pool addresses to monitor
            interval_seconds: Polling interval
            max_concurrent: Maximum concurrent pool checks
        """
        logger.info(
            f"Starting to monitor {len(pool_addresses)} pools "
            f"with {max_concurrent} concurrent requests"
        )

        # Create semaphore to limit concurrency
        semaphore = asyncio.Semaphore(max_concurrent)

        async def monitor_with_limit(pool_address: str):
            async with semaphore:
                await self.monitor_pool(pool_address, interval_seconds)

        # Create tasks for all pools
        tasks = [monitor_with_limit(addr) for addr in pool_addresses]

        # Run all monitors concurrently
        await asyncio.gather(*tasks, return_exceptions=True)

    def get_cached_pool_info(self, pool_address: str) -> Optional[PoolInfo]:
        """
        Get cached pool information.

        Args:
            pool_address: Pool address

        Returns:
            Cached PoolInfo or None
        """
        return self._pool_cache.get(pool_address)

    def get_all_cached_pools(self) -> Dict[str, PoolInfo]:
        """Get all cached pool information"""
        return self._pool_cache.copy()
