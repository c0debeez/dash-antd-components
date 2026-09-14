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

- `docs/src/resources/markdown/<category>/<component>.md` contains page prose and `demo`/`api` directives.
- `docs/src/layouts/<category>/<component>/` contains executable Dash layouts.
- `docs/src/callbacks/` contains callbacks registered by the documentation application.
- `docs/src/utils/catalog.py`, `frontmatter.py`, and `renderer.py` discover, parse, and render documentation sources.
- `docs/src/resources/` contains non-public Markdown, locale catalogs, and source fonts.
- `docs/src/assets/` contains static files served directly by Dash.
- `docs/src/components/` is reserved for reusable Dash AIO or documentation-only components when needed.
- `docs/src/__init__.py` provides the FastAPI application factory and lifespan resources.
- `docs/src/extensions/` registers Dash, ASGI Socket.IO, and OpenAI integrations.
- `docs/src/api/` contains backend API services; `docs/src/utils/` contains translation helpers, the API client, and documentation generation tools.
- `docs/src/resources/generated/api.json` is generated from component metadata and Python signatures.
- `docs/app.py` provides the ASGI and local Uvicorn development entry point.

Regenerate and validate the API documentation after changing component metadata:

```bash
pnpm run build:docs
pnpm run check:docs
cd docs
python app.py
```

Translation catalogs are maintained through the package scripts:

```bash
pnpm run translate:update
pnpm run translate:compile
pnpm run translate:check
```

The persisted `usage-preferences` store is the source of truth for the Dash UI locale. A saved locale wins;
otherwise the initial page selects the first supported browser language and falls back to `zh-cn`. Dash callbacks
pass that locale explicitly to the Babel translation service. Ant Design receives the same locale through
`ConfigProvider`; API handlers remain stateless and do not depend on request-local translation globals.

Component pages use `/components/<component>` and standalone demos use `/examples/<demo-id>`.
Legacy `/components#<demo-id>` links are normalized automatically.

## Documentation MCP server

The deployed documentation application exposes a read-only Dash MCP server at
`https://<documentation-host>/_mcp`. It provides version information, component
and property discovery, localized API documentation, and runnable example source
through the following tools:

- `dac_get_library_info`
- `dac_list_components`
- `dac_get_component`
- `dac_search_props`
- `dac_get_examples`
- `dac_search_g2_examples`
- `dpc_get_library_info`
- `dpc_list_components`
- `dpc_get_component`
- `dpc_search_props`
- `dpc_get_examples`

The `dpc_*` tools query the installed `dash-pdf-components` package independently
of DAC: all 31 public components, typed properties, bilingual PDF descriptions,
and nested PDF.js options. `dpc_get_examples` searches the 75 preserved generation
examples and four PDF documentation demos. Use `query="svg"` to search, or
`example_id="playground-svg"` to retrieve that document's standalone Python source
and required asset paths. `component="Svg"` limits results to documents using
`dpc.Svg`; `dpc.Text` remains distinct from `dac.Text`.

Examples of MCP tool arguments:

```json
{"name": "dpc_get_component", "arguments": {"component": "PDF", "prop": "document", "locale": "zh-cn"}}
{"name": "dpc_search_props", "arguments": {"query": "生成", "component": "PDF"}}
{"name": "dpc_get_examples", "arguments": {"example_id": "playground-svg"}}
```

`dac_search_g2_examples` searches a bundled, JSON-safe G2 example index by
natural-language chart intent. The docs OpenAI chart generator uses the same
local index before calling the model. Rebuild the corpus from AntV's Content
Retrieval Service when upstream examples change:

```bash
pnpm generate:g2-retrieval
```

The generated corpus is checked into
`docs/src/resources/g2/examples.json`; runtime searches do not call the AntV
service or download an embedding model.

Add the published documentation server to Codex:

```bash
codex mcp add dash-antd-components-docs \
  --url https://<documentation-host>/_mcp
```

Or add it to Claude Code:

```bash
claude mcp add dash-antd-components-docs \
  --transport http \
  --scope user \
  https://<documentation-host>/_mcp
```

Other Streamable HTTP MCP clients can use:

```json
{
  "mcpServers": {
    "dash-antd-components-docs": {
      "type": "http",
      "url": "https://<documentation-host>/_mcp"
    }
  }
}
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
