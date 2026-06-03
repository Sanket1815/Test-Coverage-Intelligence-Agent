"""Unit tests for the language detector utility."""

import pytest
from src.utils.language_detector import detect_language, detect_test_framework


@pytest.mark.parametrize(
    "file_path,expected_lang",
    [
        ("src/payment/processor.py", "python"),
        ("src/api/handler.ts", "typescript"),
        ("src/api/handler.js", "javascript"),
        ("cmd/server/main.go", "go"),
        ("src/main/Service.java", "java"),
        ("app/models/user.rb", "ruby"),
        ("src/Api/Controller.cs", "csharp"),
        ("unknown.xyz", "unknown"),
    ],
)
def test_detect_language(file_path, expected_lang):
    assert detect_language(file_path) == expected_lang


@pytest.mark.parametrize(
    "language,expected_framework",
    [
        ("python", "pytest"),
        ("javascript", "jest"),
        ("typescript", "jest"),
        ("go", "testing"),
        ("java", "junit5"),
        ("ruby", "rspec"),
        ("csharp", "xunit"),
    ],
)
def test_detect_test_framework(language, expected_framework):
    assert detect_test_framework(language) == expected_framework
