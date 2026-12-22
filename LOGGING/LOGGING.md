# `Logg_Config.py` — Logging Configuration Module

## Purpose

Provides a centralized, reusable logging configuration for the ATLASS-ELECTRO Python project. It configures log formatting, filtering, console output, error output, and persistent JSON log files so that application modules can use a consistent logging setup.

## Responsibilities

- **Centralized configuration:** Configure the Python logging system from one function.
- **Console logging:** Display readable log messages in standard output (`stdout`).
- **Error logging:** Send `ERROR` and `CRITICAL` messages to standard error (`stderr`).
- **Structured file logging:** Write one JSON object per line to `app.log`.
- **Exception details:** Include formatted traceback information when a log record contains exception information.
- **Log rotation:** Limit the size of the active log file and retain a configured number of backup files.
- **Third-party log control:** Reduce verbosity from the `urllib3` logger by setting its level to `WARNING`.

## Components

### `JsonFormatter`

**Purpose:** Convert a logging record into a JSON-formatted string.

**Fields written:**

- `time`: formatted timestamp of the log record.
- `level`: severity level, such as `INFO` or `ERROR`.
- `logger`: logger name.
- `message`: rendered log message.
- `exception`: optional formatted traceback when exception information is present.

The formatter uses `json.dumps(..., ensure_ascii=False)` so that non-ASCII characters can remain readable in the output.

### `BelowError`

**Purpose:** Prevent `ERROR` and `CRITICAL` messages from being emitted to `stdout` when they are already routed to `stderr`.

The filter accepts records whose numeric logging level is lower than `logging.ERROR` and rejects records at `ERROR` level or above.

### `setup_logging()`

**Purpose:** Create the log directory and apply the logging configuration.

The function configures two formatters, one filter, three handlers, the root logger, and a specific logging level for `urllib3`.

## Interface

### Function

```python
setup_logging(log_dir=None, console_level="INFO")
```

### Inputs

- `log_dir` (`str | pathlib.Path | None`, optional): Directory in which the log file is stored. If `None`, the intended default is a `logs` directory beside `Logg_Config.py`, for example `LOGGING/logs/`. If a directory is supplied, it overrides that default.
- `console_level` (`str`, optional): Minimum severity shown on `stdout`. Defaults to `"INFO"`; common values are `"DEBUG"`, `"INFO"`, `"WARNING"`, `"ERROR"`, and `"CRITICAL"`.

### Output

- Returns `None`.
- Creates the configured log directory if needed.
- Applies the logging configuration globally through `logging.config.dictConfig()`.
- Writes file logs to `app.log` in the configured log directory.

## Log destinations and behavior

| Destination | Minimum level | Formatter | Purpose |
|---|---|---|---|
| `stdout` | `console_level` (default `INFO`) | Console | Ordinary application messages and warnings; filtered to exclude `ERROR` and `CRITICAL` |
| `stderr` | `ERROR` | Console | Error and critical messages |
| File handler | `DEBUG` | JSON | Persistent records for all standard logging levels, from `DEBUG` upwards |

With the default `console_level="INFO"`, a `DEBUG` message is written to the file but not displayed on the console. An `ERROR` message is sent to `stderr` and the log file, not to `stdout`.

## File rotation

The file handler uses `logging.handlers.RotatingFileHandler` with the following configuration:

- `maxBytes = 5_000_000`: rotate the active log file at approximately 5 MB.
- `backupCount = 3`: retain up to three rotated backup files in addition to the active file.
- `encoding = "utf-8"`: write log data using UTF-8 encoding.

Example directory layout:

```text
LOGGING/
├── __init__.py
├── Logg_Config.py
└── logs/
    ├── app.log
    ├── app.log.1
    ├── app.log.2
    └── app.log.3
```

## Dependencies

- Python standard library:
  - `json`
  - `logging`
  - `logging.config`
  - `pathlib.Path`

No third-party package is required by this module itself.

## Integration

### Example project structure

```text
ATLASS-ELECTRO/
├── LOGGING/
│   ├── __init__.py
│   ├── Logg_Config.py
│   └── logs/
├── ETL_PIPELINES/
│   ├── __init__.py
│   └── extract.py
└── main.py
```

### Example usage

Run the application from the project root and import the configuration module:

```python
import logging
from LOGGING.Logg_Config import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

logger.debug("Detailed diagnostic information")
logger.info("ETL pipeline started")
logger.warning("Some records need review")
logger.error("Data extraction failed")

try:
    result = 10 / 0
except ZeroDivisionError:
    logger.exception("Example exception")
```

When running a module inside a package, execute it from the project root with module syntax, for example:

```powershell
python -m ETL_PIPELINES.extract
```

The module-based command assumes that `ETL_PIPELINES/extract.py` exists and that the current directory is the project root.

## Exceptions and operational considerations

- Directory creation may raise an `OSError` if the directory cannot be created or accessed.
- Applying an invalid logging configuration may raise a configuration-related exception, such as `ValueError` or `TypeError`.
- Opening or writing to the log file may fail if the process lacks filesystem permissions or the destination is unavailable.
- Call `setup_logging()` before emitting application logs so that the configured handlers and formatters are active.
- Calling `setup_logging()` reconfigures the application's logging system; avoid calling it repeatedly without a reason.
- The module configures logging globally, so tests should isolate or reset logging handlers when multiple tests configure logging independently.
- The `urllib3` level is set to `WARNING` to reduce lower-severity messages from that library.

## Design constraints

- **Logging only:** This module records application activity; it does not perform extraction, transformation, validation, or loading.
- **No business-specific fields:** The JSON formatter contains general-purpose fields and does not require identifiers such as `order_id` or `customer_id`.
- **Separate formatting from routing:** Formatters control message representation; filters control whether records pass; handlers control the destination.
- **Bounded file retention:** Log rotation avoids allowing the active log file to grow indefinitely, while retaining a limited number of backups.
- **Environment-specific configuration:** The log directory and console severity can be adjusted without changing the formatter and handler design.

## Maintenance note

The default-path behavior described above requires `setup_logging()` to use `log_dir=None` and set the default directory with:

```python
log_dir = Path(__file__).resolve().parent / "logs"
```

If the implementation instead defaults to `log_dir="logs"`, that relative path is resolved against the process's current working directory, not automatically against the folder containing `Logg_Config.py`.
