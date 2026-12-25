from pathlib import Path
import logging
from LOGGING.Logg_Config import setup_logging
import pandas as pd
import sys
from DATA_PROCESSING.FILE_CHECKER.Check_Me import check_file


# Get the directory containing Extract.py.
CURRENT_DIR = Path(__file__).resolve().parent

# Specify the directory where extraction logs will be stored.
LOG_DIR = CURRENT_DIR / "Extract_Logs"

# Initialize the logging system with DEBUG-level console logging.
setup_logging(LOG_DIR, "DEBUG")

# Create a logger associated with the current module.
logger = logging.getLogger(__name__)


class Extract:
    """
    [DESCRIPTION] :

        Responsible for extracting data from CSV files located
        in a specified directory.

        Uses the check_file() function to validate and retrieve
        the filenames selected for extraction.

        Uses pandas.read_csv() to load each selected CSV file
        into a pandas DataFrame.

        Collects the extracted DataFrames into a list and logs
        the progress, successful completion, and any extraction
        failures.

        The class separates file validation from data extraction
        by delegating file checking to the check_file() function.


    [INPUTS] :

        --> path (Path) :
            Path to the directory containing the CSV files
            to be extracted.

            Stored as an instance attribute and used by
            extract_data() to validate and locate the files.

            The implementation expects a path compatible with
            the path concatenation performed during extraction.


    [OUTPUT] :

        --> Extract :
            Returns an instance of the Extract class with the
            provided path stored in self.path.

            The constructor does not extract or load any data.


    [EXCEPTIONS] :

        --> No custom exceptions are explicitly raised by
            the constructor.

        --> TypeError :
            May be raised if the provided path is incompatible
            with the operations performed by the class.


    [WARNING] :

        --> The constructor only stores the provided path.
            File validation and data extraction occur when
            extract_data() is called.

        --> The path must be compatible with the string
            concatenation used in extract_data().

        --> Logging is configured at the module level before
            an Extract instance is created.

    """

    def __init__(
            
            self,
            path: Path
            
            ):
        """
        [DESCRIPTION] :

            Initialize the Extract instance and store the path
            used to locate the files to be extracted.

            Does not perform file validation or read any data.


        [INPUTS] :

            --> path (Path) :
                Path to the directory containing the files
                selected for extraction.


        [OUTPUT] :

            --> None :
                Initializes the instance by assigning the
                provided path to self.path.


        [EXCEPTIONS] :

            --> No custom exceptions are explicitly raised.

            --> TypeError :
                May occur if the supplied value is incompatible
                with subsequent path operations.


        [WARNING] :

            --> The path is stored without checking whether
                the directory exists or contains valid files.

            --> The current implementation does not convert
                path into a string or normalize it.

        """

        # Store the provided directory path for later extraction.
        self.path = path

    def extract_data(self) -> list[pd.DataFrame]:
        """
        [DESCRIPTION] :

            Validate and extract CSV files from the directory
            associated with the current Extract instance.

            Logs the beginning of the extraction process, calls
            check_file() to validate and retrieve the filenames,
            and reads each selected CSV file using pandas.read_csv().

            Stores each loaded DataFrame in a list and logs the
            number of files selected and successfully extracted.

            If an exception occurs during validation or extraction,
            logs the error with its traceback and re-raises it.


        [INPUTS] :

            --> None :
                Uses the path stored in self.path during
                instance initialization.

                The check_file() function receives this path
                to validate and identify the files to extract.


        [OUTPUT] :

            --> list[pandas.DataFrame] :
                Returns a list containing one pandas DataFrame
                for each CSV file successfully read.

                Each DataFrame represents the contents of a
                corresponding CSV file.

                Returns an empty list if check_file() returns
                an empty list of filenames.


        [EXCEPTIONS] :

            --> Exception :
                Any exception raised during file validation,
                CSV reading, logging, or other operations inside
                the try block is logged and re-raised.

            --> File-related exceptions :
                May occur if a selected file cannot be accessed
                or read.

            --> pandas.errors.ParserError :
                May occur if a CSV file contains malformed data
                that pandas cannot parse.

            --> TypeError :
                May occur if the path or data passed to an
                operation has an incompatible type.

            --> Other exceptions :
                Exceptions raised by check_file(), pandas.read_csv(),
                or other operations are not suppressed.


        [WARNING] :

            --> The implementation reads files using
                pandas.read_csv(), so the selected files must
                contain CSV data compatible with pandas.

            --> Although check_file() validates the files,
                the exact validation rules depend on its
                implementation.

            --> The expression self.path + "/" + itr requires
                self.path to support string concatenation.
                A pathlib.Path object does not support this
                operation with strings.

            --> If self.path is a pathlib.Path object, the
                current path expression may raise TypeError
                before the CSV file is read.

            --> All extracted DataFrames are stored in memory.
                Large files or numerous files may require
                substantial memory.

            --> The function logs and re-raises exceptions
                rather than recovering from individual file
                extraction failures.

        """

        # Event 1: Log the beginning of the extraction process.
        # Record the source path to help track the operation.
        logger.info("Starting data extraction from: %s", self.path)

        try:
            # Event 2: Validate the source files.
            # check_file() is responsible for determining which
            # filenames are eligible for extraction.
            file_list: list[str] = check_file(self.path)

            # Log the number of files selected for extraction.
            logger.info("Found %d file(s) to extract.", len(file_list))

            # Log the filenames selected for extraction at DEBUG level.
            logger.debug("Files selected for extraction: %s", file_list)

            # Event 3: Read each selected CSV file into a DataFrame.
            # The list comprehension iterates over the filenames,
            # constructs a file path, and loads each CSV file.
            data_list: list[pd.DataFrame] = [
                pd.read_csv(self.path + "/" + itr)
                for itr in file_list
            ]

            # Event 4: Log successful completion of extraction.
            # Report the number of DataFrames created.
            logger.info(
                "Data extraction completed successfully. "
                "Extracted %d DataFrame(s).",
                len(data_list),
            )

            # Event 5: Return the extracted DataFrames to the caller.
            return data_list

        except Exception:
            # Event 6: Log any exception raised during validation
            # or extraction, including its traceback.
            logger.exception(
                "Data extraction failed for path: %s",
                self.path,
            )

            # Re-raise the original exception so that the caller
            # can handle the failure appropriately.
            raise