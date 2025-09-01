# from flask import Flask, render_template, request, flash
# import requests
# import time
# import hmac
# import hashlib
# import os
# from dotenv import load_dotenv

# # Load environment variables
# load_dotenv()

# app = Flask(__name__)
# app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key')

# class BinanceBalanceChecker:
#     def __init__(self):
#         # Configuration from environment variables
#         self.live_config = {
#             'api_key': os.getenv('BINANCE_LIVE_API_KEY', ''),
#             'api_secret': os.getenv('BINANCE_LIVE_API_SECRET', ''),
#             'base_url': 'https://api.binance.com'
#         }
        
#         self.testnet_config = {
#             'api_key': os.getenv('BINANCE_TESTNET_API_KEY', ''),
#             'api_secret': os.getenv('BINANCE_TESTNET_API_SECRET', ''),
#             'base_url': 'https://testnet.binance.vision'
#         }
        
#         # Cache for prices to reduce API calls
#         self.price_cache = {}
#         self.cache_time = 0
#         self.cache_duration = 60  # Cache prices for 60 seconds
        
#     def generate_signature(self, params, api_secret):
#         """Generate HMAC SHA256 signature"""
#         query_string = '&'.join([f"{key}={value}" for key, value in params.items()])
#         return hmac.new(api_secret.encode('utf-8'), query_string.encode('utf-8'), hashlib.sha256).hexdigest()
    
#     def get_current_prices(self):
#         """Get current prices for all symbols from Binance"""
#         current_time = time.time()
#         if current_time - self.cache_time < self.cache_duration and self.price_cache:
#             return self.price_cache
            
#         try:
#             url = "https://api.binance.com/api/v3/ticker/price"
#             response = requests.get(url)
            
#             if response.status_code == 200:
#                 prices = response.json()
#                 self.price_cache = {item['symbol']: float(item['price']) for item in prices}
#                 self.cache_time = current_time
#                 return self.price_cache
#             else:
#                 return {}
                
#         except Exception as e:
#             print(f"Error fetching prices: {e}")
#             return {}
    
#     def get_usdt_inr_rate(self):
#         """Get USDT to INR rate from Binance or fixed rate if not available"""
#         try:
#             # Try to get USDTINR rate from Binance
#             url = "https://api.binance.com/api/v3/ticker/price?symbol=USDTINR"
#             response = requests.get(url)
            
#             if response.status_code == 200:
#                 data = response.json()
#                 return float(data['price'])
#             else:
#                 # Fallback to fixed rate if USDTINR is not available
#                 return 83.0  # Approximate INR rate for USDT
                
#         except Exception as e:
#             print(f"Error fetching USDT-INR rate: {e}")
#             return 83.0  # Fallback rate
    
#     def get_account_balance(self, config, network_name):
#         """Get account balance for a specific network"""
#         try:
#             # Check if API keys are configured
#             if not config['api_key'] or not config['api_secret']:
#                 return {"error": f"{network_name} API keys not configured"}
            
#             # Prepare parameters
#             timestamp = int(time.time() * 1000)
#             params = {
#                 'timestamp': timestamp,
#                 'recvWindow': 5000
#             }
            
#             # Generate signature
#             signature = self.generate_signature(params, config['api_secret'])
#             params['signature'] = signature
            
#             # Make API request
#             headers = {
#                 'X-MBX-APIKEY': config['api_key']
#             }
            
#             url = f"{config['base_url']}/api/v3/account"
#             response = requests.get(url, params=params, headers=headers)
            
#             if response.status_code == 200:
#                 data = response.json()
#                 return self.process_balance_data(data, network_name)
#             else:
#                 return {"error": f"Error fetching {network_name} balance: {response.status_code} - {response.text}"}
                
#         except Exception as e:
#             return {"error": f"Exception fetching {network_name} balance: {str(e)}"}
    
#     def process_balance_data(self, data, network_name):
#         """Process and format balance data with prices"""
#         try:
#             prices = self.get_current_prices()
#             usdt_inr_rate = self.get_usdt_inr_rate()
#             balances = []
#             total_usdt_value = 0
#             total_inr_value = 0
            
#             for asset in data['balances']:
#                 free = float(asset['free'])
#                 locked = float(asset['locked'])
#                 total = free + locked
                
#                 # Only show assets with balance
#                 if total > 0:
#                     asset_symbol = asset['asset']
#                     usdt_price = 0
#                     inr_price = 0
#                     usdt_value = 0
#                     inr_value = 0
                    
