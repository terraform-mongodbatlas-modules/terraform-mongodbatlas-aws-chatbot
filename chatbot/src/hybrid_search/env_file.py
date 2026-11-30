"""Load a dotenv file as data, never through a shell.

``just dump-local-env`` writes ``KEY="value"`` lines and escapes ``\\``, ``"``,
and newlines inside the value, as ``dump_local_env._quote_env_value`` does. A
value is free text, because ``RAG_SYSTEM_PROMPT`` can hold ``$`` or backticks,
so sourcing the file would expand or execute parts of a prompt. This loader
applies the same escapes and keeps every other character literal.

An unknown escape keeps the character, so no part of a value is dropped, and
an unquoted value is returned as written.
"""

from __future__ import annotations

import os
from pathlib import Path

_ESCAPES = {"n": "\n", "\\": "\\", '"': '"'}


def parse_env_file(text: str) -> dict[str, str]:
    """Return the values in ``text`` without expanding any shell syntax."""
    values: dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        key, separator, value = line.partition("=")
        key = key.strip()
        if not separator or not key:
            continue
        values[key] = _parse_value(value.strip())
    return values


def load_env_file(path: Path) -> dict[str, str]:
    """Parse ``path`` and return its values."""
    return parse_env_file(path.read_text())


def apply_env_file(path: Path) -> None:
    """Set the file's values in ``os.environ``, overriding what is already set."""
    os.environ.update(load_env_file(path))


def _parse_value(value: str) -> str:
    quoted = len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'"
    if not quoted:
        return value
    if value[0] == "'":
        return value[1:-1]
    return _unescape(value[1:-1])


def _unescape(value: str) -> str:
    parts: list[str] = []
    escaped = False
    for char in value:
        if escaped:
            parts.append(_ESCAPES.get(char, char))
            escaped = False
        elif char == "\\":
            escaped = True
        else:
            parts.append(char)
    if escaped:
        parts.append("\\")
    return "".join(parts)
