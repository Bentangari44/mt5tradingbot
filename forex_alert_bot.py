"""
Forex Trading Alert Bot
Monitors forex markets and sends trading alerts based on various conditions
"""

import MetaTrader5 as mt5
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import logging
from typing import Dict, List, Optional
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests
import json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('forex_alert_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class AlertBot:
    """Trading alert bot for monitoring and notifications"""
    
    def __init__(self, config: Dict):
        """
        Initialize the alert bot
        
        Args:
            config: Dictionary with bot configuration
        """
        self.config = config
        self.symbols = config.get('symbols', ['EURUSD', 'GBPUSD', 'USDJPY'])
        self.timeframe = config.get('timeframe', mt5.TIMEFRAME_M15)
        self.check_interval = config.get('check_interval', 60)  # seconds
        
        # Alert settings
        self.alert_methods = config.get('alert_methods', ['console'])  # Options: 'console', 'email', 'telegram', 'discord'
        self.email_config = config.get('email_config', {})
        self.telegram_config = config.get('telegram_config', {})
        self.discord_config = config.get('discord_config', {})
        
        # Alert conditions
        self.enable_price_alerts = config.get('enable_price_alerts', True)
        self.enable_indicator_alerts = config.get('enable_indicator_alerts', True)
        self.enable_pattern_alerts = config.get('enable_pattern_alerts', True)
        self.enable_volatility_alerts = config.get('enable_volatility_alerts', True)
        
        self.is_running = False
        self.last_alerts = {}  # Track last alert time for each symbol to avoid spam
    
    def connect(self, login: int = None, password: str = None, server: str = None) -> bool:
        """Connect to MetaTrader 5 (can work without login for market watch)"""
        if not mt5.initialize():
            logger.error(f"MT5 initialization failed: {mt5.last_error()}")
            return False
        
        if login and password and server:
            authorized = mt5.login(login, password=password, server=server)
            if not authorized:
                logger.warning(f"Could not login to MT5: {mt5.last_error()}")
                logger.info("Continuing with market watch only")
        
        logger.info("Connected to MT5 for market monitoring")
        return True
    
    def disconnect(self):
        """Disconnect from MetaTrader 5"""
        mt5.shutdown()
        logger.info("Disconnected from MT5")
    
    def get_historical_data(self, symbol: str, bars: int = 200) -> Optional[pd.DataFrame]:
        """Fetch historical price data for a symbol"""
        rates = mt5.copy_rates_from_pos(symbol, self.timeframe, 0, bars)
        if rates is None or len(rates) == 0:
            logger.warning(f"Failed to get historical data for {symbol}")
            return None
        
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        return df
    
    def check_price_breakout(self, symbol: str, df: pd.DataFrame) -> Optional[Dict]:
        """Check for price breakouts above/below support/resistance"""
        if len(df) < 50:
            return None
        
        # Calculate 50-period high and low
        high_50 = df['high'].rolling(window=50).max()
        low_50 = df['low'].rolling(window=50).min()
        
        current_price = df['close'].iloc[-1]
        resistance = high_50.iloc[-2]
        support = low_50.iloc[-2]
        
        # Check for breakout
        if current_price > resistance:
            return {
                'type': 'BREAKOUT_UP',
                'symbol': symbol,
                'price': current_price,
                'level': resistance,
                'message': f"{symbol}: Bullish breakout! Price {current_price:.5f} broke above resistance {resistance:.5f}"
            }
        elif current_price < support:
            return {
                'type': 'BREAKOUT_DOWN',
                'symbol': symbol,
                'price': current_price,
                'level': support,
                'message': f"{symbol}: Bearish breakout! Price {current_price:.5f} broke below support {support:.5f}"
            }
        
        return None
    
    def check_sma_crossover(self, symbol: str, df: pd.DataFrame) -> Optional[Dict]:
        """Check for SMA crossover signals"""
        if len(df) < 50:
            return None
        
        df['sma_20'] = df['close'].rolling(window=20).mean()
        df['sma_50'] = df['close'].rolling(window=50).mean()
        
        current_fast = df['sma_20'].iloc[-1]
        current_slow = df['sma_50'].iloc[-1]
        prev_fast = df['sma_20'].iloc[-2]
        prev_slow = df['sma_50'].iloc[-2]
        
        # Bullish crossover
        if prev_fast <= prev_slow and current_fast > current_slow:
            return {
                'type': 'SMA_CROSS_BULLISH',
                'symbol': symbol,
                'price': df['close'].iloc[-1],
                'message': f"{symbol}: Golden Cross! 20 SMA crossed above 50 SMA - Bullish signal"
            }
        # Bearish crossover
        elif prev_fast >= prev_slow and current_fast < current_slow:
            return {
                'type': 'SMA_CROSS_BEARISH',
                'symbol': symbol,
                'price': df['close'].iloc[-1],
                'message': f"{symbol}: Death Cross! 20 SMA crossed below 50 SMA - Bearish signal"
            }
        
        return None
    
    def check_rsi_extremes(self, symbol: str, df: pd.DataFrame) -> Optional[Dict]:
        """Check for RSI overbought/oversold conditions"""
        if len(df) < 14:
            return None
        
        # Calculate RSI
        period = 14
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        current_rsi = rsi.iloc[-1]
        current_price = df['close'].iloc[-1]
        
        if current_rsi < 30:
            return {
                'type': 'RSI_OVERSOLD',
                'symbol': symbol,
                'price': current_price,
                'rsi': current_rsi,
                'message': f"{symbol}: RSI Oversold at {current_rsi:.1f} - Potential buy opportunity"
            }
        elif current_rsi > 70:
            return {
                'type': 'RSI_OVERBOUGHT',
                'symbol': symbol,
                'price': current_price,
                'rsi': current_rsi,
                'message': f"{symbol}: RSI Overbought at {current_rsi:.1f} - Potential sell opportunity"
            }
        
        return None
    
    def check_macd_signals(self, symbol: str, df: pd.DataFrame) -> Optional[Dict]:
        """Check for MACD crossover signals"""
        if len(df) < 26:
            return None
        
        # Calculate MACD
        ema_12 = df['close'].ewm(span=12, adjust=False).mean()
        ema_26 = df['close'].ewm(span=26, adjust=False).mean()
        macd = ema_12 - ema_26
        signal = macd.ewm(span=9, adjust=False).mean()
        
        current_macd = macd.iloc[-1]
        current_signal = signal.iloc[-1]
        prev_macd = macd.iloc[-2]
        prev_signal = signal.iloc[-2]
        
        # Bullish crossover
        if prev_macd <= prev_signal and current_macd > current_signal:
            return {
                'type': 'MACD_BULLISH',
                'symbol': symbol,
                'price': df['close'].iloc[-1],
                'message': f"{symbol}: MACD Bullish Crossover - Buy signal"
            }
        # Bearish crossover
        elif prev_macd >= prev_signal and current_macd < current_signal:
            return {
                'type': 'MACD_BEARISH',
                'symbol': symbol,
                'price': df['close'].iloc[-1],
                'message': f"{symbol}: MACD Bearish Crossover - Sell signal"
            }
        
        return None
    
    def check_bollinger_bands(self, symbol: str, df: pd.DataFrame) -> Optional[Dict]:
        """Check for Bollinger Bands signals"""
        if len(df) < 20:
            return None
        
        # Calculate Bollinger Bands
        period = 20
        std = 2
        
        df['sma'] = df['close'].rolling(window=period).mean()
        df['std'] = df['close'].rolling(window=period).std()
        df['upper_band'] = df['sma'] + (df['std'] * std)
        df['lower_band'] = df['sma'] - (df['std'] * std)
        
        current_price = df['close'].iloc[-1]
        upper = df['upper_band'].iloc[-1]
        lower = df['lower_band'].iloc[-1]
        
        if current_price >= upper:
            return {
                'type': 'BB_UPPER',
                'symbol': symbol,
                'price': current_price,
                'message': f"{symbol}: Price touching upper Bollinger Band at {current_price:.5f} - Overbought"
            }
        elif current_price <= lower:
            return {
                'type': 'BB_LOWER',
                'symbol': symbol,
                'price': current_price,
                'message': f"{symbol}: Price touching lower Bollinger Band at {current_price:.5f} - Oversold"
            }
        
        return None
    
    def check_volatility_spike(self, symbol: str, df: pd.DataFrame) -> Optional[Dict]:
        """Check for unusual volatility spikes"""
        if len(df) < 20:
            return None
        
        # Calculate ATR (Average True Range)
        df['h-l'] = df['high'] - df['low']
        df['h-pc'] = abs(df['high'] - df['close'].shift(1))
        df['l-pc'] = abs(df['low'] - df['close'].shift(1))
        
        df['tr'] = df[['h-l', 'h-pc', 'l-pc']].max(axis=1)
        df['atr'] = df['tr'].rolling(window=14).mean()
        
        current_atr = df['atr'].iloc[-1]
        avg_atr = df['atr'].iloc[-20:-1].mean()
        
        # Alert if ATR is 150% above average
        if current_atr > avg_atr * 1.5:
            return {
                'type': 'VOLATILITY_SPIKE',
                'symbol': symbol,
                'atr': current_atr,
                'message': f"{symbol}: High volatility detected! ATR {current_atr:.5f} is 50%+ above average"
            }
        
        return None
    
    def check_candlestick_patterns(self, symbol: str, df: pd.DataFrame) -> Optional[Dict]:
        """Check for common candlestick patterns"""
        if len(df) < 3:
            return None
        
        current = df.iloc[-1]
        prev = df.iloc[-2]
        
        body = abs(current['close'] - current['open'])
        candle_range = current['high'] - current['low']
        
        # Doji pattern
        if candle_range > 0 and body / candle_range < 0.1:
            return {
                'type': 'PATTERN_DOJI',
                'symbol': symbol,
                'price': current['close'],
                'message': f"{symbol}: Doji pattern detected - Potential reversal signal"
            }
        
        # Engulfing pattern
        prev_bullish = prev['close'] > prev['open']
        curr_bullish = current['close'] > current['open']
        
        if not prev_bullish and curr_bullish and current['close'] > prev['open'] and current['open'] < prev['close']:
            return {
                'type': 'PATTERN_BULLISH_ENGULFING',
                'symbol': symbol,
                'price': current['close'],
                'message': f"{symbol}: Bullish Engulfing pattern - Strong buy signal"
            }
        elif prev_bullish and not curr_bullish and current['open'] > prev['close'] and current['close'] < prev['open']:
            return {
                'type': 'PATTERN_BEARISH_ENGULFING',
                'symbol': symbol,
                'price': current['close'],
                'message': f"{symbol}: Bearish Engulfing pattern - Strong sell signal"
            }
        
        return None
    
    def should_send_alert(self, symbol: str, alert_type: str) -> bool:
        """Check if enough time has passed since last alert to avoid spam"""
        key = f"{symbol}_{alert_type}"
        current_time = datetime.now()
        
        if key in self.last_alerts:
            time_diff = (current_time - self.last_alerts[key]).total_seconds()
            if time_diff < 300:  # Don't send same alert within 5 minutes
                return False
        
        self.last_alerts[key] = current_time
        return True
    
    def send_console_alert(self, alert: Dict):
        """Print alert to console"""
        print("\n" + "="*60)
        print(f"🚨 ALERT: {alert['type']}")
        print(f"📊 {alert['message']}")
        print(f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60 + "\n")
    
    def send_email_alert(self, alert: Dict):
        """Send alert via email"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_config.get('from_email')
            msg['To'] = self.email_config.get('to_email')
            msg['Subject'] = f"Forex Alert: {alert['symbol']} - {alert['type']}"
            
            body = f"""
            Trading Alert
            
            Symbol: {alert['symbol']}
            Type: {alert['type']}
            Message: {alert['message']}
            Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            
            This is an automated alert from your Forex Alert Bot.
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(self.email_config.get('smtp_server'), self.email_config.get('smtp_port'))
            server.starttls()
            server.login(self.email_config.get('from_email'), self.email_config.get('password'))
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Email alert sent for {alert['symbol']}")
        except Exception as e:
            logger.error(f"Failed to send email alert: {e}")
    
    def send_telegram_alert(self, alert: Dict):
        """Send alert via Telegram"""
        try:
            bot_token = self.telegram_config.get('bot_token')
            chat_id = self.telegram_config.get('chat_id')
            
            message = f"🚨 *{alert['type']}*\n\n{alert['message']}"
            
            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            data = {
                'chat_id': chat_id,
                'text': message,
                'parse_mode': 'Markdown'
            }
            
            response = requests.post(url, data=data)
            if response.status_code == 200:
                logger.info(f"Telegram alert sent for {alert['symbol']}")
            else:
                logger.error(f"Failed to send Telegram alert: {response.text}")
        except Exception as e:
            logger.error(f"Failed to send Telegram alert: {e}")
    
    def send_discord_alert(self, alert: Dict):
        """Send alert via Discord webhook"""
        try:
            webhook_url = self.discord_config.get('webhook_url')
            
            data = {
                'content': f"🚨 **{alert['type']}**\n\n{alert['message']}"
            }
            
            response = requests.post(webhook_url, json=data)
            if response.status_code == 204:
                logger.info(f"Discord alert sent for {alert['symbol']}")
            else:
                logger.error(f"Failed to send Discord alert: {response.text}")
        except Exception as e:
            logger.error(f"Failed to send Discord alert: {e}")
    
    def send_alert(self, alert: Dict):
        """Send alert through configured methods"""
        if not self.should_send_alert(alert['symbol'], alert['type']):
            return
        
        for method in self.alert_methods:
            if method == 'console':
                self.send_console_alert(alert)
            elif method == 'email':
                self.send_email_alert(alert)
            elif method == 'telegram':
                self.send_telegram_alert(alert)
            elif method == 'discord':
                self.send_discord_alert(alert)
    
    def monitor_symbol(self, symbol: str):
        """Monitor a single symbol for all alert conditions"""
        df = self.get_historical_data(symbol)
        if df is None:
            return
        
        alerts = []
        
        # Check various conditions
        if self.enable_price_alerts:
            alert = self.check_price_breakout(symbol, df)
            if alert:
                alerts.append(alert)
        
        if self.enable_indicator_alerts:
            alert = self.check_sma_crossover(symbol, df)
            if alert:
                alerts.append(alert)
            
            alert = self.check_rsi_extremes(symbol, df)
            if alert:
                alerts.append(alert)
            
            alert = self.check_macd_signals(symbol, df)
            if alert:
                alerts.append(alert)
            
            alert = self.check_bollinger_bands(symbol, df)
            if alert:
                alerts.append(alert)
        
        if self.enable_pattern_alerts:
            alert = self.check_candlestick_patterns(symbol, df)
            if alert:
                alerts.append(alert)
        
        if self.enable_volatility_alerts:
            alert = self.check_volatility_spike(symbol, df)
            if alert:
                alerts.append(alert)
        
        # Send all alerts
        for alert in alerts:
            self.send_alert(alert)
    
    def run(self):
        """Main monitoring loop"""
        self.is_running = True
        logger.info(f"Alert bot started - Monitoring: {', '.join(self.symbols)}")
        logger.info(f"Alert methods: {', '.join(self.alert_methods)}")
        
        while self.is_running:
            try:
                logger.info(f"Checking markets... {datetime.now().strftime('%H:%M:%S')}")
                
                for symbol in self.symbols:
                    self.monitor_symbol(symbol)
                
                time.sleep(self.check_interval)
                
            except KeyboardInterrupt:
                logger.info("Alert bot stopped by user")
                self.is_running = False
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}", exc_info=True)
                time.sleep(self.check_interval)
        
        self.disconnect()
        logger.info("Alert bot stopped")