#                     # Calculate prices and values
#                     if asset_symbol == 'USDT':
#                         usdt_price = 1.0
#                         inr_price = usdt_inr_rate
#                         usdt_value = total
#                         inr_value = total * usdt_inr_rate
#                     else:
#                         # Look for trading pairs like BTCUSDT, ETHUSDT, etc.
#                         usdt_pair = f"{asset_symbol}USDT"
#                         if usdt_pair in prices:
#                             usdt_price = prices[usdt_pair]
#                             usdt_value = total * usdt_price
#                             inr_price = usdt_price * usdt_inr_rate
#                             inr_value = usdt_value * usdt_inr_rate
#                         else:
#                             # Try other pairs that might convert to USDT
#                             for pair, price in prices.items():
#                                 if pair.endswith('USDT') and pair.startswith(asset_symbol):
#                                     usdt_price = price
#                                     usdt_value = total * usdt_price
#                                     inr_price = usdt_price * usdt_inr_rate
#                                     inr_value = usdt_value * usdt_inr_rate
#                                     break
                    
#                     balances.append({
#                         'asset': asset_symbol,
#                         'free': free,
#                         'locked': locked,
#                         'total': total,
#                         'usdt_price': usdt_price,
#                         'inr_price': inr_price,
#                         'usdt_value': usdt_value,
#                         'inr_value': inr_value
#                     })
                    
#                     total_usdt_value += usdt_value
#                     total_inr_value += inr_value
            
#             # Sort by total value descending
#             balances.sort(key=lambda x: x['usdt_value'], reverse=True)
            
#             return {
#                 'network': network_name,
#                 'balances': balances,
#                 'total_assets': len(balances),
#                 'total_usdt_value': total_usdt_value,
#                 'total_inr_value': total_inr_value,
#                 'usdt_inr_rate': usdt_inr_rate,
#                 'success': True
#             }
            
#         except Exception as e:
#             return {"error": f"Error processing {network_name} data: {str(e)}"}
    
#     def check_balances(self):
#         """Check both live and testnet balances"""
#         results = {}
        
#         # Check live network balance
#         live_balance = self.get_account_balance(self.live_config, "LIVE NETWORK")
#         results['live'] = live_balance
        
#         # Check testnet balance
#         testnet_balance = self.get_account_balance(self.testnet_config, "TESTNET")
#         results['testnet'] = testnet_balance
        
#         return results

# @app.route('/')
# def index():
#     return render_template('index.html')

# @app.route('/check_balance', methods=['GET', 'POST'])
# def check_balance():
#     if request.method == 'POST':
#         # If form submitted with API keys
#         live_api_key = request.form.get('live_api_key')
#         live_api_secret = request.form.get('live_api_secret')
#         testnet_api_key = request.form.get('testnet_api_key')
#         testnet_api_secret = request.form.get('testnet_api_secret')
        
#         # Update the checker with form values
#         checker.live_config['api_key'] = live_api_key or checker.live_config['api_key']
#         checker.live_config['api_secret'] = live_api_secret or checker.live_config['api_secret']
#         checker.testnet_config['api_key'] = testnet_api_key or checker.testnet_config['api_key']
#         checker.testnet_config['api_secret'] = testnet_api_secret or checker.testnet_config['api_secret']
    
#     # Get balances
#     results = checker.check_balances()
    
#     # Pass API keys to template (but mask secrets for security)
#     api_keys = {
#         'live_api_key': checker.live_config['api_key'],
#         'testnet_api_key': checker.testnet_config['api_key']
#     }
    
#     return render_template('balance.html', results=results, api_keys=api_keys)

# # Initialize the balance checker
# checker = BinanceBalanceChecker()

# if __name__ == '__main__':
#     app.run(debug=True, host='0.0.0.0', port=5000)

from flask import Flask, render_template, request, flash, jsonify
import requests
import time
import hmac
import hashlib
import os
import pandas as pd
import numpy as np
import plotly.graph_objs as go
import plotly.utils
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key')

