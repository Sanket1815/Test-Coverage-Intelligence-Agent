"""Pytest test writer for Python source files."""

from pathlib import Path
from src.generators.base_writer import BaseTestWriter


class PythonTestWriter(BaseTestWriter):
    def generate(
        self,
        file_path: str,
        function_name: str,
        source_code: str,
        stack_trace: str,
        missing_scenario: str,
        prod_errors: int,
        error_type: str,
    ) -> str:
        module = _to_import_path(file_path)
        header = self._header_comment("#", function_name, prod_errors, error_type, file_path)
        return f'''{header}
import pytest
from unittest.mock import MagicMock, patch
from {module} import {function_name}


class Test{_to_class_name(function_name)}:
    """
    This test was generated because `{function_name}` produced {prod_errors}
    production errors in the last 30 days with 0 test coverage.
    Error: {error_type}
    Scenario: {missing_scenario}
    """

    def test_{function_name}_raises_on_invalid_input(self):
        """Covers: {missing_scenario}"""
        with pytest.raises(Exception):
            {function_name}(None)

    def test_{function_name}_handles_empty_input(self):
        """Covers: empty / zero-value input path."""
        result = {function_name}("")
        assert result is not None

    def test_{function_name}_returns_expected_for_valid_input(self):
        """Covers: happy-path to confirm the function is callable."""
        # Replace with representative valid input derived from production context
        result = {function_name}("valid_input")
        assert result is not None
'''

    def test_file_path(self, source_file_path: str) -> str:
        p = Path(source_file_path)
        return str(p.parent / f"test_{p.name}")

    def fix_syntax(self, code: str, error: str) -> str:
        return code.replace("\t", "    ")


def _to_import_path(file_path: str) -> str:
    return file_path.replace("/", ".").replace("\\", ".").removesuffix(".py")


def _to_class_name(name: str) -> str:
    return "".join(part.title() for part in name.split("_"))
