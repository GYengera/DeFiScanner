"""
Arbitrage Opportunity Detector
Detects price discrepancies across multiple DEXs
"""

import asyncio
from datetime import datetime
from typing import List, Optional, Dict
from loguru import logger

from ..utils.config import config
from .models import PoolInfo, ArbitrageOpportunity


class ArbitrageDetector:
    """
    Detect arbitrage opportunities across multiple DEXs.
    
    This demonstrates understanding of:
    - Cross-DEX price comparison
    - Arbitrage opportunity calculation
    - Gas cost estimation
    - Profitability analysis
    """

    def __init__(
        self,
        min_profit_usd: float = None,
        min_profit_percentage: float = None,
    ):
        """
        Initialize arbitrage detector.

        Args:
            min_profit_usd: Minimum profit threshold in USD
            min_profit_percentage: Minimum profit percentage threshold
        """
        self.min_profit_usd = min_profit_usd or config.min_profit_threshold_usd
        self.min_profit_percentage = (
            min_profit_percentage or config.min_profit_percentage
        )

    def calculate_arbitrage(
        self,
        pool1: PoolInfo,
        pool2: PoolInfo,
        trade_amount_usd: float = 1000.0,
    ) -> Optional[ArbitrageOpportunity]:
        """
        Calculate arbitrage opportunity between two pools.

        This demonstrates:
        - Price comparison logic
        - Profit calculation
        - Arbitrage opportunity detection

        Args:
            pool1: First pool information
            pool2: Second pool information
            trade_amount_usd: Trade amount in USD for profit calculation

        Returns:
            ArbitrageOpportunity if profitable, None otherwise
        """
        # Ensure pools are for the same token pair
        if not self._same_token_pair(pool1, pool2):
            return None

        # Calculate price difference
        price_diff = abs(pool1.price - pool2.price)
        avg_price = (pool1.price + pool2.price) / 2
        profit_percentage = (price_diff / avg_price) * 100

        # Check if meets minimum threshold
        if profit_percentage < self.min_profit_percentage:
            return None

        # Determine buy and sell pools
        if pool1.price < pool2.price:
            buy_pool, sell_pool = pool1, pool2
        else:
            buy_pool, sell_pool = pool2, pool1

        # Calculate profit in USD
        # Simplified calculation: (sell_price - buy_price) / buy_price * trade_amount
        profit_usd = (profit_percentage / 100) * trade_amount_usd

        # Estimate gas cost (simplified)
        estimated_gas_cost = self._estimate_gas_cost()

        # Check if profitable after gas
        if profit_usd - estimated_gas_cost < self.min_profit_usd:
            return None

        opportunity = ArbitrageOpportunity(
            token0_symbol=buy_pool.token0_symbol,
            token1_symbol=buy_pool.token1_symbol,
            buy_dex=buy_pool.dex,
            sell_dex=sell_pool.dex,
            buy_price=buy_pool.price,
            sell_price=sell_pool.price,
            profit_percentage=profit_percentage,
            profit_usd=profit_usd,
            buy_pool_address=buy_pool.pool_address,
            sell_pool_address=sell_pool.pool_address,
            timestamp=datetime.now(),
            estimated_gas_cost=estimated_gas_cost,
        )

        logger.info(f"Arbitrage opportunity found: {opportunity}")
        return opportunity

    def detect_opportunities(
        self,
        pools: List[PoolInfo],
        trade_amount_usd: float = 1000.0,
    ) -> List[ArbitrageOpportunity]:
        """
        Detect all arbitrage opportunities from a list of pools.

        Args:
            pools: List of pool information
            trade_amount_usd: Trade amount in USD

        Returns:
            List of profitable arbitrage opportunities
        """
        opportunities = []

        # Group pools by token pair
        pools_by_pair: Dict[tuple, List[PoolInfo]] = {}
        for pool in pools:
            pair = self._normalize_token_pair(pool)
            if pair not in pools_by_pair:
                pools_by_pair[pair] = []
            pools_by_pair[pair].append(pool)

        # Compare all pools for each token pair
        for pair, pair_pools in pools_by_pair.items():
            if len(pair_pools) < 2:
                continue

            for i in range(len(pair_pools)):
                for j in range(i + 1, len(pair_pools)):
                    opportunity = self.calculate_arbitrage(
                        pair_pools[i], pair_pools[j], trade_amount_usd
                    )
                    if opportunity:
                        opportunities.append(opportunity)

        return opportunities

    async def monitor_opportunities(
        self,
        pool_monitors: Dict[str, any],  # Dict of pool addresses to monitors
        interval_seconds: int = 5,
    ) -> None:
        """
        Continuously monitor for arbitrage opportunities.

        Args:
            pool_monitors: Dictionary mapping DEX names to monitor instances
            interval_seconds: Check interval
        """
        logger.info("Starting arbitrage opportunity monitoring...")

        while True:
            try:
                # Collect all cached pool data
                all_pools = []
                for monitor in pool_monitors.values():
                    all_pools.extend(monitor.get_all_cached_pools().values())

                # Detect opportunities
                opportunities = self.detect_opportunities(all_pools)

                if opportunities:
                    logger.info(f"Found {len(opportunities)} arbitrage opportunities")
                    for opp in opportunities:
                        logger.info(opp)
                else:
                    logger.debug("No arbitrage opportunities found")

                await asyncio.sleep(interval_seconds)

            except Exception as e:
                logger.error(f"Error detecting opportunities: {e}")
                await asyncio.sleep(interval_seconds * 2)

    def _same_token_pair(self, pool1: PoolInfo, pool2: PoolInfo) -> bool:
        """Check if two pools are for the same token pair"""
        pair1 = self._normalize_token_pair(pool1)
        pair2 = self._normalize_token_pair(pool2)
        return pair1 == pair2

    def _normalize_token_pair(self, pool: PoolInfo) -> tuple:
        """Normalize token pair for comparison (order doesn't matter)"""
        tokens = sorted([pool.token0_address.lower(), pool.token1_address.lower()])
        return tuple(tokens)

    def _estimate_gas_cost(self) -> float:
        """
        Estimate gas cost for arbitrage transaction.

        Simplified calculation using config values.
        Real implementation would query actual gas prices and estimate execution cost.

        Returns:
            Estimated gas cost in USD
        """
        # Simplified: gas_limit * gas_price * ETH_price
        # Assume ETH = $2000 for demo
        eth_price = 2000.0
        gas_cost_eth = (config.gas_limit * config.gas_price_gwei) / 1e9
        gas_cost_usd = gas_cost_eth * eth_price

        return gas_cost_usd
