import os
import time
from binance.client import Client
from dotenv import load_dotenv
from bot.logging_config import logger

class BinanceTestnetClient:
    """
    Initializes the Binance Client using environment variables.
    Targeted specifically for the Binance Futures Testnet.
    """
    def __init__(self, api_key=None, api_secret=None):
        load_dotenv()
        
        # Override the hardcoded constants if UI parameters are dynamically pushed
        self.api_key = api_key if api_key else "your_api_key_here"
        self.api_secret = api_secret if api_secret else "your_api_secret_here"
        
        if not self.api_key or not self.api_secret or self.api_key == "your_testnet_api_key_here":
            logger.warning("Binance API credentials are missing or default in .env file.")
            
        logger.info("Initializing Binance Client for Futures Testnet...")
        
        # Initializing python-binance client with testnet=True automatically 
        self.client = Client(self.api_key, self.api_secret, testnet=True)

        # Auto-sync timestamps to avoid 'outside of the recvWindow' errors due to local OS clock drift
        try:
            server_time = self.client.futures_time()['serverTime']
            local_time = int(time.time() * 1000)
            
            # Subtracting 1000ms to offset network latency calculating the difference, 
            # ensuring we never accidentally send a timestamp "in the future" to Binance.
            self.client.timestamp_offset = (server_time - local_time) - 1000
            logger.info(f"Synchronized time offset with Binance servers: {self.client.timestamp_offset}ms")
        except Exception as e:
            logger.warning(f"Failed to dynamically synchronize timestamp offset: {e}")

    def test_connection_and_balance(self):
        """
        Tests the connection to Testnet and fetches the account balance 
        to ensure the credentials work correctly.
        """
        try:
            logger.info("Pinging Binance Futures Testnet...")
            self.client.futures_ping()
            logger.info("Ping successful. We are connected to https://testnet.binancefuture.com.")
            
            logger.info("Fetching account balance...")
            balances = self.client.futures_account_balance()
            
            # Print out the USDT balance specifically if it exists
            usdt_balance = next((item for item in balances if item['asset'] == 'USDT'), None)
            
            if usdt_balance:
                logger.info(f"Testnet USDT Balance: {usdt_balance['balance']}")
            else:
                logger.info("Balance fetched successfully, but no USDT found.")
                
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect or fetch balance. Check your Testnet credentials: {e}")
            return False

def get_binance_client(api_key=None, api_secret=None):
    """
    Helper function to maintain compatibility with other modules.
    Returns the raw python-binance Client configured for Testnet.
    """
    bot_client = BinanceTestnetClient(api_key=api_key, api_secret=api_secret)
    return bot_client.client
