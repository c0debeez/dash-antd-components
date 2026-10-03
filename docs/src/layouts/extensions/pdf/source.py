"""Expose the composed PDF reader as a standalone example."""

import ast
import keyword
from pathlib import Path

from ....utils.i18n import localize_source


def advanced_source(locale):
    directory = Path(__file__).parent
    source = (directory / "reader.py").read_text()
    source += "\nfrom uuid import uuid4\nfrom dash import Dash, Input, Output, State, ctx, get_asset_url, no_update\n"
    for path, names in (
        (directory / "layout.py", {"advanced"}),
        (
            directory.parents[2] / "callbacks/extensions/pdf.py",
            {
                "triggered_reader_part",
                "navigate",
                "zoom",
                "render_settings",
                "reader_status",
                "unlock",
                "password_prompt",
                "inherit_reader_theme",
                "register_reader_callbacks",
                "change_example",
                "change_reading_mode",
            },
        ),
    ):
        for statement in ast.parse(path.read_text()).body:
            if isinstance(statement, ast.FunctionDef) and statement.name in names:
                source += "\n\n" + ast.unparse(statement)
    source += f"""

app = Dash(__name__)
app.layout = dac.ConfigProvider(
    advanced(),
    locale={"en_US" if locale == "en-us" else "zh_CN"!r},
)
register_reader_callbacks(app, "advanced")
app.callback(
    Output(reader_id("advanced", "document"), "pages"),
    Input("pdf-example-reading-mode", "value"),
)(change_reading_mode)
app.callback(
    Output(reader_id("advanced", "document"), "file"),
    Output(reader_id("advanced", "config"), "data"),
    Input("pdf-example-upload", "contents"),
    Input("pdf-example-reset", "n_clicks"),
    Input("pdf-example-encrypted", "n_clicks"),
    Input(reader_id("advanced", "password-prompt"), "n_cancel"),
    State("pdf-example-upload", "filename"),
    State(reader_id("advanced", "config"), "data"),
    prevent_initial_call=True,
)(change_example)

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
            return group(
                "{",
                [f"{key!r}: {expression(item, depth + 1)}" for key, item in value.items()],
                "}",
            )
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
