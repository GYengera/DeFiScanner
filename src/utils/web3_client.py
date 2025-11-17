"""
Web3 Client - Handles all Ethereum blockchain interactions
"""

import asyncio
from typing import Optional, Dict, Any, List
from web3 import Web3, AsyncWeb3
from web3.providers import HTTPProvider, WebsocketProvider
from web3.exceptions import Web3Exception
from eth_utils import to_checksum_address
from loguru import logger


class Web3Client:
    """
    Async Web3 client for Ethereum interactions.
    Handles connection management, retries, and common blockchain operations.
    """

    def __init__(
        self,
        provider_url: str,
        websocket_url: Optional[str] = None,
        timeout: int = 30,
        max_retries: int = 3,
    ):
        """
        Initialize Web3 client with HTTP and optional WebSocket providers.

        Args:
            provider_url: HTTP provider URL (e.g., Infura, Alchemy)
            websocket_url: WebSocket provider URL for subscriptions
            timeout: Request timeout in seconds
            max_retries: Maximum number of retry attempts
        """
        self.provider_url = provider_url
        self.websocket_url = websocket_url
        self.timeout = timeout
        self.max_retries = max_retries

        # Initialize HTTP provider
        self.w3 = Web3(HTTPProvider(provider_url, request_kwargs={"timeout": timeout}))

        # Initialize WebSocket provider if URL provided
        self.w3_ws = None
        if websocket_url:
            self.w3_ws = Web3(WebsocketProvider(websocket_url))

        # Verify connection
        if not self.is_connected():
            logger.warning(f"Failed to connect to Web3 provider: {provider_url}")

    def is_connected(self) -> bool:
        """Check if connected to Ethereum node"""
        try:
            return self.w3.is_connected()
        except Exception as e:
            logger.error(f"Connection check failed: {e}")
            return False

    async def get_block_number(self) -> int:
        """Get the latest block number"""
        try:
            return await asyncio.to_thread(self.w3.eth.block_number)
        except Exception as e:
            logger.error(f"Failed to get block number: {e}")
            raise

    async def get_balance(self, address: str) -> int:
        """
        Get ETH balance for an address in wei.

        Args:
            address: Ethereum address

        Returns:
            Balance in wei
        """
        try:
            checksum_address = to_checksum_address(address)
            return await asyncio.to_thread(self.w3.eth.get_balance, checksum_address)
        except Exception as e:
            logger.error(f"Failed to get balance for {address}: {e}")
            raise

    async def call_contract(
        self,
        contract_address: str,
        abi: List[Dict[str, Any]],
        function_name: str,
        *args,
        **kwargs,
    ) -> Any:
        """
        Call a smart contract function (read-only).

        Args:
            contract_address: Contract address
            abi: Contract ABI
            function_name: Function to call
            *args: Function arguments
            **kwargs: Additional parameters

        Returns:
            Function result
        """
        try:
            checksum_address = to_checksum_address(contract_address)
            contract = self.w3.eth.contract(address=checksum_address, abi=abi)
            function = getattr(contract.functions, function_name)

            # Execute call
            result = await asyncio.to_thread(function(*args).call, **kwargs)
            return result

        except Exception as e:
            logger.error(
                f"Failed to call {function_name} on {contract_address}: {e}"
            )
            raise

    async def get_transaction_receipt(self, tx_hash: str) -> Dict[str, Any]:
        """
        Get transaction receipt.

        Args:
            tx_hash: Transaction hash

        Returns:
            Transaction receipt
        """
        try:
            return await asyncio.to_thread(
                self.w3.eth.get_transaction_receipt, tx_hash
            )
        except Exception as e:
            logger.error(f"Failed to get transaction receipt for {tx_hash}: {e}")
            raise

    async def get_gas_price(self) -> int:
        """
        Get current gas price in wei.

        Returns:
            Gas price in wei
        """
        try:
            return await asyncio.to_thread(self.w3.eth.gas_price)
        except Exception as e:
            logger.error(f"Failed to get gas price: {e}")
            raise

    async def estimate_gas(
        self, transaction: Dict[str, Any]
    ) -> int:
        """
        Estimate gas for a transaction.

        Args:
            transaction: Transaction parameters

        Returns:
            Estimated gas
        """
        try:
            return await asyncio.to_thread(self.w3.eth.estimate_gas, transaction)
        except Exception as e:
            logger.error(f"Failed to estimate gas: {e}")
            raise

    def to_wei(self, amount: float, unit: str = "ether") -> int:
        """Convert amount to wei"""
        return self.w3.to_wei(amount, unit)

    def from_wei(self, amount: int, unit: str = "ether") -> float:
        """Convert wei to other unit"""
        return float(self.w3.from_wei(amount, unit))

    async def get_token_balance(
        self, token_address: str, holder_address: str
    ) -> int:
        """
        Get ERC20 token balance.

        Args:
            token_address: Token contract address
            holder_address: Address holding the tokens

        Returns:
            Token balance
        """
        # Minimal ERC20 ABI for balanceOf
        erc20_abi = [
            {
                "constant": True,
                "inputs": [{"name": "_owner", "type": "address"}],
                "name": "balanceOf",
                "outputs": [{"name": "balance", "type": "uint256"}],
                "type": "function",
            }
        ]

        return await self.call_contract(
            token_address,
            erc20_abi,
            "balanceOf",
            to_checksum_address(holder_address),
        )

    async def get_token_decimals(self, token_address: str) -> int:
        """
        Get ERC20 token decimals.

        Args:
            token_address: Token contract address

        Returns:
            Token decimals
        """
        erc20_abi = [
            {
                "constant": True,
                "inputs": [],
                "name": "decimals",
                "outputs": [{"name": "", "type": "uint8"}],
                "type": "function",
            }
        ]

        return await self.call_contract(token_address, erc20_abi, "decimals")

    async def get_token_symbol(self, token_address: str) -> str:
        """
        Get ERC20 token symbol.

        Args:
            token_address: Token contract address

        Returns:
            Token symbol
        """
        erc20_abi = [
            {
                "constant": True,
                "inputs": [],
                "name": "symbol",
                "outputs": [{"name": "", "type": "string"}],
                "type": "function",
            }
        ]

        return await self.call_contract(token_address, erc20_abi, "symbol")

    def __repr__(self) -> str:
        return f"Web3Client(provider={self.provider_url}, connected={self.is_connected()})"
