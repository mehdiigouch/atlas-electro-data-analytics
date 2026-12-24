import json
import logging
import logging.config
from pathlib import Path


class JsonFormatter(logging.Formatter):
    """
    [DESCRIPTION] :

        Custom logging formatter responsible for converting
        logging records into JSON formatted strings.

        Captures general logging information such as timestamp,
        severity level, logger name, and message.

        Includes exception traceback information when available.

        Generates one JSON object per log line.


    [INPUTS] :

        --> record (logging.LogRecord) :
            Logging record containing the event information
            to be formatted.


    [OUTPUT] :

        --> formatted_log (str) :
            JSON string containing the formatted logging record.


    [EXCEPTIONS] :

        --> TypeError :
            May occur if the data cannot be serialized into JSON.


    [WARNING] :

        --> Make sure the logging record contains serializable
            information before converting it into JSON.

    """

    def format(self, record):
        data = {
            "time": self.formatTime(record),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        if record.exc_info:
            data["exception"] = self.formatException(record.exc_info)

        return json.dumps(data, ensure_ascii=False)


class BelowError(logging.Filter):
    """
    [DESCRIPTION] :

        Custom logging filter responsible for preventing ERROR
        and CRITICAL messages from being displayed in stdout.

        Allows log records whose severity level is below ERROR.

        This prevents error messages from appearing twice in
        the terminal when separate stdout and stderr handlers
        are configured.


    [INPUTS] :

        --> record (logging.LogRecord) :
            Logging record containing the severity level
            to be evaluated.


    [OUTPUT] :

        --> bool :
            True  : Allow the logging record.
            False : Reject the logging record.


    [EXCEPTIONS] :

        --> No custom exceptions are raised by this filter.


    [WARNING] :

        --> This filter is designed to be used with the stdout
            handler. Do not apply it to the stderr handler,
            because ERROR and CRITICAL messages must reach stderr.

    """

    def filter(self, record):
        return record.levelno < logging.ERROR


def setup_logging(log_dir : str, console_level : str):
    """
    [DESCRIPTION] :

        Initialize and configure the application's centralized
        logging system.

        Creates the log directory and configures the logging
        infrastructure, including formatters, filters, handlers,
        and loggers.

        Directs application log messages to three destinations:

            1. stdout : Normal console output.
            2. stderr : Error and critical messages.
            3. File   : Persistent JSON logging with automatic
                        file rotation.

        Applies the logging configuration globally using
        logging.config.dictConfig().


    [INPUTS] :

        --> log_dir (str) :
            Directory where application log files will be stored.

            Default: "logs"

        --> console_level (str) :
            Minimum severity level displayed in stdout.

            Accepted standard levels:
                DEBUG
                INFO
                WARNING
                ERROR
                CRITICAL

            Default: "INFO"


    [OUTPUT] :

        --> None :
            Configures the application's logging system.

            Creates the log directory and initializes the
            configured logging handlers.


    [EXCEPTIONS] :

        --> OSError :
            Raised if the log directory cannot be created or
            the log file cannot be accessed.

        --> ValueError / TypeError :
            May be raised if the logging configuration contains
            invalid values or parameters.


    [WARNING] :

        --> Make sure the application has permission to create
            directories and write log files.

        --> Call setup_logging() before generating application
            log messages.

        --> Calling this function reconfigures the logging
            configuration of the application.

        --> Avoid initializing the logging system multiple times
            unnecessarily.

    """

    if log_dir is None:
            log_dir = Path(__file__).resolve().parent / "logs"
    else:
            log_dir = Path(log_dir)
    
    log_dir.mkdir(parents=True, exist_ok=True)

    config = {
        "version": 1,
        "disable_existing_loggers": False,

        "formatters": {
            "console": {
                "format": "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
                "datefmt": "%H:%M:%S",
            },
            "json": {"()": JsonFormatter},
        },

        "filters": {
            "below_error": {"()": BelowError},
        },

        "handlers": {
            "stdout": {
                "class": "logging.StreamHandler",
                "level": console_level,
                "formatter": "console",
                "filters": ["below_error"],
                "stream": "ext://sys.stdout",
            },

            "stderr": {
                "class": "logging.StreamHandler",
                "level": "ERROR",
                "formatter": "console",
                "stream": "ext://sys.stderr",
            },

            "file": {
                "class": "logging.handlers.RotatingFileHandler",
                "level": "DEBUG",
                "formatter": "json",
                "filename": str(log_dir / "app.log"),
                "maxBytes": 5_000_000,
                "backupCount": 3,
                "encoding": "utf-8",
            },
        },

        "root": {
            "level": "DEBUG",
            "handlers": ["stdout", "stderr", "file"],
        },

        "loggers": {
            "urllib3": {"level": "WARNING"},
        },
    }

    logging.config.dictConfig(config)