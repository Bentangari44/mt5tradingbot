# Quick Start Guide

Get your forex bots running in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Configure Trading Bot

Open `forex_trading_bot.py` and find the `main()` function at the bottom.

Replace these values:
```python
MT5_LOGIN = 12345678              # Your MT5 account number
MT5_PASSWORD = "your_password"     # Your MT5 password
MT5_SERVER = "YourBroker-Server"   # Your broker's server
```

Optional - Adjust trading settings:
```python
config = {
    'symbol': 'EURUSD',           # What to trade
    'lot_size': 0.01,             # Position size (start small!)
    'strategy': 'sma_crossover',  # Trading strategy
}
```

## Step 3: Run Trading Bot

```bash
python forex_trading_bot.py
```

You should see:
```
Connected to MT5 account 12345678
Account balance: $10000.00
Trading bot started - Symbol: EURUSD, Strategy: sma_crossover
```

Stop with `Ctrl+C`

## Step 4: Configure Alert Bot

Open `forex_alert_bot.py` and scroll to the `main()` function.

Choose what pairs to monitor:
```python
'symbols': ['EURUSD', 'GBPUSD', 'USDJPY'],
```

Choose alert methods (console is enabled by default):
```python
'alert_methods': ['console'],  # Can add: 'email', 'telegram', 'discord'
```

## Step 5: Run Alert Bot

```bash
python forex_alert_bot.py
```

You should see:
```
Connected to MT5 for market monitoring
Alert bot started - Monitoring: EURUSD, GBPUSD, USDJPY
Checking markets... 14:30:15
```

Stop with `Ctrl+C`

## That's It!

You're now running automated forex trading and alert bots!

### Next Steps

1. **Monitor the logs**: Check `.log` files for detailed information
2. **Test on demo**: Always test with demo account first
3. **Customize**: Adjust settings based on your needs
4. **Add notifications**: Set up email/Telegram/Discord for alerts

### Common Issues

**Can't connect to MT5?**
- Make sure MetaTrader 5 is installed and running
- Check your account credentials
- Verify your broker server name

**No trades happening?**
- Markets might be closed (weekends)
- Strategy conditions not met yet
- Check the log files for details

**Alerts not showing?**
- Markets might be stable (no alerts triggered)
- Check your symbol names are correct
- Review the log file

### Need Help?

Read the full `README.md` for:
- Detailed configuration options
- Setting up email/Telegram/Discord
- Understanding strategies
- Risk management tips
- Troubleshooting guide

**Remember**: Always test on demo accounts first! 🎯
