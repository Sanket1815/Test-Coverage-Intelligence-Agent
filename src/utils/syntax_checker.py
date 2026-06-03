"""Syntax-check generated test code before committing."""

import ast
import subprocess
import tempfile
from pathlib import Path


def check_syntax(code: str, language: str) -> tuple[bool, str]:
    """Return (ok, error_message). Empty error_message means no errors."""
    checker = _CHECKERS.get(language)
    if checker is None:
        return True, ""
    return checker(code)


def _check_python(code: str) -> tuple[bool, str]:
    try:
        ast.parse(code)
        return True, ""
    except SyntaxError as exc:
        return False, str(exc)


def _check_js(code: str) -> tuple[bool, str]:
    with tempfile.NamedTemporaryFile(suffix=".js", mode="w", delete=False) as f:
        f.write(code)
        tmp = f.name
    result = subprocess.run(
        ["node", "--check", tmp], capture_output=True, text=True
    )
    Path(tmp).unlink(missing_ok=True)
    if result.returncode != 0:
        return False, result.stderr.strip()
    return True, ""


_CHECKERS = {
    "python": _check_python,
    "javascript": _check_js,
    "typescript": _check_js,
}
