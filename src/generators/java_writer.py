"""JUnit 5 test writer for Java source files."""

from pathlib import Path
from src.generators.base_writer import BaseTestWriter


class JavaTestWriter(BaseTestWriter):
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
        test_class = f"{class_name}Test"
        cap = function_name[0].upper() + function_name[1:]
        header = self._header_comment("//", function_name, prod_errors, error_type, file_path)
        return f"""{header}
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.DisplayName;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

/**
 * This test was generated because {@code {function_name}} in {@code {file_path}}
 * produced {prod_errors} production errors in the last 30 days with 0 test coverage.
 * Error: {error_type}
 * Scenario: {missing_scenario}
 */
class {test_class} {{

    @Test
    @DisplayName("{function_name}: throws on null input")
    void test{cap}ThrowsOnNullInput() {{
        assertThrows(Exception.class, () -> new {class_name}().{function_name}(null));
    }}

    @Test
    @DisplayName("{function_name}: handles empty string")
    void test{cap}HandlesEmptyString() {{
        var result = new {class_name}().{function_name}("");
        assertNotNull(result);
    }}

    @Test
    @DisplayName("{function_name}: returns expected value for valid input")
    void test{cap}ValidInput() {{
        // Replace with representative valid input from production context
        var result = new {class_name}().{function_name}("valid_input");
        assertNotNull(result);
    }}
}}
"""

    def test_file_path(self, source_file_path: str) -> str:
        p = Path(source_file_path)
        return str(p.parent / f"{p.stem}Test{p.suffix}")
