<p align="center">
  <img src="https://raw.githubusercontent.com/c0debeez/dash-antd-components/master/assets/logo.svg" alt="Dash Ant Design" width="96">
</p>

<h1 align="center">Dash Ant Design</h1>

<p align="center">
  <a href="https://pypi.org/project/dash-ant-design/"><img src="https://img.shields.io/pypi/v/dash-ant-design" alt="PyPI version"></a>
  <a href="https://pypi.org/project/dash-ant-design/"><img src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fpypi.org%2Fpypi%2Fdash-ant-design%2Fjson&amp;query=%24.info.requires_python&amp;label=python&amp;color=blue" alt="Python version requirement"></a>
  <a href="https://github.com/c0debeez/dash-antd-components/blob/master/LICENSE"><img src="https://img.shields.io/pypi/l/dash-ant-design" alt="MIT license"></a>
</p>

Dash Ant Design brings 150+ components to [Plotly Dash](https://dash.plotly.com/), built on [Ant Design](https://ant.design/). Combine forms, tables, charts, and navigation in Python, and use Dash callbacks to connect them.

## Installation

```bash
pip install dash-ant-design
```

Requires Python 3.10+ and Dash 4.5+. Import `dash_antd_components` before creating
the Dash app. Importing the package selects React and ReactDOM 19.2.4 for all Dash
apps in the process, overriding any earlier `REACT_VERSION` selection.

## Quickstart

This app updates a progress bar as you move the slider.

```python
from dash import Dash, Input, Output, callback

import dash_antd_components as dac

app = Dash(__name__)

app.layout = dac.ConfigProvider(
    dac.Card(
        [
            dac.Slider(id="completion", value=40),
            dac.Progress(id="progress", percent=40),
        ],
        title="Project progress",
        style={"maxWidth": 480, "margin": "48px auto"},
    )
)


@callback(Output("progress", "percent"), Input("completion", "value"))
def update_progress(value):
    return value


if __name__ == "__main__":
    app.run(debug=True)
```

Run `python app.py` and open [http://127.0.0.1:8050](http://127.0.0.1:8050).

## Chart themes

Set `options["theme"]` to `"default"`, `"academy"`, `"lagoon"`,
`"amber"`, `"mint"`, `"coral"` or `"iris"`.
All presets follow the nearest ConfigProvider's light or dark mode.
Omit `theme` to inherit the ConfigProvider palette instead.

![Seven chart palettes in light and dark mode](assets/chart-themes.png)

```python
import dash_antd_components as dac

chart = dac.Chart(
    options={
        "type": "interval",
        "theme": "default",
        "data": [{"region": "Asia", "sales": 34}, {"region": "Europe", "sales": 25}],
        "encode": {"x": "region", "y": "sales", "color": "region"},
    }
)
```

For a custom palette, replace `"theme": "default"` with a dictionary.
Top-level settings apply in both modes. In dark mode, `dark` overrides
only the settings you specify. Use `color` for a single series and
`category10` for categorical colors, as in the regional sales chart above.

```python
chart.options["theme"] = {
    "color": "#008665",
    "category10": ["#008665", "#3659C9"],
    "dark": {
        "color": "#42DEAE",
        "category10": ["#42DEAE", "#8FAAFF"],
    },
}
```

## Documentation

Browse the [interactive examples and API reference](https://www.dash-antd-components.com).
