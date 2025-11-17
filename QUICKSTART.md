# DeFi Scanner - Quick Start Guide

Get started with DeFi Scanner in 5 minutes!

## 📋 Prerequisites

- Python 3.9 or higher
- Ethereum node access (Infura or Alchemy account)

## 🚀 Installation

### 1. Clone and Setup

```bash
cd /Volumes/workplace/DeFiScanner

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your Infura/Alchemy API key
# Get free API key from: https://infura.io or https://alchemy.com
```

Edit `.env`:
```env
WEB3_PROVIDER_URL=https://mainnet.infura.io/v3/YOUR_API_KEY_HERE
```

### 3. Run Demo

```bash
# Run simple demo (recommended for first run)
python main.py --mode demo

# Run AMM monitor
python main.py --mode amm

# Run arbitrage detector
python main.py --mode arbitrage
```

## 📊 What You'll See

### Demo Mode
```
🌐 DeFi Scanner - Real-time DeFi Monitoring
============================================================
Network: mainnet
Provider: https://mainnet.infura.io/v3/...
============================================================
🎯 Starting Simple Demo...
✅ Connected to Ethereum!
📦 Current block: 18500000
📊 Fetching info for USDC-WETH pool...
✨ Pool Info:
   Token Pair: USDC/WETH
   Price: 0.000500 WETH per USDC
   Reserve0: 100,000,000,000
   Reserve1: 50,000,000,000
   DEX: uniswap_v2
✅ Demo completed successfully!
```

## 🧪 Run Tests

```bash
# Install test dependencies (if not already)
pip install pytest pytest-asyncio pytest-cov

# Run tests
pytest

# Run with coverage
pytest --cov=src tests/
```

## 🛠️ Development

### Project Structure
```
DeFiScanner/
├── src/
│   ├── amm/              # AMM monitoring
│   ├── utils/            # Utilities
│   └── __init__.py
├── tests/                # Tests
├── main.py              # Entry point
└── requirements.txt     # Dependencies
```

### Adding New Features

1. **Add a new DEX monitor** (e.g., SushiSwap):
   - Create monitor class similar to `UniswapMonitor`
   - Use same pool interface
   - Add to arbitrage detector

2. **Add MEV detection**:
   - Implement in `src/mev/`
   - Monitor mempool via WebSocket
   - Detect sandwich opportunities

3. **Add liquidation monitoring**:
   - Implement in `src/liquidations/`
   - Monitor Aave/Compound
   - Calculate health factors

## 🐛 Troubleshooting

### "Failed to connect to Ethereum node"
- Check your API key in `.env`
- Verify you have internet connection
- Try a different provider (Alchemy, local node)

### "Module not found"
```bash
# Ensure you're in the virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Rate Limiting
- Infura free tier: 100,000 requests/day
- Add delays between requests
- Use caching to reduce calls

## 📚 Next Steps

1. **Learn DeFi**:
   - Read Uniswap V2 docs
   - Study AMM mechanics
   - Understand MEV

2. **Extend Features**:
   - Add more DEXs
   - Implement MEV detection
   - Add liquidation monitoring

3. **Optimize**:
   - Add caching
   - Optimize gas calculations
   - Use WebSockets for real-time

## 🔗 Resources

- [Uniswap V2 Docs](https://docs.uniswap.org/protocol/V2/introduction)
- [web3.py Docs](https://web3py.readthedocs.io/)
- [Ethereum Book](https://github.com/ethereumbook/ethereumbook)

## 💡 Tips

- Start with demo mode to verify setup
- Use testnet for experiments (Sepolia, Goerli)
- Monitor gas prices before executing trades
- Always test with small amounts first

---

Happy DeFi building! 🚀
