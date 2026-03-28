import logging
import os
from logging.handlers import RotatingFileHandler

def setup_logger(logger_name="binance_bot"):
    """
    Sets up a logger that logs to both a file and the console.
    """
    # Define log directory and file
    log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    log_file = os.path.join(log_dir, "bot.log")

    # Create logger
    logger = logging.getLogger(logger_name)
    logger.setLevel(logging.DEBUG)

    # Avoid adding multiple handlers if logger already exists
    if not logger.handlers:
        # Create handlers
        console_handler = logging.StreamHandler()
        file_handler = RotatingFileHandler(
            log_file, maxBytes=5 * 1024 * 1024, backupCount=5
        )

        # Set levels for handlers
        console_handler.setLevel(logging.INFO)
        file_handler.setLevel(logging.DEBUG)

        # Create formatters
        log_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

        # Add formatters to handlers
        console_handler.setFormatter(log_format)
        file_handler.setFormatter(log_format)

        # Add handlers to the logger
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

    return logger

# Expose a default logger instance
logger = setup_logger()
if __name__ == "__main__":
    logger.info("Logging is configured and ready to use.")
