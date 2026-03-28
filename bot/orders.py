from binance.exceptions import BinanceAPIException
from bot.logging_config import logger
from bot.validators import validate_all_inputs
import requests

def place_futures_order(client, symbol: str, side: str, order_type: str, quantity: float, price: float = None):
    """
    Submits a trading order to Binance Futures Testnet after validating parameters.
    Handles both MARKET and LIMIT orders. Logs the request parameters and raw response.
    """
    if not validate_all_inputs(symbol, side, order_type, quantity, price):
        logger.error("Validation failed. Order sequence aborted.")
        return None

    # Construct the base parameter dictionary
    params = {
        'symbol': symbol,
        'side': side,
        'type': order_type,
        'quantity': quantity,
        'recvWindow': 60000
    }
    
    # Inject LIMIT-specific parameters
    if order_type.upper() == 'LIMIT':
        params['price'] = price
        params['timeInForce'] = 'GTC'

    logger.info(f"Initiating {order_type} execution plan for {quantity} {symbol} (Side: {side}).")
    logger.debug(f"Raw API Request parameters: {params}")
    
    try:
        # Dynamically execute futures trade execution using expanded keyword arguments
        response = client.futures_create_order(**params)
        
        # Log successful completion and raw return response map
        logger.info(f"Trade successfully placed! Tracking Order ID: {response.get('orderId')}")
        logger.debug(f"Raw API Response: {response}")
        
        # Structure the dictionary exactly as requested for CLI display
        return {
            'orderId': response.get('orderId', 'UNKNOWN'),
            'status': response.get('status', 'SUBMITTED')
        }
        
    except BinanceAPIException as e:
        logger.error(f"Binance API Exception - Status Code: {e.status_code}, Details: {e.message}")
        return None
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Network/Connectivity error occurred while reaching Binance servers: {e}")
        return None
        
    except Exception as e:
        logger.error(f"An unexpected systematic fault occurred executing order protocol: {e}")
        return {
            'orderId': 'UNKNOWN',
            'status': 'FAILED'
        }

def place_stop_limit_order(client, symbol: str, side: str, quantity: float, price: float, stop_price: float):
    """
    Submits a STOP_LOSS_LIMIT order to Binance Futures Testnet.
    
    Difference between stopPrice and price:
    - stopPrice (Trigger): The activation threshold. The order remains invisible to the 
      order book until the market reaches this exact stopPrice.
    - price (Execution Limit): Once the stopPrice is triggered, the order converts into a LIMIT
      order at this specific `price`. This guarantees the price you execute at (or better), 
      but does not guarantee the order will fill if the market moves past it rapidly.
    """
    if not validate_all_inputs(symbol, side, "STOP_LIMIT", quantity, price):
        logger.error("Validation failed. STOP_LIMIT order sequence aborted.")
        return None
        
    if stop_price <= 0:
        logger.error(f"Invalid stop_price: {stop_price}. Must be positive.")
        return None
        
    try:
        # Fetch current market price to validate logical stop placement
        ticker = client.futures_symbol_ticker(symbol=symbol.upper())
        current_price = float(ticker['price'])
        
        # Validation for Stop-Loss logic placement
        side_upper = side.upper()
        if side_upper == 'SELL':
            # Selling to stop loss means the trigger MUST be BELOW current market price.
            if stop_price >= current_price:
                logger.error(f"Logic Error: SELL stop loss must have a stopPrice ({stop_price}) BELOW the current market price ({current_price}).")
                return None
        elif side_upper == 'BUY':
            # Buying to stop loss (short covering) means the trigger MUST be ABOVE current market price.
            if stop_price <= current_price:
                logger.error(f"Logic Error: BUY stop loss must have a stopPrice ({stop_price}) ABOVE the current market price ({current_price}).")
                return None
    except BinanceAPIException as e:
        logger.error(f"Failed to fetch market ticker for validation. Status Code: {e.status_code}, Details: {e.message}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error fetching current price for {symbol}: {e}")
        return None

    params = {
        'symbol': symbol.upper(),
        'side': side_upper,
        'type': 'STOP',
        'quantity': quantity,
        'price': price,
        'stopPrice': stop_price,
        'timeInForce': 'GTC',
        'recvWindow': 60000
    }
    
    logger.info(f"Initiating STOP limit execution plan for {quantity} {symbol} (Side: {side}).")
    logger.debug(f"Raw API Request parameters: {params}")
    
    try:
        response = client.futures_create_order(**params)
        
        logger.info(f"Stop-Limit Trade placed! Tracking Order ID: {response.get('orderId')}")
        logger.debug(f"Raw API Response: {response}")
        
        # Return a structured dictionary for the CLI
        return {
            'orderId': response.get('orderId', 'UNKNOWN'),
            'status': response.get('status', 'SUBMITTED')
        }
        
    except BinanceAPIException as e:
        logger.error(f"Binance API Exception - Status Code: {e.status_code}, Details: {e.message}")
        return None
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Network/Connectivity error occurred while reaching Binance servers: {e}")
        return None
        
    except Exception as e:
        logger.error(f"An unexpected systematic fault occurred executing STOP LIMIT order protocol: {e}")
        return None
