import pytest
from data_quality_inspector.missing import count_missing, is_missing, missing_report

@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, True),
        ("", True),
        ("   ", True),
        ("\t\n", True),
        ("0", False),
        ("False", False),
        ("NULL", False),
        ("  abc  ", False),
    ],
)
def test_is_missing(value, expected):
    assert is_missing(value) is expected

def test_count_missing_empty():
    assert count_missing([]) == 0


def test_count_missing_mixed():
    assert count_missing([None, "", "  ", "0", "NULL", "abc"]) == 3


def test_count_missing_generator():
    values = (value for value in ["abc", "\t", None])
    assert count_missing(values) == 2

def test_missing_report_empty():
    assert missing_report([]) == {"total": 0, "missing": 0}


def test_missing_report_list():
    assert missing_report(["0", "NULL", "abc"]) == {"total": 3, "missing": 0}


def test_missing_report_generator():
    values = (value for value in [None, "abc", "\t", "0", ""])
    assert missing_report(values) == {"total": 5, "missing": 3}