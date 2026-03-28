import sys
import os
import questionary
from bot.logging_config import logger
from bot.client import BinanceTestnetClient
from bot.orders import place_futures_order, place_stop_limit_order
from bot.validators import validate_all_inputs
from dotenv import load_dotenv

load_dotenv()

def print_error(msg: str):
    """Prints a styled red error message using questionary."""
    questionary.print(msg, style="bold italic fg:red")

def main():
    questionary.print("\n🔥 Binance Futures Testnet Interactive Bot 🔥\n", style="bold fg:cyan")
    
    try:
        # Initialize client directly inside try-except to parse env flaws cleanly
        bot_client = BinanceTestnetClient()
        client_instance = bot_client.client
    except ValueError:
        print_error("Configuration Error: Please verify your .env file credentials.")
        sys.exit(1)
    except Exception as e:
        print_error(f"Unexpected error initializing client: {e}")
        sys.exit(1)

    # 1. Action Type: Test vs Order
    action = questionary.select(
        "What would you like to do?",
        choices=[
            "Test Account Connection & Balance",
            "Place a Futures Order",
            "Exit"
        ]
    ).ask()

    if not action or action == "Exit":
        questionary.print("Goodbye!", style="fg:yellow")
        sys.exit(0)

    if action == "Test Account Connection & Balance":
        questionary.print("\nRunning test diagnostics...", style="fg:cyan")
        if not bot_client.test_connection_and_balance():
            print_error("Failed to authenticate or fetch balance. Check bot.log for diagnostic trace.")
        sys.exit(0)

    # 2. Proceed to Place a Futures Order
    
    # Let the user know where exactly their operation details are written
    log_path = os.path.join(os.getcwd(), "logs", "bot.log")
    questionary.print("\n📁 Diagnostic files routing to output log:")
    questionary.path("Log Destination:", default=log_path).ask()

    symbol = questionary.select(
        "\nSelect Trading Symbol:",
        choices=["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "Other (Manual Input)"]
    ).ask()

    if symbol == "Other (Manual Input)":
        symbol = questionary.text(
            "Enter custom symbol (e.g. ADAUSDT):",
            validate=lambda text: len(text) > 4 and text.isalnum() or "Must be alphanumeric (>4 chars)"
        ).ask()
        
    symbol = symbol.upper()

    side = questionary.select(
        "Select Order Side:",
        choices=["BUY", "SELL"]
    ).ask()

    order_type = questionary.select(
        "Select Order Type:",
        choices=["MARKET", "LIMIT", "STOP_LIMIT"]
    ).ask()

    quantity = questionary.text(
        "Enter Quantity (e.g. 0.05):",
        validate=lambda text: text.replace('.','',1).isdigit() and float(text) > 0 or "Quantity must be a positive float"
    ).ask()
    quantity = float(quantity)

    price = None
    stop_price = None

    if order_type in ["LIMIT", "STOP_LIMIT"]:
        price = questionary.text(
            "Enter limit Execution Price:",
            validate=lambda text: text.replace('.','',1).isdigit() and float(text) > 0 or "Price must be a positive float"
        ).ask()
        price = float(price)

    if order_type == "STOP_LIMIT":
        stop_price = questionary.text(
            "Enter Trigger Stop Price:",
            validate=lambda text: text.replace('.','',1).isdigit() and float(text) > 0 or "Stop Price must be a positive float"
        ).ask()
        stop_price = float(stop_price)

    # 3. Validation Sequence
    if not validate_all_inputs(symbol, side, order_type, quantity, price):
        print_error("\n❌ Internal Validation Pre-check Failed. Configuration rejected over parameter inconsistency. Please review bot.log.")
        sys.exit(1)

    questionary.print("\n✅ Verification Pre-check passed perfectly.", style="fg:green")

    # Final confirmation
    summary = f"You are about to {side} {quantity} {symbol} using a {order_type} execution."
    if order_type == "LIMIT":
        summary += f"\n💰 Target Price: {price}"
    if order_type == "STOP_LIMIT":
        summary += f"\n🛑 Stop Trigger: {stop_price} -> 💰 Limit Execution: {price}"
        
    questionary.print(summary + "\n", style="bold fg:yellow")

    confirm = questionary.confirm("Dispatch this order directly to Binance?").ask()

    if not confirm:
        questionary.print("Execution cancelled cleanly.", style="fg:yellow")
        sys.exit(0)

    questionary.print(f"\n🚀 Submitting {order_type} execution request to Binance Testnet...", style="fg:cyan")

    # 4. Dispatch natively to client
    try:
        if order_type == "STOP_LIMIT":
            response = place_stop_limit_order(
                client=client_instance,
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=price,
                stop_price=stop_price
            )
        else:
            response = place_futures_order(
                client=client_instance,
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price
            )
            
        print("\n" + "="*45)
        print("               ORDER SUMMARY               ")
        print("="*45)
        
        if response and response.get('status') != 'FAILED':
            order_id = response.get('orderId', 'UNKNOWN')
            status = response.get('status', 'SUBMITTED')
            
            questionary.print(f"🎯 RESULT  : SUCCESS", style="bold fg:green")
            questionary.print(f"📦 ORDER ID: {order_id}", style="fg:white")
            questionary.print(f"🔄 STATUS  : {status}", style="fg:white")
        else:
            print_error(f"💢 RESULT  : FAILURE")
            print_error(f"⚠️ MESSAGE : Review bot.log for exact Binance API error message.")
            
        print("="*45 + "\n")

    except Exception as e:
        print_error(f"\n❌ CRITICAL ERROR: Execution crashed during final dispatch processing. Exception: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
