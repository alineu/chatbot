# logging_config.py
import logging
from logging.handlers import RotatingFileHandler

# Set up the log file path and log rotation configuration
log_file = 'chat_logs.log'

# Create the logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)  # Log all levels DEBUG and above

# Create a console handler and set level to INFO
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)

# Create a file handler with rotating log files
file_handler = RotatingFileHandler(log_file, maxBytes=10**6, backupCount=5)  # 1MB per log file, keep 5 backups
file_handler.setLevel(logging.DEBUG)

# Create a log format
log_format = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
console_handler.setFormatter(log_format)
file_handler.setFormatter(log_format)

# Add the handlers to the logger
logger.addHandler(console_handler)
logger.addHandler(file_handler)

# You can import this logger anywhere in the application
