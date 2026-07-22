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
            textwrap.dedent(part).strip() for part in (layout_source, self.python_callback) if part.strip()
        )

    @property
    def javascript_source(self) -> str:
        """Return JavaScript without string-literal indentation or blank edges."""
        return textwrap.dedent(self.javascript).strip()
