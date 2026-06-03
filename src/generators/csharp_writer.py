"""xUnit test writer for C# source files."""

from pathlib import Path
from src.generators.base_writer import BaseTestWriter


class CSharpTestWriter(BaseTestWriter):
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
        class_name = Path(file_path).stem
        header = self._header_comment("//", function_name, prod_errors, error_type, file_path)
        cap = function_name[0].upper() + function_name[1:]
        return f"""{header}
using System;
using Xunit;
using Moq;

/// <summary>
/// This test was generated because <c>{function_name}</c> in <c>{file_path}</c>
/// produced {prod_errors} production errors in the last 30 days with 0 test coverage.
/// Error: {error_type}
/// Scenario: {missing_scenario}
/// </summary>
public class {class_name}Tests
{{
    [Fact]
    [Trait("TestGuard", "generated")]
    public void {cap}_ThrowsOnNullInput()
    {{
        var sut = new {class_name}();
        Assert.Throws<Exception>(() => sut.{function_name}(null));
    }}

    [Fact]
    public void {cap}_HandlesEmptyStringInput()
    {{
        var sut = new {class_name}();
        var result = sut.{function_name}(string.Empty);
        Assert.NotNull(result);
    }}

    [Fact]
    public void {cap}_ReturnsExpectedForValidInput()
    {{
        // Replace with representative valid input from production context
        var sut = new {class_name}();
        var result = sut.{function_name}("valid_input");
        Assert.NotNull(result);
    }}
}}
"""

    def test_file_path(self, source_file_path: str) -> str:
        p = Path(source_file_path)
        return str(p.parent / f"{p.stem}Tests{p.suffix}")
