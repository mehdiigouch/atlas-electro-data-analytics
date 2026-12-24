import logging
from collections.abc import Set
from pathlib import Path
from LOGGING.Logg_Config import setup_logging

# Create a logger for this module.


 # Get the directory containing VALIDATION.PY
CURRENT_DIR = Path(__file__).resolve().parent

# Specify the existing LOGS folder
LOG_DIR = CURRENT_DIR / "Check_Me_Logs"

# Configure logging
setup_logging(LOG_DIR, "DEBUG")
logger = logging.getLogger(__name__)





# Define the default file extensions supported by the application.
ALLOWED_EXTENSIONS: frozenset[str] = frozenset(
    {".csv", ".json", ".xlsx" , ".parquet"}
)


class FileValidationError(ValueError):
    """
    [DESCRIPTION] :

        Custom exception raised when a file fails the validation
        requirements defined by the application.

        Used to indicate that a file has an unsupported extension
        when validating a single-file input.

        Inherits from ValueError, allowing file validation errors
        to be handled as value-related exceptions.


    [INPUTS] :

        --> message (str) :
            Description of the file validation failure.

            Typically specifies the unsupported file extension.


    [OUTPUT] :

        --> FileValidationError :
            Exception instance containing the validation error
            message.


    [EXCEPTIONS] :

        --> No custom exceptions are raised during initialization
            beyond the standard ValueError behavior.


    [WARNING] :

        --> This exception is used for unsupported file extensions.
            Missing paths and invalid path types are handled using
            other exception types.

        --> Empty files are skipped by check_filee() rather than
            raising this exception.

    """