class BinanceBalanceChecker:
    def __init__(self):
        # Configuration from environment variables
        self.live_config = {
            'api_key': os.getenv('BINANCE_LIVE_API_KEY', ''),
            'api_secret': os.getenv('BINANCE_LIVE_API_SECRET', ''),
            'base_url': 'https://api.binance.com'
        }
        
        self.testnet_config = {
            'api_key': os.getenv('BINANCE_TESTNET_API_KEY', ''),
            'api_secret': os.getenv('BINANCE_TESTNET_API_SECRET', ''),
            'base_url': 'https://testnet.binance.vision'
        }
        
        # Cache for prices to reduce API calls
        self.price_cache = {}
        self.cache_time = 0
        self.cache_duration = 60  # Cache prices for 60 seconds

    def execute_rsi_strategy(self, symbol, rsi_period=14, oversold=30, overbought=70, investment=1000):
        """Execute RSI strategy with real trading on Testnet"""
        try:
            # Get current price and balance
            prices = self.get_current_prices()
            if symbol not in prices:
                return {"error": f"Symbol {symbol} not found"}
            
            current_price = prices[symbol]
            
            # Get account balance to check USDT availability
            balance_data = self.get_account_balance(self.testnet_config, "TESTNET")
            if 'error' in balance_data:
                return balance_data
            
            # Find USDT balance
            usdt_balance = 0
            for asset in balance_data.get('balances', []):
                if asset['asset'] == 'USDT':
                    usdt_balance = float(asset['free'])
                    break
            
            # Get historical data for RSI calculation
            df = self.get_klines_data(symbol, '1h', limit=50)
            if df is None:
                return {"error": "Failed to get historical data"}
            
            # Calculate RSI
            prices_data = df['close'].values
            rsi = self.calculate_rsi(prices_data, rsi_period)
            current_rsi = rsi[-1] if len(rsi) > 0 else 50
            
            # Trading logic
            if current_rsi < oversold and usdt_balance >= investment:
                # BUY signal
                quantity = investment / current_price
                order = self.place_testnet_order(
                    symbol=symbol,
                    side='BUY',
                    quantity=round(quantity, 6)  # Round to 6 decimal places
                )
                return {
                    "action": "BUY",
                    "rsi": current_rsi,
                    "price": current_price,
                    "quantity": quantity,
                    "order_result": order
                }
            
            elif current_rsi > overbought:
                # SELL signal - check if we have the asset
                base_asset = symbol.replace('USDT', '')
                asset_balance = 0
                
                for asset in balance_data.get('balances', []):
                    if asset['asset'] == base_asset:
                        asset_balance = float(asset['free'])
                        break
                
                if asset_balance > 0:
                    order = self.place_testnet_order(
                        symbol=symbol,
                        side='SELL',
                        quantity=round(asset_balance, 6)
                    )
                    return {
                        "action": "SELL", 
                        "rsi": current_rsi,
                        "price": current_price,
                        "quantity": asset_balance,
                        "order_result": order
                    }
            
            return {
                "action": "HOLD",
                "rsi": current_rsi,
                "price": current_price,
                "reason": f"RSI: {current_rsi:.2f} (No trade signal)"
            }
                
        except Exception as e:
            return {"error": f"Exception in execute_rsi_strategy: {str(e)}"}
        
    def generate_signature(self, params, api_secret):
        """Generate HMAC SHA256 signature"""
        query_string = '&'.join([f"{key}={value}" for key, value in params.items()])
        return hmac.new(api_secret.encode('utf-8'), query_string.encode('utf-8'), hashlib.sha256).hexdigest()
    
    def get_klines_data(self, symbol, interval='1h', limit=100):
        """Get historical klines data for RSI calculation"""
        try:
            url = f"{self.testnet_config['base_url']}/api/v3/klines"
            params = {
                'symbol': symbol,
                'interval': interval,
                'limit': limit
            }
            
            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                df = pd.DataFrame(data, columns=[
                    'open_time', 'open', 'high', 'low', 'close', 'volume',
                    'close_time', 'quote_asset_volume', 'number_of_trades',
                    'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
                ])
                
                # Convert to numeric values
                df['close'] = pd.to_numeric(df['close'])
                df['high'] = pd.to_numeric(df['high'])
                df['low'] = pd.to_numeric(df['low'])
                df['volume'] = pd.to_numeric(df['volume'])
                
                # Convert timestamp to datetime
                df['date'] = pd.to_datetime(df['open_time'], unit='ms')
                
                return df
            else:
                return None
                
        except Exception as e:
            print(f"Error fetching klines data: {e}")
            return None
    
    def calculate_rsi(self, prices, period=14):
        """Calculate RSI indicator"""
        deltas = np.diff(prices)
        seed = deltas[:period+1]
        
        up = seed[seed >= 0].sum() / period
        down = -seed[seed < 0].sum() / period
        
        rs = up / down
        rsi = np.zeros_like(prices)
        rsi[:period] = 100. - 100. / (1. + rs)
        
        for i in range(period, len(prices)):
            delta = deltas[i - 1]
            
            if delta > 0:
                up_val = delta
                down_val = 0.
            else:
                up_val = 0.
                down_val = -delta
                
            up = (up * (period - 1) + up_val) / period
            down = (down * (period - 1) + down_val) / period
            
            rs = up / down
            rsi[i] = 100. - 100. / (1. + rs)
            
        return rsi
    
    def simulate_rsi_strategy(self, df, rsi_period=14, oversold=30, overbought=70, investment=1000, profit_target=5, stop_loss=3):
        """Simulate RSI trading strategy"""
        prices = df['close'].values
        rsi = self.calculate_rsi(prices, rsi_period)
        
        # Initialize variables
        cash = investment
        position = 0
        entry_price = 0
        trades = []
        equity_curve = []
        
        # Simulate trading
        for i in range(rsi_period, len(prices)):
            current_price = prices[i]
            current_rsi = rsi[i]
            
            # Buy signal: RSI below oversold level AND we have cash
            if current_rsi < oversold and cash > 0 and position == 0:
                # Buy with all cash
                position = cash / current_price
                entry_price = current_price
                cash = 0
                trades.append({
                    'date': df['date'].iloc[i],
                    'action': 'BUY',
                    'price': current_price,
                    'rsi': current_rsi,
                    'reason': f'RSI ({current_rsi:.2f}) below oversold ({oversold})'
                })
            
            # Sell signal: RSI above overbought level AND we have position
            elif current_rsi > overbought and position > 0:
                # Sell all position
                cash = position * current_price
                profit_percent = ((current_price - entry_price) / entry_price) * 100
                position = 0
                trades.append({
                    'date': df['date'].iloc[i],
                    'action': 'SELL',
                    'price': current_price,
                    'rsi': current_rsi,
                    'reason': f'RSI ({current_rsi:.2f}) above overbought ({overbought}) | Profit: {profit_percent:.2f}%'
                })
            
            # Additional sell condition: If price reaches profit_target% profit and RSI > 50
            elif position > 0 and current_price >= entry_price * (1 + profit_target / 100) and current_rsi > 50:
                cash = position * current_price
                profit_percent = ((current_price - entry_price) / entry_price) * 100
                position = 0
                trades.append({
                    'date': df['date'].iloc[i],
                    'action': 'SELL',
                    'price': current_price,
                    'rsi': current_rsi,
                    'reason': f'Profit Target ({profit_target}%) reached | RSI: {current_rsi:.2f} | Profit: {profit_percent:.2f}%'
                })
            
            # Stop loss condition: If price drops stop_loss% from entry
            elif position > 0 and current_price <= entry_price * (1 - stop_loss / 100):
                cash = position * current_price
                loss_percent = ((current_price - entry_price) / entry_price) * 100
                position = 0
                trades.append({
                    'date': df['date'].iloc[i],
                    'action': 'SELL',
                    'price': current_price,
                    'rsi': current_rsi,
                    'reason': f'{stop_loss}% Stop Loss triggered | RSI: {current_rsi:.2f} | Loss: {loss_percent:.2f}%'
                })
            
            # Calculate current equity
            current_equity = cash + (position * current_price if position > 0 else 0)
            equity_curve.append({
                'date': df['date'].iloc[i],
                'equity': current_equity,
                'price': current_price,
                'rsi': current_rsi
            })
        
        # Finalize position if still holding
        final_equity = cash
        if position > 0:
            final_price = prices[-1]
            final_equity = position * final_price
            profit_percent = ((final_price - entry_price) / entry_price) * 100 if entry_price > 0 else 0
            trades.append({
                'date': df['date'].iloc[-1],
                'action': 'SELL',
                'price': final_price,
                'rsi': rsi[-1],
                'reason': f'Final exit | Profit: {profit_percent:.2f}%' if profit_percent > 0 else f'Final exit | Loss: {profit_percent:.2f}%'
            })
        
        # Calculate performance metrics
        total_return = ((final_equity - investment) / investment) * 100
        buy_hold_return = ((prices[-1] - prices[rsi_period]) / prices[rsi_period]) * 100
        
        return {
            'final_equity': final_equity,
            'total_return': total_return,
            'buy_hold_return': buy_hold_return,
            'trades': trades,
            'equity_curve': equity_curve,
            'rsi_values': rsi.tolist(),
            'prices': prices.tolist(),
            'dates': df['date'].dt.strftime('%Y-%m-%d %H:%M').tolist()
        }
    
    def get_current_prices(self):
        """Get current prices for all symbols from Binance"""
        current_time = time.time()
        if current_time - self.cache_time < self.cache_duration and self.price_cache:
            return self.price_cache
            
        try:
            url = "https://api.binance.com/api/v3/ticker/price"
            response = requests.get(url)
            
            if response.status_code == 200:
                prices = response.json()
                self.price_cache = {item['symbol']: float(item['price']) for item in prices}
                self.cache_time = current_time
                return self.price_cache
            else:
                return {}
                
        except Exception as e:
            print(f"Error fetching prices: {e}")
            return {}
    
    def get_usdt_inr_rate(self):
        """Get USDT to INR rate from Binance or fixed rate if not available"""
        try:
            # Try to get USDTINR rate from Binance
            url = "https://api.binance.com/api/v3/ticker/price?symbol=USDTINR"
            response = requests.get(url)
            
            if response.status_code == 200:
                data = response.json()
                return float(data['price'])
            else:
                # Fallback to fixed rate if USDTINR is not available
                return 83.0  # Approximate INR rate for USDT
                
        except Exception as e:
            print(f"Error fetching USDT-INR rate: {e}")
            return 83.0  # Fallback rate
    
    def get_account_balance(self, config, network_name):
        """Get account balance for a specific network"""
        try:
            # Check if API keys are configured
            if not config['api_key'] or not config['api_secret']:
                return {"error": f"{network_name} API keys not configured"}
        
            # Get server time first to sync timestamp
            time_url = f"{config['base_url']}/api/v3/time"
            time_response = requests.get(time_url)
        
            if time_response.status_code == 200:
                server_time = time_response.json()['serverTime']
                timestamp = server_time
            else:
                # Fallback to local time if server time fails
                timestamp = int(time.time() * 1000)
        
            # Prepare parameters
            params = {
                'timestamp': timestamp,
                'recvWindow': 10000  # Increased recvWindow from 5000 to 10000
            }
        
            # Generate signature
            signature = self.generate_signature(params, config['api_secret'])
            params['signature'] = signature
        
            # Make API request
            headers = {
                'X-MBX-APIKEY': config['api_key']
            }
        
            url = f"{config['base_url']}/api/v3/account"
            response = requests.get(url, params=params, headers=headers)
        
            if response.status_code == 200:
                data = response.json()
                return self.process_balance_data(data, network_name)
            else:
                return {"error": f"Error fetching {network_name} balance: {response.status_code} - {response.text}"}
            
        except Exception as e:
            return {"error": f"Exception fetching {network_name} balance: {str(e)}"}
    
    def process_balance_data(self, data, network_name):
        """Process and format balance data with prices"""
        try:
            prices = self.get_current_prices()
            usdt_inr_rate = self.get_usdt_inr_rate()
            balances = []
            total_usdt_value = 0
            total_inr_value = 0
            
            for asset in data['balances']:
                free = float(asset['free'])
                locked = float(asset['locked'])
                total = free + locked
                
                # Only show assets with balance
                if total > 0:
                    asset_symbol = asset['asset']
                    usdt_price = 0
                    inr_price = 0
                    usdt_value = 0
                    inr_value = 0
                    
                    # Calculate prices and values
                    if asset_symbol == 'USDT':
                        usdt_price = 1.0
                        inr_price = usdt_inr_rate
                        usdt_value = total
                        inr_value = total * usdt_inr_rate
                    else:
                        # Look for trading pairs like BTCUSDT, ETHUSDT, etc.
                        usdt_pair = f"{asset_symbol}USDT"
                        if usdt_pair in prices:
                            usdt_price = prices[usdt_pair]
                            usdt_value = total * usdt_price
                            inr_price = usdt_price * usdt_inr_rate
                            inr_value = usdt_value * usdt_inr_rate
                        else:
                            # Try other pairs that might convert to USDT
                            for pair, price in prices.items():
                                if pair.endswith('USDT') and pair.startswith(asset_symbol):
                                    usdt_price = price
                                    usdt_value = total * usdt_price
                                    inr_price = usdt_price * usdt_inr_rate
                                    inr_value = usdt_value * usdt_inr_rate
                                    break
                    
                    balances.append({
                        'asset': asset_symbol,
                        'free': free,
                        'locked': locked,
                        'total': total,
                        'usdt_price': usdt_price,
                        'inr_price': inr_price,
                        'usdt_value': usdt_value,
                        'inr_value': inr_value
                    })
                    
                    total_usdt_value += usdt_value
                    total_inr_value += inr_value
            
            # Sort by total value descending
            balances.sort(key=lambda x: x['usdt_value'], reverse=True)
            
            return {
                'network': network_name,
                'balances': balances,
                'total_assets': len(balances),
                'total_usdt_value': total_usdt_value,
                'total_inr_value': total_inr_value,
                'usdt_inr_rate': usdt_inr_rate,
                'success': True
            }
            
        except Exception as e:
            return {"error": f"Error processing {network_name} data: {str(e)}"}
    
    def check_balances(self):
        """Check both live and testnet balances"""
        results = {}
        
        # Check live network balance
        live_balance = self.get_account_balance(self.live_config, "LIVE NETWORK")
        results['live'] = live_balance
        
        # Check testnet balance
        testnet_balance = self.get_account_balance(self.testnet_config, "TESTNET")
        results['testnet'] = testnet_balance
        
        return results

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/check_balance', methods=['GET', 'POST'])
def check_balance():
    if request.method == 'POST':
        # If form submitted with API keys
        live_api_key = request.form.get('live_api_key')
        live_api_secret = request.form.get('live_api_secret')
        testnet_api_key = request.form.get('testnet_api_key')
        testnet_api_secret = request.form.get('testnet_api_secret')
        
        # Update the checker with form values
        checker.live_config['api_key'] = live_api_key or checker.live_config['api_key']
        checker.live_config['api_secret'] = live_api_secret or checker.live_config['api_secret']
        checker.testnet_config['api_key'] = testnet_api_key or checker.testnet_config['api_key']
        checker.testnet_config['api_secret'] = testnet_api_secret or checker.testnet_config['api_secret']
    
    # Get balances
    results = checker.check_balances()
    
    # Pass API keys to template (but mask secrets for security)
    api_keys = {
        'live_api_key': checker.live_config['api_key'],
        'testnet_api_key': checker.testnet_config['api_key']
    }
    
    return render_template('balance.html', results=results, api_keys=api_keys)

