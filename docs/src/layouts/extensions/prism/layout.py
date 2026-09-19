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
    return dac.Prism(code=PYTHON_CODE, language="python", copyable=True, ariaLabel="Python 示例")


def options():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="prism-theme",
                value="system",
                options=[
                    {"label": "System", "value": "system"},
                    {"label": "Light", "value": "light"},
                    {"label": "Dark", "value": "dark"},
                ],
                optionType="button",
                style={"width": "fit-content"},
            ),
            dac.Prism(
                id="prism-options-code",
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
    Output("prism-options-code", "theme"),
    Input("prism-theme", "value"),
)
def update_prism_theme(theme):
    return theme
"""


DEMOS = (
    DemoSpec("prism-basic", "prism", "基本", "高亮代码并提供复制按钮。", basic),
    DemoSpec(
        "prism-options",
        "prism",
        "行号、换行与主题",
        "显示行号、长行换行，并通过 Dash 回调切换亮暗主题。",
        options,
        python_callback=THEME_CALLBACK,
        source="dash",
    ),
)
