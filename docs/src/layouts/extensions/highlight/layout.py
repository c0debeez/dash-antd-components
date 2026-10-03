from __future__ import annotations

import dash_antd_components as dac

from ...spec import DemoSpec

PYTHON_CODE = """from dash import Dash, html

app = Dash(__name__)
app.layout = html.H1("Hello, Dash")
"""

JAVASCRIPT_CODE = """const formatUser = ({ name, role, permissions }) => {
  const permissionList = permissions
    .map((permission) => permission.toUpperCase())
    .join(", ");

  return `${name} (${role}) can access: ${permissionList}`;
};

const message = formatUser({
  name: "Ada Lovelace",
  role: "Administrator",
  permissions: [
    "analytics",
    "billing",
    "component-documentation",
    "release-management",
  ],
});

console.log(message);
"""


def basic():
    return dac.Highlight(code=PYTHON_CODE, language="python", copyable=True, ariaLabel="Python 示例")


def options():
    return dac.Flex(
        [
            dac.Select(
                id="highlight-theme",
                value="system",
                options=[
                    {"label": "System", "value": "system"},
                    {"label": "Light", "value": "light"},
                    {"label": "Dark", "value": "dark"},
                    {"label": "GitHub", "value": "github"},
                    {"label": "Dracula", "value": "dracula"},
                    {"label": "Duotone Dark", "value": "duotoneDark"},
                    {"label": "Duotone Light", "value": "duotoneLight"},
                    {"label": "Gruvbox Material Dark", "value": "gruvboxMaterialDark"},
                    {"label": "Gruvbox Material Light", "value": "gruvboxMaterialLight"},
                    {"label": "Jettwave Dark", "value": "jettwaveDark"},
                    {"label": "Jettwave Light", "value": "jettwaveLight"},
                    {"label": "Night Owl", "value": "nightOwl"},
                    {"label": "Night Owl Light", "value": "nightOwlLight"},
                    {"label": "Oceanic Next", "value": "oceanicNext"},
                    {"label": "Okaidia", "value": "okaidia"},
                    {"label": "One Dark", "value": "oneDark"},
                    {"label": "One Light", "value": "oneLight"},
                    {"label": "Palenight", "value": "palenight"},
                    {"label": "Shades of Purple", "value": "shadesOfPurple"},
                    {"label": "Synthwave '84", "value": "synthwave84"},
                    {"label": "Ultramin", "value": "ultramin"},
                    {"label": "VS Dark", "value": "vsDark"},
                    {"label": "VS Light", "value": "vsLight"},
                ],
                showSearch={"optionFilterProp": "label"},
                style={"width": 260, "maxWidth": "100%"},
            ),
            dac.Highlight(
                id="highlight-options-code",
                code=JAVASCRIPT_CODE,
                language="javascript",
                copyable=True,
                showLineNumbers=True,
                wrapLongLines=True,
            ),
        ],
        vertical=True,
        gap="medium",
    )


THEME_CALLBACK = """@app.callback(
    Output("highlight-options-code", "theme"),
    Input("highlight-theme", "value"),
)
def update_highlight_theme(theme):
    return theme
"""


DEMOS = (
    DemoSpec("highlight-basic", "highlight", "基本", "高亮代码并提供复制按钮。", basic),
    DemoSpec(
        "highlight-options",
        "highlight",
        "行号、换行与主题",
        "显示行号、长行换行，并通过 Dash 回调切换亮暗主题。",
        options,
        python_callback=THEME_CALLBACK,
        source="dash",
    ),
)
