"""
Configuration management using pydantic-settings
"""

from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    """
    Application configuration loaded from environment variables.
    Uses .env file for local development.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Web3 Provider
    web3_provider_url: str = Field(
        default="https://mainnet.infura.io/v3/YOUR_API_KEY",
        description="HTTP provider URL for Ethereum node",
    )
    web3_provider_wss: Optional[str] = Field(
        default=None,
        description="WebSocket provider URL for real-time subscriptions",
    )

    # Monitoring Settings
    poll_interval_seconds: int = Field(
        default=1, description="Interval between pool checks"
    )
    max_concurrent_requests: int = Field(
        default=50, description="Maximum concurrent Web3 requests"
    )
    request_timeout_seconds: int = Field(default=30, description="Request timeout")

    # Arbitrage Detection
    min_profit_threshold_usd: float = Field(
        default=10.0, description="Minimum profit threshold in USD"
    )
    min_profit_percentage: float = Field(
        default=0.5, description="Minimum profit percentage"
    )
    gas_price_gwei: int = Field(default=50, description="Gas price for calculations")
    gas_limit: int = Field(default=300000, description="Gas limit for transactions")

    # MEV Settings
    mempool_monitor_enabled: bool = Field(
        default=False, description="Enable mempool monitoring"
    )
    flashbots_relay_url: str = Field(
        default="https://relay.flashbots.net", description="Flashbots relay URL"
    )

    # Liquidation Settings
    aave_health_threshold: float = Field(
        default=1.05, description="Aave health factor threshold"
    )
    compound_health_threshold: float = Field(
        default=1.05, description="Compound health factor threshold"
    )

    # Logging
    log_level: str = Field(default="INFO", description="Logging level")
    log_file: str = Field(
        default="logs/defi_scanner.log", description="Log file path"
    )

    # Database
    database_url: str = Field(
        default="sqlite:///data/defi_scanner.db", description="Database URL"
    )

    # Network
    ethereum_network: str = Field(default="mainnet", description="Ethereum network")
    chain_id: int = Field(default=1, description="Chain ID")

    # Performance
    cache_ttl_seconds: int = Field(default=60, description="Cache TTL in seconds")
    rate_limit_calls_per_second: int = Field(
        default=10, description="Rate limit for API calls"
    )

    def is_testnet(self) -> bool:
        """Check if running on testnet"""
        return self.ethereum_network in ["goerli", "sepolia", "ropsten"]

    def is_mainnet(self) -> bool:
        """Check if running on mainnet"""
        return self.ethereum_network == "mainnet"


# Global config instance
config = Config()
