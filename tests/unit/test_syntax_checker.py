"""Unit tests for the syntax checker."""

import pytest
from src.utils.syntax_checker import check_syntax


def test_valid_python_passes():
    code = "def foo():\n    return 42\n"
    ok, err = check_syntax(code, "python")
    assert ok is True
    assert err == ""


def test_invalid_python_fails():
    code = "def foo(\n    return 42\n"
    ok, err = check_syntax(code, "python")
    assert ok is False
    assert err != ""


def test_unknown_language_passes():
    ok, err = check_syntax("anything goes here", "cobol")
    assert ok is True
    assert err == ""
