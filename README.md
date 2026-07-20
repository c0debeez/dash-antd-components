# Dash Ant Design

Ant Design components for Plotly Dash.

## Installation

```bash
pip install dash-ant-design
```

## Usage

```python
import dash_antd_components as ant
```

## React compatibility

The JavaScript bundle is built and tested with React 19.2.4 by default while remaining compatible with React 18.3.1. React is provided by Dash at runtime and is not bundled or selected when this package is imported.

React 19 requires a Dash version that includes Plotly Dash PR #3880. Until that support is released, the test suite uses the same `umd-react` resources and compatibility shim as that PR without changing the package's stable Dash dependency.

```bash
REACT_VERSION=19.2.4 python app.py
```

To run an application or the compatibility suite with React 18:

```bash
REACT_VERSION=18.3.1 python app.py
pnpm run test:react18
```
