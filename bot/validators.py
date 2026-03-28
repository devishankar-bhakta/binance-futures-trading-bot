from bot.logging_config import logger

def validate_symbol(symbol: str) -> bool:
    """
    Validate symbol is uppercase and alphanumeric (e.g., BTCUSDT).
    """
    if not isinstance(symbol, str) or not symbol.isalnum() or not symbol.isupper():
        logger.warning(f"Invalid symbol: '{symbol}'. Must be uppercase alphanumeric (e.g., 'BTCUSDT').")
        return False
    return True

def validate_side(side: str) -> bool:
    """
    Validate side is exactly BUY or SELL.
    """
    if not isinstance(side, str) or side.upper() not in ["BUY", "SELL"]:
        logger.warning(f"Invalid side: '{side}'. Must be BUY or SELL.")
        return False
    return True

def validate_order_type(order_type: str) -> bool:
    """
    Validate order type is exactly MARKET, LIMIT, STOP_LIMIT, or STOP_LOSS_LIMIT.
    """
    if not isinstance(order_type, str) or order_type.upper() not in ["MARKET", "LIMIT", "STOP_LIMIT", "STOP_LOSS_LIMIT"]:
        logger.warning(f"Invalid order type: '{order_type}'. Must be MARKET, LIMIT, or STOP_LIMIT.")
        return False
    return True

def validate_quantity(quantity) -> bool:
    """
    Validate quantity is a positive float number.
    """
    try:
        q = float(quantity)
        if q <= 0:
            logger.warning(f"Invalid quantity: {quantity}. Must be a positive number greater than zero.")
            return False
        return True
    except (ValueError, TypeError):
        logger.warning(f"Invalid quantity: {quantity}. Must be a valid positive float.")
        return False

def validate_price(order_type: str, price) -> bool:
    """
    Validate price. Required to be a positive float ONLY if the type is LIMIT or STOP_LIMIT.
    """
    if isinstance(order_type, str) and order_type.upper() in ["LIMIT", "STOP_LIMIT", "STOP_LOSS_LIMIT"]:
        if price is None:
            logger.warning("Missing price: A positive float price is required for LIMIT and STOP_LIMIT orders.")
            return False
        try:
            p = float(price)
            if p <= 0:
                logger.warning(f"Invalid price: {price}. Must be a positive number greater than zero.")
                return False
            return True
        except (ValueError, TypeError):
            logger.warning(f"Invalid price: {price}. Must be a valid positive float.")
            return False
            
    # If order_type is not LIMIT (e.g., MARKET), we don't strictly require validating the price.
    return True

def validate_all_inputs(symbol: str, side: str, order_type: str, quantity: float, price: float = None) -> bool:
    """
    Convenience function to run all validations at once.
    """
    # Evaluate sequentially so the logger triggers for the first invalid parameter
    if not validate_symbol(symbol):
        return False
    if not validate_side(side):
        return False
    if not validate_order_type(order_type):
        return False
    if not validate_quantity(quantity):
        return False
    if not validate_price(order_type, price):
        return False
        
    return True
