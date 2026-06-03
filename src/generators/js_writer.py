"""Jest test writer for JavaScript / TypeScript source files."""

from pathlib import Path
from src.generators.base_writer import BaseTestWriter


class JavaScriptTestWriter(BaseTestWriter):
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
        rel_import = _relative_import(file_path)
        header = self._header_comment("//", function_name, prod_errors, error_type, file_path)
        return f"""{header}
const {{ {function_name} }} = require('{rel_import}');

describe('{function_name}', () => {{
  /*
   * This test was generated because `{function_name}` produced {prod_errors}
   * production errors in the last 30 days with 0 test coverage.
   * Error: {error_type}
   * Scenario: {missing_scenario}
   */

  test('throws on null/undefined input', () => {{
    expect(() => {function_name}(null)).toThrow();
  }});

  test('handles empty string input gracefully', () => {{
    const result = {function_name}('');
    expect(result).toBeDefined();
  }});

  test('returns expected value for valid input', () => {{
    // Replace with representative valid input from production context
    const result = {function_name}('valid_input');
    expect(result).not.toBeNull();
  }});
}});
"""

    def test_file_path(self, source_file_path: str) -> str:
        p = Path(source_file_path)
        return str(p.parent / f"{p.stem}.test{p.suffix}")


def _relative_import(file_path: str) -> str:
    p = Path(file_path)
    return f"./{p.stem}"
