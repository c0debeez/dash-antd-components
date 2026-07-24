from __future__ import annotations

import ast
import inspect
import textwrap
from dataclasses import dataclass
from typing import Callable, Literal

from dash.development.base_component import Component

from ..i18n import demo_text, localize_component, localize_source


def _dedent_statement(source: str, statement: ast.stmt) -> str:
    """Return a statement with its enclosing function indentation removed."""
    segment = ast.get_source_segment(source, statement)
    if segment is None:
        return ast.unparse(statement)

    indent = " " * statement.col_offset
    return "\n".join(line.removeprefix(indent) for line in segment.splitlines())


def _assigned_names(statement: ast.stmt) -> set[str]:
    if isinstance(statement, ast.Assign):
        return {target.id for target in statement.targets if isinstance(target, ast.Name)}
    if isinstance(statement, ast.AnnAssign) and isinstance(statement.target, ast.Name):
        return {statement.target.id}
    return set()


def _referenced_names(node: ast.AST) -> set[str]:
    return {child.id for child in ast.walk(node) if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Load)}


def _module_constant_source(layout: Callable[[], Component], function: ast.AST) -> str:
    module = inspect.getmodule(layout)
    if module is None:
        return ""

    try:
        module_source = inspect.getsource(module)
    except (OSError, TypeError):
        return ""

    assignments: dict[str, ast.stmt] = {}
    module_tree = ast.parse(module_source)
    for statement in module_tree.body:
        for name in _assigned_names(statement):
            assignments[name] = statement

    required = _referenced_names(function) & assignments.keys()
    pending = list(required)
    while pending:
        name = pending.pop()
        dependencies = _referenced_names(assignments[name]) & assignments.keys()
        for dependency in dependencies - required:
            required.add(dependency)
            pending.append(dependency)

    statements = []
    included: set[int] = set()
    for statement in module_tree.body:
        if id(statement) in included or not (_assigned_names(statement) & required):
            continue
        included.add(id(statement))
        statements.append(_dedent_statement(module_source, statement))
    return "\n".join(statements)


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
    column: Literal["auto", "left", "right"] = "auto"
    translate_layout: bool = True
    translate_python_source: bool = True

    def title_for(self, locale="zh-cn") -> str:
        return demo_text(self, locale)[0]

    def description_for(self, locale="zh-cn") -> str:
        return demo_text(self, locale)[1]

    def layout_for(self, locale="zh-cn") -> Component:
        if not self.translate_layout:
            return self.layout()
        return localize_component(self.layout(), locale)

    def python_source_for(self, locale="zh-cn") -> str:
        if not self.translate_python_source:
            return self.python_source
        return localize_source(self.python_source, locale)

    def javascript_source_for(self, locale="zh-cn") -> str:
        return localize_source(self.javascript_source, locale)

    @property
    def python_source(self) -> str:
        """Return source-formatted layout code and its Dash callback."""
        source = textwrap.dedent(inspect.getsource(self.layout))
        function = ast.parse(source).body[0]
        constants_source = _module_constant_source(self.layout, function)
        if not isinstance(function, (ast.FunctionDef, ast.AsyncFunctionDef)):
            layout_source = source.strip()
        else:
            statements = function.body
            if statements and isinstance(statements[0], ast.Expr) and isinstance(statements[0].value, ast.Constant):
                statements = statements[1:]
            rendered = []
            for statement in statements:
                if isinstance(statement, ast.Return):
                    return_source = _dedent_statement(source, statement)
                    prefix = "" if len(statements) == 1 else "layout = "
                    rendered.append(prefix + return_source.removeprefix("return "))
                else:
                    rendered.append(_dedent_statement(source, statement))
            layout_source = "\n".join(rendered)
        return "\n\n".join(
            textwrap.dedent(part).strip() for part in (constants_source, layout_source, self.python_callback) if part.strip()
        )

    @property
    def javascript_source(self) -> str:
        """Return JavaScript without string-literal indentation or blank edges."""
        return textwrap.dedent(self.javascript).strip()
