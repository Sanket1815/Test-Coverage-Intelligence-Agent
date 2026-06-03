from src.generators.base_writer import BaseTestWriter
from src.generators.python_writer import PythonTestWriter
from src.generators.js_writer import JavaScriptTestWriter
from src.generators.go_writer import GoTestWriter
from src.generators.java_writer import JavaTestWriter
from src.generators.ruby_writer import RubyTestWriter
from src.generators.csharp_writer import CSharpTestWriter

WRITER_MAP: dict[str, type[BaseTestWriter]] = {
    "python": PythonTestWriter,
    "javascript": JavaScriptTestWriter,
    "typescript": JavaScriptTestWriter,
    "go": GoTestWriter,
    "java": JavaTestWriter,
    "ruby": RubyTestWriter,
    "csharp": CSharpTestWriter,
}

__all__ = [
    "BaseTestWriter",
    "PythonTestWriter",
    "JavaScriptTestWriter",
    "GoTestWriter",
    "JavaTestWriter",
    "RubyTestWriter",
    "CSharpTestWriter",
    "WRITER_MAP",
]
