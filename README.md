# Forex Trading Bots

Complete forex trading system with two powerful bots:
1. **Trading Bot** - Automated trading with multiple strategies
2. **Alert Bot** - Real-time market monitoring and notifications

## Features

### Trading Bot (`forex_trading_bot.py`)
- ✅ **Multiple Trading Strategies**:
  - SMA Crossover (20/50 periods)
  - RSI (Relative Strength Index)
  - MACD (Moving Average Convergence Divergence)
- ✅ **Advanced Risk Management**:
  - Position sizing based on account risk
  - Stop loss and take profit automation
  - Daily loss limits (default 5%)
  - Risk per trade limits (default 2%)
- ✅ **Automated Execution**:
  - Automatic trade entry and exit
  - Multiple timeframe support
  - Magic number tracking
- ✅ **Comprehensive Logging**:
  - All trades logged to file
  - Real-time console output

### Alert Bot (`forex_alert_bot.py`)
- ✅ **Multi-Currency Monitoring**: Track multiple forex pairs simultaneously
- ✅ **Technical Indicators**:
  - SMA crossovers (Golden/Death Cross)
  - RSI overbought/oversold levels
  - MACD crossover signals
  - Bollinger Bands touches
- ✅ **Price Action Alerts**:
  - Support/resistance breakouts
  - Candlestick patterns (Doji, Engulfing)
  - Volatility spikes (ATR)
- ✅ **Multiple Notification Methods**:
  - Console output
  - Email notifications
  - Telegram messages
  - Discord webhooks
- ✅ **Smart Alert Management**: Anti-spam with cooldown periods

## Installation

### Prerequisites
- Python 3.8 or higher
- MetaTrader 5 platform installed
- Active forex trading account (demo or live)

### Setup Steps

1. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

2. **Install MetaTrader 5**:
   - Download from your broker's website
   - Install and set up your trading account
   - Note your account credentials

3. **Configure the bots**:
   - Edit the configuration sections in each bot file
   - Add your MT5 credentials
   - Customize trading parameters

## Configuration

### Trading Bot Configuration

Open `forex_trading_bot.py` and modify the `config` dictionary in the `main()` function:

```python
config = {
    'symbol': 'EURUSD',              # Trading pair
    'timeframe': mt5.TIMEFRAME_M15,  # Chart timeframe
    'lot_size': 0.01,                # Position size
    'max_risk_per_trade': 0.02,      # 2% risk per trade
    'max_daily_loss': 0.05,          # 5% max daily loss
    'strategy': 'sma_crossover',     # Trading strategy
    'magic_number': 123456,          # Unique identifier
}

# MT5 Credentials
MT5_LOGIN = 12345678                 # Your account number
MT5_PASSWORD = "your_password"       # Your password
MT5_SERVER = "YourBroker-Server"     # Broker server
```

**Available Strategies**:
- `'sma_crossover'` - Simple Moving Average crossover (20/50)
- `'rsi'` - RSI-based mean reversion
- `'macd'` - MACD crossover signals

**Timeframe Options**:
- `mt5.TIMEFRAME_M1` - 1 minute
- `mt5.TIMEFRAME_M5` - 5 minutes
- `mt5.TIMEFRAME_M15` - 15 minutes
- `mt5.TIMEFRAME_M30` - 30 minutes
- `mt5.TIMEFRAME_H1` - 1 hour
- `mt5.TIMEFRAME_H4` - 4 hours
- `mt5.TIMEFRAME_D1` - 1 day

### Alert Bot Configuration

Open `forex_alert_bot.py` and modify the `config` dictionary:

```python
config = {
    'symbols': ['EURUSD', 'GBPUSD', 'USDJPY'],  # Pairs to monitor
    'timeframe': mt5.TIMEFRAME_M15,              # Chart timeframe
    'check_interval': 60,                        # Check every 60 seconds
    
    # Choose your alert methods
    'alert_methods': ['console'],  # Add: 'email', 'telegram', 'discord'
    
    # Email setup (optional)
    'email_config': {
        'from_email': 'your_email@gmail.com',
        'to_email': 'recipient@gmail.com',
        'password': 'your_app_password',      # Use app-specific password
        'smtp_server': 'smtp.gmail.com',
        'smtp_port': 587
    },
    
    # Telegram setup (optional)
    'telegram_config': {
        'bot_token': 'YOUR_BOT_TOKEN',         # From @BotFather
        'chat_id': 'YOUR_CHAT_ID'              # Your Telegram chat ID
    },
    
    # Discord setup (optional)
    'discord_config': {
        'webhook_url': 'YOUR_WEBHOOK_URL'      # From Discord channel settings
    },
}
```

## Usage

### Running the Trading Bot

**Basic usage**:
```bash
python forex_trading_bot.py
```

The bot will:
1. Connect to your MT5 account
2. Monitor the market based on your chosen strategy
3. Execute trades automatically when signals are detected
4. Manage positions with stop loss and take profit
5. Stop trading if daily loss limit is reached

**To stop the bot**: Press `Ctrl+C`

### Running the Alert Bot

**Basic usage**:
```bash
python forex_alert_bot.py
```

