"""Expose the complete, reusable AIO implementation as a standalone example."""

import ast
import keyword
from pathlib import Path

from ....utils.i18n import localize_source


def advanced_source(locale):
    directory = Path(__file__).parent
    source = (directory / "aio.py").read_text()
    source += "\nfrom dash import Dash, get_asset_url, no_update\n"
    for path, names in (
        (directory / "layout.py", {"advanced"}),
        (directory.parents[2] / "callbacks/extensions/pdf.py", {"change_example", "register_callbacks"}),
    ):
        for statement in ast.parse(path.read_text()).body:
            if isinstance(statement, ast.FunctionDef) and statement.name in names:
                if statement.name == "register_callbacks":
                    statement.body = [
                        node for node in statement.body if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                    ]
                source += "\n\n" + ast.unparse(statement)
    source += f"""

app = Dash(__name__)
app.layout = dac.ConfigProvider(
    advanced(),
    locale={"en_US" if locale == "en-us" else "zh_CN"!r},
)
register_callbacks(app)

if __name__ == "__main__":
    app.run(debug=True)
"""
    return localize_source(source, locale)


def gallery_source(locale, identifier="playground-svg"):
    """Export only the selected document as a standalone Dash PDF example."""
    from dash.development.base_component import Component

    from .gallery import get_example

    document, configuration = get_example(identifier)

    def expression(value, depth=0):
        def group(opening, entries, closing):
            if not entries:
                return opening + closing
            indent = "    " * (depth + 1)
            return opening + "\n" + indent + (",\n" + indent).join(entries) + ",\n" + "    " * depth + closing

        if isinstance(value, Component):
            node = value.to_plotly_json()
            props = [
                f"{key}={expression(item, depth + 1)}"
                if key.isidentifier() and not keyword.iskeyword(key)
                else f"**{{{key!r}: {expression(item, depth + 1)}}}"
                for key, item in node["props"].items()
            ]
            return group(f"dpc.{node['type']}(", props, ")")
        if isinstance(value, list):
            return group("[", [expression(item, depth + 1) for item in value], "]")
        if isinstance(value, dict):
            return group("{", [f"{key!r}: {expression(item, depth + 1)}" for key, item in value.items()], "}")
        if isinstance(value, str) and "/assets/" in value and value.startswith("/"):
            return f"get_asset_url({value.split('/assets/', 1)[1]!r})"
        return repr(value)

    options = ", ".join(f"{key}={expression(value)}" for key, value in configuration.items() if value is not None)
    source = (
        "from dash import Dash, get_asset_url\nimport dash_pdf_components as dpc\n\n"
        "# Keep the examples' assets/official files and browser callbacks in assets/.\n"
        "app = Dash(__name__)\n"
        f"document = {expression(document)}\n"
        f"app.layout = dpc.PDF(document=document, fileName={identifier + '.pdf'!r}, "
        f"style={{'height': '80vh'}}, {options})\n\n"
        "if __name__ == '__main__':\n    app.run(debug=True)\n"
    )
    return source


def outputs_source(locale):
    directory = Path(__file__).parent
    source = "from dash import Dash, Input, Output, html\nimport dash_pdf_components as dpc\nimport dash_antd_components as dac\n"
    tree = ast.parse((directory / "layout.py").read_text())
    source += "\n" + ast.unparse(
        next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "generation_outputs")
    )
    source += "\napp = Dash(__name__)\napp.layout = generation_outputs()\n"
    tree = ast.parse((directory.parents[2] / "callbacks/extensions/pdf.py").read_text())
    registration = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "register_callbacks")
    for statement in registration.body:
        if isinstance(statement, ast.FunctionDef) and statement.name in {
            "generate_download",
            "generate_base64",
            "receive_base64",
        }:
            source += "\n" + ast.unparse(statement) + "\n"
    source += "\nif __name__ == '__main__':\n    app.run(debug=True)\n"
    return localize_source(source, locale)
