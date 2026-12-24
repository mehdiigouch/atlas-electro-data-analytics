import importlib
import logging
from pathlib import Path
from unittest.mock import call

import pandas as pd
import pytest


# Import the module containing the Extract class.
extract_module = importlib.import_module(
    "ETL_PIPELINES.EXTRACT.Extract"
)

Extract = extract_module.Extract


# ---------------------------------------------------------
# 1. Successful extraction
# ---------------------------------------------------------


def test_extract_data_returns_list_of_dataframes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that extract_data returns a list of DataFrames."""

    # Arrange
    file_path = str(tmp_path)
    expected_df = pd.DataFrame({"sales": [100, 200]})

    monkeypatch.setattr(
        extract_module,
        "check_file",
        lambda path: ["sales.csv"],
    )

    monkeypatch.setattr(
        extract_module.pd,
        "read_csv",
        lambda path: expected_df,
    )

    extractor = Extract(file_path)

    # Act
    result = extractor.extract_data()

    # Assert
    assert isinstance(result, list)
    assert len(result) == 1
    assert isinstance(result[0], pd.DataFrame)
    pd.testing.assert_frame_equal(result[0], expected_df)


def test_extract_data_reads_multiple_csv_files(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that every validated filename is read."""

    # Arrange
    file_path = str(tmp_path)

    file_list = ["sales.csv", "customers.csv"]

    sales_df = pd.DataFrame({"sales": [100, 200]})
    customers_df = pd.DataFrame({"customers": ["Ali", "Sara"]})

    expected_data = {
        f"{file_path}/sales.csv": sales_df,
        f"{file_path}/customers.csv": customers_df,
    }

    read_calls: list[str] = []

    monkeypatch.setattr(
        extract_module,
        "check_file",
        lambda path: file_list,
    )

    def mock_read_csv(path: str) -> pd.DataFrame:
        read_calls.append(path)
        return expected_data[path]

    monkeypatch.setattr(
        extract_module.pd,
        "read_csv",
        mock_read_csv,
    )

    extractor = Extract(file_path)

    # Act
    result = extractor.extract_data()

    # Assert
    assert len(result) == 2
    assert read_calls == [
        f"{file_path}/sales.csv",
        f"{file_path}/customers.csv",
    ]

    pd.testing.assert_frame_equal(result[0], sales_df)
    pd.testing.assert_frame_equal(result[1], customers_df)


def test_extract_data_returns_empty_list_when_no_files_found(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that no validated files produce an empty list."""

    # Arrange
    monkeypatch.setattr(
        extract_module,
        "check_file",
        lambda path: [],
    )

    def unexpected_read_csv(path: str) -> pd.DataFrame:
        pytest.fail("read_csv should not be called when no files exist")

    monkeypatch.setattr(
        extract_module.pd,
        "read_csv",
        unexpected_read_csv,
    )

    extractor = Extract(str(tmp_path))

    # Act
    result = extractor.extract_data()

    # Assert
    assert result == []


# ---------------------------------------------------------
# 2. Input and path handling
# ---------------------------------------------------------


def test_extract_data_uses_constructor_path(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that the constructor path is passed to check_file."""

    # Arrange
    file_path = str(tmp_path)
    received_paths = []

    def mock_check_file(path):
        received_paths.append(path)
        return []

    monkeypatch.setattr(
        extract_module,
        "check_file",
        mock_check_file,
    )

    extractor = Extract(file_path)

    # Act
    extractor.extract_data()

    # Assert
    assert received_paths == [file_path]


def test_extract_data_supports_path_object(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that a pathlib.Path works as the constructor argument."""

    # Arrange
    file_path = tmp_path
    expected_df = pd.DataFrame({"sales": [100]})

    monkeypatch.setattr(
        extract_module,
        "check_file",
        lambda path: ["sales.csv"],
    )

    monkeypatch.setattr(
        extract_module.pd,
        "read_csv",
        lambda path: expected_df,
    )

    extractor = Extract(file_path)

    # Act
    result = extractor.extract_data()

    # Assert
    assert len(result) == 1
    pd.testing.assert_frame_equal(result[0], expected_df)


# ---------------------------------------------------------
# 3. Validation failure
# ---------------------------------------------------------


def test_extract_data_propagates_validation_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that validation exceptions are re-raised."""

    # Arrange
    def mock_check_file(path):
        raise FileNotFoundError("No supported files found")

    monkeypatch.setattr(
        extract_module,
        "check_file",
        mock_check_file,
    )

    extractor = Extract(str(tmp_path))

    # Act and assert
    with pytest.raises(
        FileNotFoundError,
        match="No supported files found",
    ):
        extractor.extract_data()


# ---------------------------------------------------------
# 4. CSV reading failure
# ---------------------------------------------------------


def test_extract_data_propagates_csv_reading_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that CSV reading exceptions are re-raised."""

    # Arrange
    monkeypatch.setattr(
        extract_module,
        "check_file",
        lambda path: ["sales.csv"],
    )

    def mock_read_csv(path):
        raise pd.errors.ParserError("Invalid CSV content")

    monkeypatch.setattr(
        extract_module.pd,
        "read_csv",
        mock_read_csv,
    )

    extractor = Extract(str(tmp_path))

    # Act and assert
    with pytest.raises(
        pd.errors.ParserError,
        match="Invalid CSV content",
    ):
        extractor.extract_data()


# ---------------------------------------------------------
# 5. Logging
# ---------------------------------------------------------


def test_extract_data_logs_start_and_success(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Verify that extraction progress is logged."""

    # Arrange
    expected_df = pd.DataFrame({"sales": [100]})

    monkeypatch.setattr(
        extract_module,
        "check_file",
        lambda path: ["sales.csv"],
    )

    monkeypatch.setattr(
        extract_module.pd,
        "read_csv",
        lambda path: expected_df,
    )

    extractor = Extract(str(tmp_path))

    # Act
    with caplog.at_level(logging.DEBUG):
        extractor.extract_data()

    # Assert
    assert "Starting data extraction from:" in caplog.text
    assert "Found 1 file(s) to extract." in caplog.text
    assert "Files selected for extraction:" in caplog.text
    assert "Data extraction completed successfully." in caplog.text


def test_extract_data_logs_exception_when_extraction_fails(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Verify that an extraction failure is logged."""

    # Arrange
    monkeypatch.setattr(
        extract_module,
        "check_file",
        lambda path: ["sales.csv"],
    )

    def mock_read_csv(path):
        raise OSError("Unable to read file")

    monkeypatch.setattr(
        extract_module.pd,
        "read_csv",
        mock_read_csv,
    )

    extractor = Extract(str(tmp_path))

    # Act
    with caplog.at_level(logging.ERROR):
        with pytest.raises(OSError, match="Unable to read file"):
            extractor.extract_data()

    # Assert
    assert "Data extraction failed for path:" in caplog.text
    assert "Unable to read file" in caplog.text