def main():
    """Main function to run the alert bot"""
    
    # Configuration
    config = {
        'symbols': ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD'],
        'timeframe': mt5.TIMEFRAME_M15,
        'check_interval': 60,  # Check every 60 seconds
        
        # Alert methods - enable the ones you want to use
        'alert_methods': ['console'],  # Options: 'console', 'email', 'telegram', 'discord'
        
        # Email configuration (if using email alerts)
        'email_config': {
            'from_email': 'your_email@gmail.com',
            'to_email': 'recipient@gmail.com',
            'password': 'your_app_password',
            'smtp_server': 'smtp.gmail.com',
            'smtp_port': 587
        },
        
        # Telegram configuration (if using Telegram alerts)
        'telegram_config': {
            'bot_token': 'YOUR_BOT_TOKEN',
            'chat_id': 'YOUR_CHAT_ID'
        },
        
        # Discord configuration (if using Discord alerts)
        'discord_config': {
            'webhook_url': 'YOUR_DISCORD_WEBHOOK_URL'
        },
        
        # Enable/disable alert types
        'enable_price_alerts': True,
        'enable_indicator_alerts': True,
        'enable_pattern_alerts': True,
        'enable_volatility_alerts': True,
    }
    
    # Create and run the alert bot
    bot = AlertBot(config)
    
    if bot.connect():
        bot.run()
    else:
        logger.error("Failed to start alert bot")


if __name__ == "__main__":
    main()
