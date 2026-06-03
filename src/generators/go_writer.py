"""Go standard-library test writer."""

from pathlib import Path
from src.generators.base_writer import BaseTestWriter


class GoTestWriter(BaseTestWriter):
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
        package = _package_name(file_path)
        cap = function_name[0].upper() + function_name[1:]
        header = self._header_comment("//", function_name, prod_errors, error_type, file_path)
        return f"""{header}
package {package}

import (
\t"testing"
)

// Test{cap} covers the edge case: {missing_scenario}
// This test was generated because {function_name} produced {prod_errors}
// production errors in the last 30 days with 0 test coverage.
// Error: {error_type}

func Test{cap}_NilInput(t *testing.T) {{
\tdefer func() {{
\t\tif r := recover(); r == nil {{
\t\t\tt.Error("expected panic on nil input, got none")
\t\t}}
\t}}()
\t{function_name}(nil)
}}

func Test{cap}_EmptyInput(t *testing.T) {{
\tresult := {function_name}("")
\tif result == nil {{
\t\tt.Error("expected non-nil result for empty input")
\t}}
}}

func Test{cap}_ValidInput(t *testing.T) {{
\t// Replace with representative valid input from production context
\tresult := {function_name}("valid_input")
\tif result == nil {{
\t\tt.Error("expected non-nil result for valid input")
\t}}
}}
"""

    def test_file_path(self, source_file_path: str) -> str:
        p = Path(source_file_path)
        return str(p.parent / f"{p.stem}_test{p.suffix}")


def _package_name(file_path: str) -> str:
    return Path(file_path).parent.name or "main"
