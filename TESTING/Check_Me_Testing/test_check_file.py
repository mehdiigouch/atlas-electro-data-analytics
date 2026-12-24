import logging
from pathlib import Path

import pytest

from DATA_PROCESSING.FILE_CHECKER.Check_Me import check_file, FileValidationError


# ---------------------------------------------------------
# 1. Validate a single file
# ---------------------------------------------------------


@pytest.mark.parametrize(
    "filename",
    [
        "sales.csv",
        "customers.json",
        "products.xlsx",
    ],
)
def test_check_filee_valid_file_returns_filename(
    tmp_path: Path,
    filename: str,
) -> None:
    """Verify that a supported, non-empty file returns its name."""

    file_path = tmp_path / filename
    file_path.write_text("test data", encoding="utf-8")

    result = check_file(file_path)

    assert result == [filename]


def test_check_filee_returns_filename_not_full_path(
    tmp_path: Path,
) -> None:
    """Verify that the result contains only the filename."""

    file_path = tmp_path / "sales.csv"
    file_path.write_text("test data", encoding="utf-8")

    result = check_file(file_path)

    assert result == ["sales.csv"]
    assert str(file_path) not in result


def test_check_filee_accepts_uppercase_extension(
    tmp_path: Path,
) -> None:
    """Verify that file extensions are case-insensitive."""

    file_path = tmp_path / "sales.CSV"
    file_path.write_text("test data", encoding="utf-8")

    assert check_file(file_path) == ["sales.CSV"]


def test_check_filee_rejects_unsupported_extension(
    tmp_path: Path,
) -> None:
    """Verify that an unsupported individual file raises an error."""

    file_path = tmp_path / "sales.txt"
    file_path.write_text("test data", encoding="utf-8")

    with pytest.raises(
        FileValidationError,
        match="Unsupported file extension",
    ):
        check_file(file_path)


def test_check_filee_skips_empty_file(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Verify that an empty file is skipped and a warning is logged."""

    file_path = tmp_path / "empty.csv"
    file_path.touch()

    with caplog.at_level(logging.WARNING):
        result = check_file(file_path)

    assert result == []
    assert "Skipping empty file" in caplog.text


# ---------------------------------------------------------
# 2. Validate a directory
# ---------------------------------------------------------


def test_check_filee_returns_all_valid_filenames(
    tmp_path: Path,
) -> None:
    """Verify that all supported, non-empty files are returned."""

    filenames = [
        "sales.csv",
        "customers.json",
        "products.xlsx",
    ]

    for filename in filenames:
        (tmp_path / filename).write_text(
            "test data",
            encoding="utf-8",
        )

    # Unsupported files should be ignored in a directory.
    (tmp_path / "notes.txt").write_text(
        "ignored",
        encoding="utf-8",
    )

    result = check_file(tmp_path)

    assert result == [
        "customers.json",
        "products.xlsx",
        "sales.csv",
    ]


def test_check_filee_sorts_filenames_case_insensitively(
    tmp_path: Path,
) -> None:
    """Verify that filenames are sorted alphabetically."""

    for filename in ["zebra.csv", "Apple.json", "banana.xlsx"]:
        (tmp_path / filename).write_text(
            "test data",
            encoding="utf-8",
        )

    result = check_file(tmp_path)

    assert result == [
        "Apple.json",
        "banana.xlsx",
        "zebra.csv",
    ]


def test_check_filee_ignores_subdirectories(
    tmp_path: Path,
) -> None:
    """Verify that subdirectories are not returned as files."""

    (tmp_path / "nested.csv").mkdir()

    (tmp_path / "sales.csv").write_text(
        "test data",
        encoding="utf-8",
    )

    assert check_file(tmp_path) == ["sales.csv"]


def test_check_filee_skips_empty_files_in_directory(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Verify that empty files are skipped while valid files remain."""

    (tmp_path / "empty.csv").touch()

    (tmp_path / "sales.csv").write_text(
        "test data",
        encoding="utf-8",
    )

    with caplog.at_level(logging.WARNING):
        result = check_file(tmp_path)

    assert result == ["sales.csv"]
    assert "Skipping empty file" in caplog.text


def test_check_filee_returns_empty_list_when_all_files_are_empty(
    tmp_path: Path,
) -> None:
    """Verify that a directory containing only empty supported files returns an empty list."""

    (tmp_path / "empty.csv").touch()
    (tmp_path / "empty.json").touch()

    assert check_file(tmp_path) == []


def test_check_filee_raises_when_directory_is_empty(
    tmp_path: Path,
) -> None:
    """Verify that a directory without supported files raises an error."""

    with pytest.raises(
        FileNotFoundError,
        match="No supported files found in folder",
    ):
        check_file(tmp_path)


def test_check_filee_raises_when_directory_has_no_supported_files(
    tmp_path: Path,
) -> None:
    """Verify that a directory containing only unsupported files raises an error."""

    (tmp_path / "notes.txt").write_text(
        "test data",
        encoding="utf-8",
    )

    with pytest.raises(
        FileNotFoundError,
        match="No supported files found in folder",
    ):
        check_file(tmp_path)


# ---------------------------------------------------------
# 3. Custom allowed extensions
# ---------------------------------------------------------


@pytest.mark.parametrize(
    ("extension", "filename"),
    [
        ({"txt"}, "data.txt"),
        ({".txt"}, "data.txt"),
        ({"TXT"}, "data.txt"),
        ({".TXT"}, "data.txt"),
    ],
)
def test_check_filee_normalizes_custom_extensions(
    tmp_path: Path,
    extension: set[str],
    filename: str,
) -> None:
    """Verify that custom extensions work with or without a leading dot and case differences."""

    file_path = tmp_path / filename
    file_path.write_text("test data", encoding="utf-8")

    assert check_file(
        file_path,
        allowed_extensions=extension,
    ) == [filename]


def test_check_filee_uses_custom_extensions_for_directory(
    tmp_path: Path,
) -> None:
    """Verify that directory filtering respects custom extensions."""

    (tmp_path / "data.txt").write_text(
        "text data",
        encoding="utf-8",
    )

    (tmp_path / "data.csv").write_text(
        "csv data",
        encoding="utf-8",
    )

    result = check_file(
        tmp_path,
        allowed_extensions={"txt"},
    )

    assert result == ["data.txt"]


# ---------------------------------------------------------
# 4. Error handling
# ---------------------------------------------------------


def test_check_filee_raises_when_path_does_not_exist(
    tmp_path: Path,
) -> None:
    """Verify that a missing path raises FileNotFoundError."""

    missing_path = tmp_path / "missing.csv"

    with pytest.raises(
        FileNotFoundError,
        match="Path does not exist",
    ):
        check_file(missing_path)


def test_check_filee_logs_exception_when_validation_fails(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Verify that exceptions are logged before being re-raised."""

    missing_path = tmp_path / "missing.csv"

    with caplog.at_level(logging.ERROR):
        with pytest.raises(FileNotFoundError):
            check_file(missing_path)

    assert "File validation failed" in caplog.text


def test_check_filee_logs_start_of_validation(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Verify that the function logs when validation starts."""

    file_path = tmp_path / "sales.csv"
    file_path.write_text("test data", encoding="utf-8")

    with caplog.at_level(logging.INFO):
        check_file(file_path)

    assert "Starting file validation" in caplog.text