The bot will:
1. Connect to MT5 for market data
2. Monitor all configured currency pairs
3. Check for various technical conditions
4. Send alerts through your chosen notification methods
5. Continue monitoring until you stop it

**To stop the bot**: Press `Ctrl+C`

## Setting Up Notifications

### Email Alerts

1. **Gmail Setup**:
   - Enable 2-factor authentication on your Google account
   - Generate an app-specific password:
     - Go to Google Account → Security → 2-Step Verification → App passwords
     - Create a new app password
   - Use this password in the `email_config`

### Telegram Alerts

1. **Create a Telegram bot**:
   - Open Telegram and search for `@BotFather`
   - Send `/newbot` and follow instructions
   - Save your bot token

2. **Get your chat ID**:
   - Search for `@userinfobot` in Telegram
   - Start a chat and it will send you your chat ID
   - Or send a message to your bot and visit:
     `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`

3. **Update the config** with your bot token and chat ID

### Discord Alerts

1. **Create a webhook**:
   - Open your Discord server
   - Go to Server Settings → Integrations → Webhooks
   - Click "New Webhook"
   - Choose a channel and copy the webhook URL

2. **Update the config** with your webhook URL

## Alert Types

The Alert Bot monitors for the following conditions:

### Technical Indicators
- **SMA Crossover**: Golden Cross (bullish) and Death Cross (bearish)
- **RSI**: Oversold (<30) and Overbought (>70)
- **MACD**: Bullish and bearish crossovers
- **Bollinger Bands**: Price touching upper/lower bands

### Price Action
- **Breakouts**: Price breaking above resistance or below support
- **Candlestick Patterns**: Doji, Bullish/Bearish Engulfing

### Market Conditions
- **Volatility Spikes**: ATR 50% above average

## Risk Management

### Trading Bot Safety Features

1. **Position Sizing**: Automatically calculated based on:
   - Account balance
   - Risk per trade percentage
   - Stop loss distance

2. **Stop Loss**: Every trade has automatic stop loss
   - Default: 50 pips
   - Take profit: 100 pips (1:2 risk-reward)

3. **Daily Loss Limit**: Bot stops trading if:
   - Daily loss reaches 5% of account balance (configurable)
   - Prevents catastrophic losses

4. **One Position at a Time**: 
   - Only opens new positions when no existing position
   - Prevents overtrading

## Logs

Both bots create detailed log files:
- `forex_trading_bot.log` - All trading activity
- `forex_alert_bot.log` - All monitoring activity

Check these files for:
- Trade execution details
- Errors and warnings
- System status

## Important Notes

### Demo Trading First
⚠️ **Always test on a demo account first!**
- Get familiar with the bot behavior
- Verify your strategy performance
- Test risk management settings

### Market Hours
- Forex markets are open 24/5 (Monday-Friday)
- Best liquidity during London and New York sessions
- Avoid trading during major news events initially

### Broker Compatibility
- Works with any MT5-compatible broker
- Ensure your broker allows automated trading (Expert Advisors)
- Check minimum lot sizes and spreads

### System Requirements
- Stable internet connection
- Computer can be on 24/7 or use VPS
- For VPS: Ubuntu or Windows Server recommended

## Troubleshooting

### "MT5 initialization failed"
- Ensure MetaTrader 5 is installed
- Check MT5 is running
- Verify account credentials

### "Failed to get historical data"
- Check internet connection
- Verify symbol name is correct
- Ensure market is open

### No trades being executed
- Check if market is open
- Verify strategy settings
- Review log files for errors
- Ensure account has sufficient balance

### Alerts not sending
- Verify notification credentials
- Check internet connection
- Review log file for specific errors

## Advanced Customization

### Creating Custom Strategies

You can add your own trading strategies to the Trading Bot:

```python
def calculate_custom_signals(self, df: pd.DataFrame) -> str:
    """Your custom strategy logic"""
    # Add your indicators
    # Return 'BUY', 'SELL', or 'HOLD'
    pass

# Then update the get_trading_signal() method
```

### Adding Custom Alerts

Add new alert conditions to the Alert Bot:

```python
def check_custom_condition(self, symbol: str, df: pd.DataFrame) -> Optional[Dict]:
    """Your custom alert logic"""
    # Check your condition
    # Return alert dict if condition met
    pass

# Then call it in monitor_symbol()
```

## Best Practices

1. **Start Small**: Begin with minimum lot sizes
2. **Test Thoroughly**: Use demo accounts for weeks/months
3. **Monitor Regularly**: Check bot performance daily
4. **Keep Logs**: Review log files for patterns
5. **Stay Updated**: Update dependencies regularly
6. **Backup Config**: Save your configuration files
7. **Risk Management**: Never risk more than you can afford to lose

## Disclaimer

⚠️ **IMPORTANT**: 
- Forex trading carries substantial risk
- Past performance doesn't guarantee future results
- These bots are for educational purposes
- Always trade responsibly
- Never invest more than you can afford to lose
- Consider seeking advice from a financial advisor

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review log files for error messages
3. Test on demo account first
4. Verify all configuration settings

## License

This software is provided as-is for educational purposes. Use at your own risk.

---

**Happy Trading! 📈**

Remember: The best traders are disciplined, patient, and never stop learning.
