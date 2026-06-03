"""Unit tests for the test writers."""

import pytest
from src.generators.python_writer import PythonTestWriter
from src.generators.js_writer import JavaScriptTestWriter
from src.generators.go_writer import GoTestWriter
from src.generators.java_writer import JavaTestWriter


COMMON_KWARGS = dict(
    file_path="src/payment/processor.py",
    function_name="validate_card",
    source_code="def validate_card(card): ...",
    stack_trace="ValueError at line 42",
    missing_scenario="null input value",
    prod_errors=120,
    error_type="ValueError: invalid card",
)


def test_python_writer_generates_valid_code():
    writer = PythonTestWriter()
    code = writer.generate(**COMMON_KWARGS)
    assert "import pytest" in code
    assert "validate_card" in code
    assert "120" in code


def test_python_writer_test_file_path():
    writer = PythonTestWriter()
    result = writer.test_file_path("src/payment/processor.py")
    assert result.endswith("test_processor.py")


def test_js_writer_generates_valid_code():
    writer = JavaScriptTestWriter()
    kwargs = {**COMMON_KWARGS, "file_path": "src/api/handler.js"}
    code = writer.generate(**kwargs)
    assert "describe(" in code
    assert "toThrow" in code


def test_go_writer_generates_valid_code():
    writer = GoTestWriter()
    kwargs = {**COMMON_KWARGS, "file_path": "cmd/server/main.go"}
    code = writer.generate(**kwargs)
    assert "func Test" in code
    assert "testing.T" in code


def test_java_writer_generates_valid_code():
    writer = JavaTestWriter()
    kwargs = {**COMMON_KWARGS, "file_path": "src/main/PaymentProcessor.java"}
    code = writer.generate(**kwargs)
    assert "@Test" in code
    assert "assertThrows" in code
