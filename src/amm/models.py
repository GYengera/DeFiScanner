"""
Data models for AMM monitoring
"""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class PoolInfo:
    """Information about an AMM liquidity pool"""

    pool_address: str
    token0_address: str
    token1_address: str
    token0_symbol: str
    token1_symbol: str
    reserve0: int
    reserve1: int
    price: float  # token1 per token0
    dex: str  # e.g., "uniswap_v2", "sushiswap"
    timestamp: datetime
    block_number: int

    def __repr__(self) -> str:
        return (
            f"PoolInfo({self.token0_symbol}/{self.token1_symbol} "
            f"on {self.dex}, price={self.price:.6f})"
        )


@dataclass
class ArbitrageOpportunity:
    """Detected arbitrage opportunity between DEXs"""

    token0_symbol: str
    token1_symbol: str
    buy_dex: str
    sell_dex: str
    buy_price: float
    sell_price: float
    profit_percentage: float
    profit_usd: float
    buy_pool_address: str
    sell_pool_address: str
    timestamp: datetime
    estimated_gas_cost: Optional[float] = None

    @property
    def is_profitable_after_gas(self) -> bool:
        """Check if opportunity is profitable after gas costs"""
        if self.estimated_gas_cost is None:
            return True
        return self.profit_usd > self.estimated_gas_cost

    def __repr__(self) -> str:
        return (
            f"ArbitrageOpportunity({self.token0_symbol}/{self.token1_symbol}: "
            f"Buy {self.buy_dex} @ {self.buy_price:.6f}, "
            f"Sell {self.sell_dex} @ {self.sell_price:.6f}, "
            f"Profit: ${self.profit_usd:.2f} ({self.profit_percentage:.2f}%))"
        )
