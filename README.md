<p align="center">
  <img src="https://raw.githubusercontent.com/c0debeez/dac-docs/master/src/assets/images/logo.svg" alt="Dash Ant Design" width="96">
</p>

<h1 align="center">Dash Ant Design</h1>

<p align="center">
  <a href="https://pypi.org/project/dash-ant-design/"><img src="https://img.shields.io/pypi/v/dash-ant-design" alt="PyPI version"></a>
  <a href="https://pypi.org/project/dash-ant-design/"><img src="https://img.shields.io/pypi/pyversions/dash-ant-design" alt="Python versions"></a>
  <a href="https://github.com/c0debeez/dash-antd-components/blob/master/LICENSE"><img src="https://img.shields.io/pypi/l/dash-ant-design" alt="MIT license"></a>
</p>

Dash Ant Design brings 150+ components to [Plotly Dash](https://dash.plotly.com/), built on [Ant Design](https://ant.design/). Combine forms, tables, charts, and navigation in Python, and use Dash callbacks to connect them.

## Installation

```bash
pip install dash-ant-design
```

Requires Python 3.10+ and Dash 3.0+. Import the package as `dash_antd_components`.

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

## Documentation

Browse the [interactive examples and API reference](https://www.dash-antd-components.com) or see [dac-docs](https://github.com/c0debeez/dac-docs) to run the documentation locally.
