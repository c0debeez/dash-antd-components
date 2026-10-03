"""Consistent formatting for assembled, localized Python examples."""

from __future__ import annotations

import ast
import subprocess
from functools import lru_cache

from ruff import find_ruff_bin


def collect_header_imports(source: str) -> str:
    """Move module-level imports to the header without changing local imports."""
    tree = ast.parse(source)
    lines = source.splitlines(keepends=True)
    imports = []
    removed_lines: set[int] = set()
    for statement in tree.body:
        if isinstance(statement, (ast.Import, ast.ImportFrom)):
            imports.append("".join(lines[statement.lineno - 1 : statement.end_lineno]))
            removed_lines.update(range(statement.lineno - 1, statement.end_lineno or statement.lineno))

    body = "".join(line for index, line in enumerate(lines) if index not in removed_lines).strip()
    if not imports:
        return body
    header = "\n".join(part.rstrip() for part in imports)
    if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Constant):
        if isinstance(tree.body[0].value.value, str):
            docstring_end = tree.body[0].end_lineno or tree.body[0].lineno
            docstring = "".join(lines[:docstring_end]).strip()
            body = body.removeprefix(docstring).lstrip()
            return "\n\n".join(part for part in (docstring, header, body) if part)
    return f"{header}\n\n{body}"


@lru_cache(maxsize=2048)
def format_python_example(source: str) -> str:
    source = collect_header_imports(source)
    commands = (
        ["check", "--select", "I", "--fix", "--config", 'lint.isort.known-first-party = ["dash_antd_components"]'],
        ["format", "--line-length", "130"],
    )
    for command in commands:
        result = subprocess.run(  # noqa: S603 - fixed formatter command; example code is only passed through stdin.
            [str(find_ruff_bin()), *command, "--isolated", "--stdin-filename", "example.py", "-"],
            input=source,
            text=True,
            capture_output=True,
            check=True,
        )
        source = result.stdout
    return source.strip()
