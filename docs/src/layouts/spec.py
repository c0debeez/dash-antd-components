from __future__ import annotations

import ast
import inspect
import re
import textwrap
from dataclasses import dataclass
from functools import cached_property
from typing import Callable, Literal, cast

from dash.development.base_component import Component

from ..utils.example_source import format_python_example
from ..utils.i18n import demo_text, localize_component, localize_source, normalize_locale

FUNCTION_REFERENCE = re.compile(r"""(?:["']function["']|\bfunction)\s*:\s*["'](?P<reference>[^"']+)["']""")
JAVASCRIPT_ASSIGNMENT = re.compile(
    r"""(?m)^[ \t]*(?:dacfuncs|window\.dashAntdFunctions)\."""
    r"""(?P<reference>[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*)[ \t]*=[ \t]*"""
    r"""(?:function\b|(?:\([^\n;]*\)|[A-Za-z_$][\w$]*)[ \t]*=>)"""
)


def normalize_javascript_function_registrations(source: str) -> str:
    """Keep DMC-style direct function-registry assignments unchanged."""
    return source


def dedent_statement(source: str, statement: ast.stmt) -> str:
    """Return a statement with its enclosing function indentation removed."""
    segment = ast.get_source_segment(source, statement)
    if segment is None:
        return ast.unparse(statement)

    indent = " " * statement.col_offset
    return "\n".join(line.removeprefix(indent) for line in segment.splitlines())


def assigned_names(statement: ast.stmt) -> set[str]:
    if isinstance(statement, ast.Assign):
        return {target.id for target in statement.targets if isinstance(target, ast.Name)}
    if isinstance(statement, ast.AnnAssign) and isinstance(statement.target, ast.Name):
        return {statement.target.id}
    return set()


def defined_names(statement: ast.stmt) -> set[str]:
    names = assigned_names(statement)
    if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        names.add(statement.name)
    if isinstance(statement, ast.Import):
        names.update(alias.asname or alias.name.split(".")[0] for alias in statement.names)
    if isinstance(statement, ast.ImportFrom) and statement.level == 0 and statement.module != "__future__":
        names.update(alias.asname or alias.name for alias in statement.names)
    return names


def referenced_names(node: ast.AST) -> set[str]:
    return {child.id for child in ast.walk(node) if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Load)}


def module_dependency_source(layout: Callable[[], Component], function: ast.AST, additional_names: set[str] | None = None) -> str:
    module = inspect.getmodule(layout)
    if module is None:
        return ""

    try:
        module_source = inspect.getsource(module)
    except (OSError, TypeError):
        return ""

    definitions: dict[str, ast.stmt] = {}
    module_tree = ast.parse(module_source)
    for statement in module_tree.body:
        for name in defined_names(statement):
            definitions[name] = statement
    layout_name = getattr(layout, "__name__", None)
    if layout_name:
        definitions.pop(layout_name, None)

    required = (referenced_names(function) | (additional_names or set())) & definitions.keys()
    pending = list(required)
    while pending:
        name = pending.pop()
        dependencies = referenced_names(definitions[name]) & definitions.keys()
        for dependency in dependencies - required:
            required.add(dependency)
            pending.append(dependency)

    statements = []
    included: set[int] = set()
    for statement in module_tree.body:
        if id(statement) in included or not (defined_names(statement) & required):
            continue
        included.add(id(statement))
        statements.append(dedent_statement(module_source, statement))
    return "\n".join(statements)


def focused_javascript_source(javascript: str, python_source: str) -> str:
    """Keep only named browser functions referenced by one Dash example."""
    references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(python_source)}
    assignments = list(JAVASCRIPT_ASSIGNMENT.finditer(javascript))
    if not references or not assignments:
        return javascript

    available = {match.group("reference") for match in assignments}
    selected = references & available
    if not selected:
        return javascript

    parts = [javascript[: assignments[0].start()].rstrip()]
    for index, match in enumerate(assignments):
        if match.group("reference") not in selected:
            continue
        end = assignments[index + 1].start() if index + 1 < len(assignments) else len(javascript)
        parts.append(javascript[match.start() : end].strip())
    return "\n\n".join(part for part in parts if part)


@dataclass(frozen=True)
class DemoSpec:
    id: str
    page: str
    title: str
    description: str
    layout: Callable[[], Component]
    wide: bool = False
    javascript: str = ""
    python_callback: str = ""
    source: Literal["antd", "dash"] = "antd"
    translate_layout: bool = True
    translate_python_source: bool = True
    python_preamble: str = ""
    python_source_by_locale: dict[str, str] | None = None
    python_callback_dependencies: tuple[str, ...] = ()

    def title_for(self, locale="zh-cn") -> str:
        return demo_text(self, locale)[0]

    def description_for(self, locale="zh-cn") -> str:
        return demo_text(self, locale)[1]

    def layout_for(self, locale="zh-cn") -> Component:
        if not self.translate_layout:
            return self.layout()
        return cast(Component, localize_component(self.layout(), locale))

    def python_source_for(self, locale="zh-cn") -> str:
        if self.python_source_by_locale:
            normalized = normalize_locale(locale)
            source = self.python_source_by_locale.get(normalized) or self.python_source_by_locale.get("zh-cn", "")
            return format_python_example(textwrap.dedent(source).strip())
        if not self.translate_python_source:
            return format_python_example(self.python_source)
        return format_python_example(localize_source(self.python_source, locale))

    def javascript_source_for(self, locale="zh-cn") -> str:
        return localize_source(self.javascript_source, locale)

    @cached_property
    def python_source(self) -> str:
        """Return source-formatted layout code and its Dash callback."""
        source = textwrap.dedent(inspect.getsource(self.layout))
        function = ast.parse(source).body[0]
        dependencies_source = module_dependency_source(self.layout, function, set(self.python_callback_dependencies))
        if not isinstance(function, (ast.FunctionDef, ast.AsyncFunctionDef)):
            layout_source = source.strip()
        else:
            statements = function.body
            if statements and isinstance(statements[0], ast.Expr) and isinstance(statements[0].value, ast.Constant):
                statements = statements[1:]
            rendered = []
            for statement in statements:
                if isinstance(statement, ast.Return):
                    return_source = dedent_statement(source, statement)
                    prefix = "" if len(statements) == 1 else "layout = "
                    rendered.append(prefix + return_source.removeprefix("return "))
                else:
                    rendered.append(dedent_statement(source, statement))
            layout_source = "\n".join(rendered)
        return "\n\n".join(
            textwrap.dedent(part).strip()
            for part in (self.python_preamble, dependencies_source, layout_source, self.python_callback)
            if part.strip()
        )

    @cached_property
    def javascript_source(self) -> str:
        """Return JavaScript without string-literal indentation or blank edges."""
        source = textwrap.dedent(self.javascript).strip()
        return focused_javascript_source(source, self.python_source)
