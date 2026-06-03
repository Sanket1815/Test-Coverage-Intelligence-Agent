"""RSpec test writer for Ruby source files."""

from pathlib import Path
from src.generators.base_writer import BaseTestWriter


class RubyTestWriter(BaseTestWriter):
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
        class_name = _to_class_name(Path(file_path).stem)
        header = self._header_comment("#", function_name, prod_errors, error_type, file_path)
        return f"""{header}
require 'spec_helper'
require_relative '../{Path(file_path).stem}'

# This test was generated because `{function_name}` produced {prod_errors}
# production errors in the last 30 days with 0 test coverage.
# Error: {error_type}
# Scenario: {missing_scenario}
RSpec.describe {class_name} do
  describe '#{function_name}' do
    it 'raises on nil input' do
      expect {{ subject.{function_name}(nil) }}.to raise_error(StandardError)
    end

    it 'handles empty string without raising' do
      expect(subject.{function_name}('')).not_to be_nil
    end

    it 'returns expected result for valid input' do
      # Replace with representative valid input from production context
      expect(subject.{function_name}('valid_input')).not_to be_nil
    end
  end
end
"""

    def test_file_path(self, source_file_path: str) -> str:
        p = Path(source_file_path)
        return str(p.parent / f"{p.stem}_spec{p.suffix}")


def _to_class_name(stem: str) -> str:
    return "".join(part.title() for part in stem.split("_"))
