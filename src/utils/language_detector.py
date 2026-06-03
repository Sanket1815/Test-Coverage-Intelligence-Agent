"""Detect programming language and test framework from file paths."""

from pathlib import Path

_EXT_MAP: dict[str, str] = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".go": "go",
    ".java": "java",
    ".rb": "ruby",
    ".cs": "csharp",
}

_FRAMEWORK_MAP: dict[str, str] = {
    "python": "pytest",
    "javascript": "jest",
    "typescript": "jest",
    "go": "testing",
    "java": "junit5",
    "ruby": "rspec",
    "csharp": "xunit",
}


def detect_language(file_path: str) -> str:
    suffix = Path(file_path).suffix.lower()
    return _EXT_MAP.get(suffix, "unknown")


def detect_test_framework(language: str) -> str:
    return _FRAMEWORK_MAP.get(language, "unknown")