def check_file(
    file_path: str | Path,
    allowed_extensions: Set[str] = ALLOWED_EXTENSIONS,
) -> list[str]:
    """
    [DESCRIPTION] :

        Validate a single file or search a directory for supported
        files, returning the filenames of valid, non-empty files.

        Converts the provided path into a pathlib.Path object
        and normalizes the allowed extensions by converting them
        to lowercase and adding a leading dot when necessary.

        Supports two input scenarios:

            1. Single-file input:
               Validates the file's extension and checks whether
               the file is empty.

               Raises FileValidationError if the extension is
               unsupported.

            2. Directory input:
               Searches the directory's immediate contents for
               regular files with supported extensions.

               Sorts candidate files alphabetically by filename,
               ignoring case.

               Skips empty files and continues checking the
               remaining candidates.

        Logs the beginning of validation, discovered candidate
        files, skipped empty files, successful completion, and
        errors with their tracebacks.

        Returns only the filenames of valid files, without their
        directory paths.

        Re-raises exceptions after logging them so that the
        calling code can handle failures appropriately.


    [INPUTS] :

        --> file_path (str | Path) :
            Path to a file or directory that must be validated.

            Accepts a string path or an existing pathlib.Path
            object.

            If the path points to a file, only that file is
            validated.

            If the path points to a directory, its immediate
            contents are searched for supported regular files.

            Subdirectories are not searched recursively.


        --> allowed_extensions (collections.abc.Set[str]) :
            Collection of file extensions accepted by the
            validation process.

            Extensions may be provided with or without a leading
            dot and are normalized to lowercase before comparison.

            Examples:
                {".csv", ".json", ".xlsx"}
                {"csv", "json", "xlsx"}

            Default:
                frozenset({".csv", ".json", ".xlsx"})


    [OUTPUT] :

        --> list[str] :
            Returns a list containing the filenames of valid,
            non-empty files.

            Each element contains only the filename, without
            its parent directory path.

            For a single-file input, the list contains the
            filename if validation succeeds.

            For a directory input, the list contains all valid
            candidate filenames in alphabetical order, ignoring
            case when sorting.

            Empty files are excluded from the returned list.

            The function does not read or process file contents.


    [EXCEPTIONS] :

        --> FileNotFoundError :
            Raised when the provided path does not exist.

            Also raised when a directory contains no regular
            files with supported extensions.

            The exception is logged and re-raised.


        --> FileValidationError :
            Raised when a single-file input has an extension
            that is not included in the normalized collection
            of allowed extensions.

            The exception is logged and re-raised.


        --> ValueError :
            Raised when the provided path exists but is neither
            a regular file nor a directory.

            FileValidationError also inherits from ValueError.


        --> OSError :
            May be raised when the application cannot access
            the filesystem or retrieve file metadata.

            The exception is logged with its traceback and
            re-raised.


        --> TypeError :
            May be raised when the provided arguments have
            incompatible types, such as an invalid path value
            or an extension collection containing non-string
            elements.

            The exception is logged and re-raised.


    [WARNING] :

        --> Directory scanning is not recursive. Files inside
            nested subdirectories are not discovered.

        --> For directory input, files with unsupported
            extensions are filtered out before validation.
            They are ignored rather than raising
            FileValidationError.

        --> For single-file input, an unsupported extension
            raises FileValidationError.

        --> Empty files are skipped rather than treated as
            validation errors. Consequently, a directory may
            produce an empty result list if all candidate files
            are empty.

        --> If a directory contains no supported candidate files,
            FileNotFoundError is raised before individual files
            are validated.

        --> The function validates extensions and file sizes only.
            It does not verify file contents, file format integrity,
            or whether the data can be successfully loaded.

        --> File extensions are compared case-insensitively.
            Custom extensions should be provided as strings.

        --> The function returns filenames rather than full paths.
            If files from different directories must be processed
            later, retain their directory paths separately.

    """

    # 1. Log the beginning of the operation.
    # Record the original input so the validation process can
    # be traced in the application logs.
    logger.info("Starting file validation: %s", file_path)

    try:
        # 2. Convert the input into a Path object.
        # Path provides filesystem operations for checking
        # whether the input is a file or directory.
        path = Path(file_path)

        # 3. Normalize the allowed extensions.
        # Convert each extension to lowercase and ensure it
        # begins with a dot, so ".CSV" and "csv" become ".csv".
        extensions = {
            extension.lower()
            if extension.startswith(".")
            else f".{extension.lower()}"
            for extension in allowed_extensions
        }

        # Log the normalized extensions for debugging.
        logger.debug("Allowed extensions: %s", sorted(extensions))

        # 4. Verify that the path exists.
        # Stop the operation if the specified file or directory
        # cannot be found.
        if not path.exists():
            raise FileNotFoundError(
                f"Path does not exist: {path}"
            )

        # 5. Build the list of candidate files.
        # If the input is a regular file, validate that file alone.
        if path.is_file():
            candidates = [path]

        # If the input is a directory, search its immediate contents
        # for regular files with supported extensions.
        elif path.is_dir():
            candidates = sorted(
                (
                    item
                    for item in path.iterdir()
                    if item.is_file()
                    and item.suffix.lower() in extensions
                ),
                # Sort filenames alphabetically without distinguishing
                # between uppercase and lowercase characters.
                key=lambda item: item.name.lower(),
            )

            # Raise an exception if no supported candidate files
            # were found in the directory.
            if not candidates:
                raise FileNotFoundError(
                    f"No supported files found in folder: {path}"
                )

        # Reject paths that exist but are neither regular files
        # nor directories.
        else:
            raise ValueError(
                f"Path is neither a regular file nor a directory: {path}"
            )

        # 6. Log the supported candidate files discovered.
        # Display their count and filenames to make the discovery
        # process easier to monitor.
        logger.info(
            "Found %d supported candidate file(s): %s",
            len(candidates),
            [candidate.name for candidate in candidates],
        )

        # 7. Initialize a list to collect valid filenames.
        # Only filenames that pass the validation checks will
        # be added to this list.
        valid_files: list[str] = []

        # Process each candidate file individually.
        for candidate in candidates:

            # Reject unsupported extensions for a single-file input.
            # Directory candidates have already been filtered by
            # extension, so this check primarily affects file input.
            if candidate.suffix.lower() not in extensions:
                raise FileValidationError(
                    f"Unsupported file extension: "
                    f"{candidate.suffix!r}"
                )

            # Check whether the candidate file is empty.
            # If its size is zero bytes, log a warning and skip it
            # without interrupting validation of the remaining files.
            if candidate.stat().st_size == 0:
                logger.warning(
                    "Skipping empty file: %s",
                    candidate.name,
                )
                continue

            # Add the validated filename to the result list.
            # Store only the filename, not the full filesystem path.
            valid_files.append(candidate.name)

        # 8. Log the final list of valid filenames.
        # Record the number of files that passed validation.
        logger.info(
            "File validation completed. "
            "Found %d valid file(s): %s",
            len(valid_files),
            valid_files,
        )

        # 9. Return the valid filenames to the calling code.
        return valid_files

    except Exception:
        # 10. Log any exception raised during the operation.
        # logger.exception() includes the traceback, helping
        # identify where and why the validation failed.
        logger.exception(
            "File validation failed: %s",
            file_path,
        )

        # Re-raise the original exception without suppressing it,
        # allowing the calling code to handle the failure.
        raise