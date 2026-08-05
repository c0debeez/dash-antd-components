# Dash Ant Design

Ant Design components for Plotly Dash.

## Installation

```bash
pip install dash-ant-design
```

## Usage

```python
import dash_antd_components as dac
```

## Documentation development

The documentation source is split by responsibility:

- `docs/<category>/<component>.md` contains page prose and `demo`/`api` directives.
- `docs/examples/` contains executable Dash layouts and callbacks.
- `docs/*.py` contains the documentation application, localization, and API generation modules.
- `docs/_generated/api.json` is generated from component metadata and Python signatures.
- `docs/app.py` is the documentation application entry point.

Regenerate and validate the API documentation after changing component metadata:

```bash
pnpm run build:docs
pnpm run check:docs
uv run python -m docs
```

Component pages use `/components/<component>` and standalone demos use `/examples/<demo-id>`.
Legacy `/components#<demo-id>` links are normalized automatically.

## Publishing

Build the JavaScript and generated Python components, then create the Python
source and wheel distributions with uv:

```bash
pnpm run build
pnpm run dist
pnpm run publish:pypi:dry-run
```

Publish to PyPI with a project-scoped API token:

```bash
export UV_PUBLISH_TOKEN=pypi-...
pnpm run publish:pypi
```

Publish the JavaScript package separately:

```bash
pnpm run publish:npm
```

`just publish` builds the project and runs both publishing commands. Published
versions are immutable, so update the version before invoking a real release.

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