@app.route('/automated_trading', methods=['GET', 'POST'])
def automated_trading():
    symbols = ['BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'ADAUSDT', 'XRPUSDT', 'DOGEUSDT', 'DOTUSDT', 'LTCUSDT']
    trading_result = None
    balance = None
    
    if request.method == 'POST':
        symbol = request.form.get('symbol', 'BTCUSDT')
        rsi_period = int(request.form.get('rsi_period', 14))
        oversold = int(request.form.get('oversold', 30))
        overbought = int(request.form.get('overbought', 70))
        investment = float(request.form.get('investment', 100))
        
        # Execute trading strategy
        trading_result = checker.execute_rsi_strategy(
            symbol, rsi_period, oversold, overbought, investment
        )
        
        # Get updated balance
        balance_result = checker.get_account_balance(checker.testnet_config, "TESTNET")
        if 'balances' in balance_result:
            balance = balance_result['balances']
    
    return render_template('automated_trading.html',
                         symbols=symbols,
                         trading_result=trading_result,
                         balance=balance)

@app.route('/rsi_strategy', methods=['GET', 'POST'])
def rsi_strategy():
    symbols = ['BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'ADAUSDT', 'XRPUSDT', 'DOGEUSDT', 'DOTUSDT', 'LTCUSDT']
    strategy_results = None
    chart_json = None
    rsi_period_param = 14  # Default value
    profit_target = 10  # Default value
    stop_loss = 3  # Default value

    if request.method == 'POST':
        symbol = request.form.get('symbol', 'BTCUSDT')
        rsi_period_param = int(request.form.get('rsi_period', 14))
        oversold = int(request.form.get('oversold', 30))
        overbought = int(request.form.get('overbought', 70))
        investment = float(request.form.get('investment', 1000))
        profit_target = float(request.form.get('profit_target', 10))
        stop_loss = float(request.form.get('stop_loss', 3))
        interval = request.form.get('interval', '1h')
        
        # Get historical data
        df = checker.get_klines_data(symbol, interval, limit=100)
        
        if df is not None:
            # Simulate RSI strategy
            strategy_results = checker.simulate_rsi_strategy(
                df, rsi_period_param, oversold, overbought, investment, profit_target, stop_loss
            )
            
            # Store the period in results for chart use
            strategy_results['rsi_period'] = rsi_period_param
            
            # Create chart
            fig = go.Figure()
            
            # Price chart
            fig.add_trace(go.Scatter(
                x=strategy_results['dates'][rsi_period_param:],
                y=strategy_results['prices'][rsi_period_param:],
                name='Price',
                yaxis='y1',
                line=dict(color='#1f77b4')
            ))
            
            # RSI chart
            fig.add_trace(go.Scatter(
                x=strategy_results['dates'][rsi_period_param:],
                y=strategy_results['rsi_values'][rsi_period_param:],
                name='RSI',
                yaxis='y2',
                line=dict(color='#ff7f0e')
            ))
            
            # Add overbought/oversold lines
            fig.add_hline(y=overbought, line_dash="dash", line_color="red", yref='y2')
            fig.add_hline(y=oversold, line_dash="dash", line_color="green", yref='y2')
            
            # Add buy/sell signals
            buy_dates = [trade['date'].strftime('%Y-%m-%d %H:%M') for trade in strategy_results['trades'] if trade['action'] == 'BUY']
            buy_prices = [trade['price'] for trade in strategy_results['trades'] if trade['action'] == 'BUY']
            
            sell_dates = [trade['date'].strftime('%Y-%m-%d %H:%M') for trade in strategy_results['trades'] if trade['action'] == 'SELL']
            sell_prices = [trade['price'] for trade in strategy_results['trades'] if trade['action'] == 'SELL']
            
            if buy_dates:
                fig.add_trace(go.Scatter(
                    x=buy_dates, y=buy_prices,
                    mode='markers', name='Buy Signals',
                    marker=dict(color='green', size=10, symbol='triangle-up')
                ))
            
            if sell_dates:
                fig.add_trace(go.Scatter(
                    x=sell_dates, y=sell_prices,
                    mode='markers', name='Sell Signals',
                    marker=dict(color='red', size=10, symbol='triangle-down')
                ))
            
            # Update layout
            fig.update_layout(
                title=f'{symbol} RSI Strategy Analysis',
                xaxis=dict(title='Date'),
                yaxis=dict(title='Price (USDT)', side='left'),
                yaxis2=dict(title='RSI', side='right', overlaying='y', range=[0, 100]),
                legend=dict(x=0, y=1),
                height=500
            )
            
            chart_json = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    
    return render_template('rsi_strategy.html',
                         symbols=symbols,
                         strategy_results=strategy_results,
                         chart_json=chart_json,
                         rsi_period=rsi_period_param,
                         profit_target=profit_target,
                         stop_loss=stop_loss)

def place_testnet_order(self, symbol, side, quantity, order_type='MARKET'):
    """Place an order on Binance Testnet"""
    try:
        # Get server time first to sync timestamp
        time_url = f"{self.testnet_config['base_url']}/api/v3/time"
        time_response = requests.get(time_url)
        
        if time_response.status_code == 200:
            server_time = time_response.json()['serverTime']
            timestamp = server_time
        else:
            # Fallback to local time if server time fails
            timestamp = int(time.time() * 1000)
        
        # Prepare parameters
        params = {
            'symbol': symbol,
            'side': side,
            'type': order_type,
            'quantity': quantity,
            'timestamp': timestamp,
            'recvWindow': 10000  # Increased recvWindow
        }
        
        # Generate signature
        signature = self.generate_signature(params, self.testnet_config['api_secret'])
        params['signature'] = signature
        
        # Make API request
        headers = {
            'X-MBX-APIKEY': self.testnet_config['api_key']
        }
        
        url = f"{self.testnet_config['base_url']}/api/v3/order"
        response = requests.post(url, params=params, headers=headers)
        
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"Error placing order: {response.status_code} - {response.text}"}
            
    except Exception as e:
        return {"error": f"Exception placing order: {str(e)}"}

# Initialize the balance checker
checker = BinanceBalanceChecker()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)