# File Validation

## Description

Provides file validation functionality to ensure that input files meet the application's basic requirements before processing.

## Components

- **`FileValidationError`**: Custom exception for unsupported file extensions and empty files.
- **`check_file()`**: Validates file existence, extension, and size, logs validation results, and returns a list of files names .

## Supported Formats

CSV, Excel (`.xlsx`), JSON, and Parquet (`.parquet`).

