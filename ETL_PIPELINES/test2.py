import logging
from LOGGING.Logg_Config import setup_logging


# Initialize logging system
setup_logging(log_dir="ETL_PIPELINES", console_level="DEBUG")

# Create application logger
logger = logging.getLogger("logging_test")


# Test logging levels
logger.debug("This is a DEBUG message")

logger.info("Logging system initialized successfully")

logger.warning("This is a WARNING message")

logger.error("This is an ERROR message")

logger.critical("This is a CRITICAL message")


# Test exception logging
try:
    result = 10 / 0

except ZeroDivisionError:
    logger.exception("An exception occurred during execution")


logger.info("Logging tests completed")