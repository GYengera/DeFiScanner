"""
Tests for Uniswap Monitor

Demonstrates testing async code and DeFi components
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime

from src.amm.uniswap_monitor import UniswapMonitor
from src.amm.models import PoolInfo


@pytest.fixture
def mock_web3_client():
    """Mock Web3Client for testing"""
    client = Mock()
    client.get_block_number = AsyncMock(return_value=12345678)
    client.call_contract = AsyncMock()
    client.get_token_symbol = AsyncMock()
    return client


@pytest.fixture
def sample_pool_address():
    """Sample Uniswap V2 pool address"""
    return "0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc"


@pytest.mark.asyncio
async def test_get_pool_info(mock_web3_client, sample_pool_address):
    """Test fetching pool information"""
    # Setup mock responses
    mock_web3_client.call_contract.side_effect = [
        (1000000000000, 2000000000000, 1234567890),  # getReserves
        "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # token0
        "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",  # token1
    ]
    mock_web3_client.get_token_symbol.side_effect = ["USDC", "WETH"]

    # Create monitor
    monitor = UniswapMonitor(mock_web3_client)

    # Get pool info
    pool_info = await monitor.get_pool_info(sample_pool_address)

    # Assertions
    assert isinstance(pool_info, PoolInfo)
    assert pool_info.pool_address == sample_pool_address
    assert pool_info.token0_symbol == "USDC"
    assert pool_info.token1_symbol == "WETH"
    assert pool_info.reserve0 == 1000000000000
    assert pool_info.reserve1 == 2000000000000
    assert pool_info.price == 2.0  # reserve1 / reserve0
    assert pool_info.dex == "uniswap_v2"


@pytest.mark.asyncio
async def test_get_pool_info_caching(mock_web3_client, sample_pool_address):
    """Test that pool info is cached"""
    # Setup mock
    mock_web3_client.call_contract.side_effect = [
        (1000000000000, 2000000000000, 1234567890),
        "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
        "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
    ]
    mock_web3_client.get_token_symbol.side_effect = ["USDC", "WETH"]

    monitor = UniswapMonitor(mock_web3_client)

    # Get pool info
    await monitor.get_pool_info(sample_pool_address)

    # Check cache
    cached = monitor.get_cached_pool_info(sample_pool_address)
    assert cached is not None
    assert cached.token0_symbol == "USDC"


@pytest.mark.asyncio
async def test_price_calculation():
    """Test price calculation from reserves"""
    mock_client = Mock()
    mock_client.get_block_number = AsyncMock(return_value=12345678)
    mock_client.call_contract = AsyncMock()
    mock_client.get_token_symbol = AsyncMock()

    # Setup: reserve0 = 1000, reserve1 = 3000
    # Expected price = 3000 / 1000 = 3.0
    mock_client.call_contract.side_effect = [
        (1000, 3000, 1234567890),
        "0xTokenA",
        "0xTokenB",
    ]
    mock_client.get_token_symbol.side_effect = ["TokenA", "TokenB"]

    monitor = UniswapMonitor(mock_client)
    pool_info = await monitor.get_pool_info("0xPoolAddress")

    assert pool_info.price == 3.0


def test_monitor_initialization(mock_web3_client):
    """Test monitor initialization"""
    monitor = UniswapMonitor(mock_web3_client, dex_name="test_dex")

    assert monitor.web3_client == mock_web3_client
    assert monitor.dex_name == "test_dex"
    assert len(monitor._pool_cache) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
