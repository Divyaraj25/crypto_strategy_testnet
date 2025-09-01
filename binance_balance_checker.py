import requests
import time
import hmac
import hashlib
import json
from datetime import datetime

class BinanceBalanceChecker:
    def __init__(self):
        # Configuration - Replace these with your actual API keys
        self.live_config = {
            'api_key': 'cHTJPi1F1sBYmz6kBPzdG8BqJqGre7NdtAbxbZHdYOlagsGxw4pGHbXX57zGIeBU',
            'api_secret': 'stEjmMdUVtWToY39VMLrO1kwcoHvriJFXKSYB0HQZI5iB1VrmxVPkRP37Gcmf47q',
            'base_url': 'https://api.binance.com'
        }
        
        self.testnet_config = {
            'api_key': 'ptaHoObvXouAEoO3Tlt6YfcNoXcTNP0wcaUPNJVauKYwG7fucOQfiONzzK4pAJYe',
            'api_secret': 'rBpsOGu88fXQPLjKhyycUnSrcIFYkhfL6ouRKRvCWw3vrd6ysXS0nztrGwOf063M',
            'base_url': 'https://testnet.binance.vision'
        }
        
    def generate_signature(self, params, api_secret):
        """Generate HMAC SHA256 signature"""
        query_string = '&'.join([f"{key}={value}" for key, value in params.items()])
        return hmac.new(api_secret.encode('utf-8'), query_string.encode('utf-8'), hashlib.sha256).hexdigest()
    
    def get_account_balance(self, config, network_name):
        """Get account balance for a specific network"""
        try:
            # Prepare parameters
            timestamp = int(time.time() * 1000)
            params = {
                'timestamp': timestamp,
                'recvWindow': 5000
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
                return f"❌ Error fetching {network_name} balance: {response.status_code} - {response.text}"
                
        except Exception as e:
            return f"❌ Exception fetching {network_name} balance: {str(e)}"
    
    def process_balance_data(self, data, network_name):
        """Process and format balance data"""
        try:
            balances = []
            total_btc_value = 0
            total_usdt_value = 0
            
            for asset in data['balances']:
                free = float(asset['free'])
                locked = float(asset['locked'])
                total = free + locked
                
                # Only show assets with balance
                if total > 0:
                    balances.append({
                        'asset': asset['asset'],
                        'free': free,
                        'locked': locked,
                        'total': total
                    })
            
            # Sort by total value descending
            balances.sort(key=lambda x: x['total'], reverse=True)
            
            # Format output
            output = []
            output.append(f"\n{'='*60}")
            output.append(f"📊 {network_name.upper()} BALANCE - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            output.append(f"{'='*60}")
            
            if not balances:
                output.append("💰 No balances found (all assets are zero)")
            else:
                output.append(f"{'Asset':<8} {'Free':<15} {'Locked':<15} {'Total':<15}")
                output.append("-" * 53)
                
                for balance in balances:
                    output.append(f"{balance['asset']:<8} {balance['free']:<15.8f} {balance['locked']:<15.8f} {balance['total']:<15.8f}")
            
            return "\n".join(output)
            
        except Exception as e:
            return f"❌ Error processing {network_name} data: {str(e)}"
    
    def check_balances(self):
        """Check both live and testnet balances"""
        print("🔍 Checking Binance Balances...")
        print("⏳ Please wait...\n")
        
        # Check live network balance
        live_balance = self.get_account_balance(self.live_config, "LIVE NETWORK")
        print(live_balance)
        
        # Add some spacing
        print("\n" + "="*60)
        print("🔄 Switching to Testnet...")
        print("="*60 + "\n")
        
        # Check testnet balance
        testnet_balance = self.get_account_balance(self.testnet_config, "TESTNET")
        print(testnet_balance)
        
        print(f"\n{'='*60}")
        print("✅ Balance check completed!")
        print(f"{'='*60}")

def main():
    # Create balance checker instance
    checker = BinanceBalanceChecker()
    
    # Check if API keys are set
    if (checker.live_config['api_key'] == 'YOUR_LIVE_API_KEY' or 
        checker.testnet_config['api_key'] == 'YOUR_TESTNET_API_KEY'):
        print("⚠️  Please configure your API keys first!")
        print("\nInstructions:")
        print("1. Replace 'YOUR_LIVE_API_KEY' and 'YOUR_LIVE_API_SECRET' with your actual Binance Live API keys")
        print("2. Replace 'YOUR_TESTNET_API_KEY' and 'YOUR_TESTNET_API_SECRET' with your actual Binance Testnet API keys")
        print("3. Make sure to enable reading permissions for your API keys")
        return
    
    try:
        checker.check_balances()
    except KeyboardInterrupt:
        print("\n\n👋 Operation cancelled by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")

if __name__ == "__main__":
    main()