"""Consistent formatting for assembled, localized Python examples."""

from __future__ import annotations

import ast
import subprocess
from collections.abc import Iterator
from functools import lru_cache
from itertools import accumulate

from loguru import logger
from ruff import find_ruff_bin


def variable_annotations(node: ast.AST) -> Iterator[ast.AnnAssign]:
    """Find initialized variables while preserving class field definitions."""
    if isinstance(node, ast.ClassDef):
        return
    if isinstance(node, ast.AnnAssign) and node.value is not None:
        yield node
    for child in ast.iter_child_nodes(node):
        yield from variable_annotations(child)


def referenced_names(node: ast.AST) -> set[str]:
    ignored = {id(child) for statement in variable_annotations(node) for child in ast.walk(statement.annotation)}
    return {
        child.id
        for child in ast.walk(node)
        if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Load) and id(child) not in ignored
    }


def strip_variable_annotations(source: str) -> str:
    """Show ordinary assignments and omit imports used only by their annotations."""
    tree = ast.parse(source)
    statements = list(variable_annotations(tree))
    if not statements:
        return source

    encoded = source.encode("utf-8")
    offsets = list(accumulate(map(len, encoded.splitlines(keepends=True)), initial=0))

    def start(node):
        return offsets[node.lineno - 1] + node.col_offset

    def end(node):
        return offsets[(node.end_lineno or node.lineno) - 1] + (node.end_col_offset or node.col_offset)

    edits = []
    annotation_names = set()
    for statement in statements:
        colon = encoded.index(b":", end(statement.target), start(statement.annotation))
        edits.append((colon, end(statement.annotation), b""))
        annotation_names.update(child.id for child in ast.walk(statement.annotation) if isinstance(child, ast.Name))

    unused_names = annotation_names - referenced_names(tree)
    for statement in tree.body:
        if not isinstance(statement, (ast.Import, ast.ImportFrom)):
            continue
        remaining = [
            alias
            for alias in statement.names
            if (alias.asname or (alias.name.split(".")[0] if isinstance(statement, ast.Import) else alias.name))
            not in unused_names
        ]
        if len(remaining) == len(statement.names):
            continue
        statement.names = remaining
        replacement = ast.unparse(statement).encode("utf-8") if remaining else b""
        edits.append((start(statement), end(statement), replacement))

    for begin, finish, replacement in sorted(edits, reverse=True):
        encoded = encoded[:begin] + replacement + encoded[finish:]
    return encoded.decode("utf-8")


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


@lru_cache(maxsize=1)
def _formatter_binary() -> str | None:
    try:
        return str(find_ruff_bin())
    except FileNotFoundError:
        logger.warning("Ruff binary unavailable; displaying examples without optional formatting")
        return None


@lru_cache(maxsize=2048)
def format_python_example(source: str) -> str:
    source = collect_header_imports(strip_variable_annotations(source))
    binary = _formatter_binary()
    if binary is None:
        return source.strip()
    commands = (
        ["check", "--select", "I", "--fix", "--config", 'lint.isort.known-first-party = ["dash_antd_components"]'],
        ["format", "--line-length", "130"],
    )
    for command in commands:
        try:
            result = subprocess.run(  # noqa: S603 - fixed formatter command; example code is only passed through stdin.
                [binary, *command, "--isolated", "--stdin-filename", "example.py", "-"],
                input=source,
                text=True,
                capture_output=True,
                check=True,
                timeout=5,
            )
        except (OSError, subprocess.SubprocessError) as error:
            logger.warning("Optional example formatting failed ({}); displaying source", type(error).__name__)
            return source.strip()
        source = result.stdout
    return source.strip()
