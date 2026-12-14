# Dash Ant Design

Ant Design components for Plotly Dash.

## Installation

```bash
pip install dash-ant-design
```

## Usage

Import the generated Python package as `dash_antd_components`:

```python
from dash import Dash, Input, Output, State, callback, html

import dash_antd_components as dac

app = Dash(__name__)

app.layout = dac.ConfigProvider(
    dac.Space(
        [
            dac.Input(id="name", placeholder="Your name", value="Dash"),
            dac.Button("Greet", id="greet", type="primary"),
            html.Div(id="message"),
        ],
        orientation="vertical",
        size="medium",
    )
)


@callback(Output("message", "children"), Input("greet", "n_clicks"), State("name", "value"))
def greet(n_clicks, name):
    if not n_clicks:
        return "Click the button to start."
    return f"Hello, {name or 'Dash'}!"


if __name__ == "__main__":
    app.run(debug=True)
```

### Chart

`dac.Chart` wraps AntV G2 v5. Pass a JSON-safe G2 options dictionary through the `options` prop:

```python
chart_options = {
    "type": "interval",
    "data": [
        {"category": "A", "value": 40},
        {"category": "B", "value": 65},
        {"category": "C", "value": 52},
    ],
    "encode": {"x": "category", "y": "value", "color": "category"},
    "axis": {"y": {"title": "Value"}},
}

chart = dac.Chart(id="sales-chart", options=chart_options, style={"height": 360})
```

### Mermaid

Pass a diagram definition directly or use a fenced `mermaid` block in Markdown:

```python
code = "flowchart LR\n    Draft --> Review --> Publish"
diagram = dac.Mermaid(id="review", code=code)
article = dac.Markdown(content=f"```mermaid\n{code}\n```")
```

Diagrams follow the nearest `ConfigProvider` and fall back to highlighted
source if rendering fails. Markdown also shows highlighted source until
the fence closes. Use `mermaid=False` on Markdown
or `dac.Highlight(code=code, language="mermaid")` for source only.

### Browser utilities

Use browser utilities when a callback needs keyboard, layout, or visibility
state. Keep search, scrolling, and selection feedback local to the browser.

```python
system_theme = dac.MediaQuery(id="system-theme", query="(prefers-color-scheme: dark)")
search_hotkey = dac.Hotkey(id="search-hotkey", keys="mod+k", preventDefault=True)
panel_size = dac.ResizeObserver(id="panel-size", target="panel")
panel_visibility = dac.IntersectionObserver(id="panel-visibility", target="panel")
panel = dac.ScrollArea(id="panel", style={"height": 320}, children="Scrollable content")
commands = dac.CommandPalette(id="commands", items=[{"key": "overview", "label": "Overview"}])
```

Read `Hotkey.n_presses` and `CommandPalette.n_selects` as callback inputs so
repeating the same action still triggers the callback. Set
`Dropdown(trigger=["selection"])` to open a menu beside selected text.

### Sheet

`dac.Sheet` wraps AntV S2. Provide `dataCfg` with fields and records, plus optional S2 `options`:

```python
sheet_data = {
    "fields": {"rows": ["province"], "columns": ["type"], "values": ["sales"]},
    "data": [
        {"province": "Zhejiang", "type": "Furniture", "sales": 1200},
        {"province": "Zhejiang", "type": "Office", "sales": 950},
        {"province": "Jiangsu", "type": "Furniture", "sales": 880},
    ],
    "meta": [
        {"field": "province", "name": "Province"},
        {"field": "type", "name": "Category"},
        {"field": "sales", "name": "Sales"},
    ],
}

sheet = dac.Sheet(
    id="sales-sheet",
    dataCfg=sheet_data,
    options={"width": 720, "height": 360},
)
```

### VideoPlayer

`dac.VideoPlayer(src="/assets/demo.mp4")` plays a browser-supported video file.
URLs whose path ends in `.m3u8` use HLS. Set `sourceType="hls"` when the URL
has no playlist extension. Native HLS is preferred where available; otherwise
the HLS engine loads on demand. MPEG-DASH is not supported.
To migrate from `source={...}`, pass its URL as `src`, move its optional
`key` to `sourceKey`, and use `sourceType="hls"` only when auto-detection
cannot identify the playlist. Change callbacks that used `Output(..., "source")`
to update `src` instead.

## Dash state and events

- Bind callbacks to state props such as `value`, `layout`, or `playing`. For text inputs, use `Input("entry", "n_submit")` with `State("entry", "value")` and `prevent_initial_call=True` to handle Enter. Neither `n_submit` nor `n_blur` requires initialization.
- Text input `debounce=True` waits for Enter or blur. A positive number delays typing updates in milliseconds. Enter and blur commit the pending value with the counter; a different value from Dash replaces the pending edit.
- Use `events` to opt into detailed `eventData` where supported. For media, subscribe to `timeupdate` to read `currentTime`. Pause, seek completion and playback end synchronize the position even when progress notifications are rate-limited. Use a command with a new `seq` for one-off actions such as seeking.
- Enable `persistence` only for state that should survive a remount. `PasswordInput` does not support persistence. The generator derives default fields from the `setPersistence` registrations in `src/index.ts`.

## Documentation development

The documentation app and Vercel configuration live in the separate
[`dash-antd-components-docs` repository](https://github.com/c0debeez/dash-antd-components-docs).
That project manages its own dependencies and installs the published component
package. Building and testing the component library does not require a docs
checkout. For release handoff, `pnpm run generate:semantic-dom` produces
`build/semantic-dom.json` for the documentation repository.

In the docs repository, run `pytest -s --headless tests/benchmarks/dashboard.py`
to compare 50, 100 and 200 grid panels. Each case includes one Chart, Sheet
and Table plus lightweight panels. Timings include Selenium interaction and
polling overhead; compare repeated runs on the same machine.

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
- `dac_search_chart_examples`

Examples of MCP tool arguments:

```json
{"name": "dac_get_component", "arguments": {"component": "Button", "locale": "en-us"}}
{"name": "dac_get_component", "arguments": {"component": "EventSource", "locale": "zh-cn", "include_documentation": true}}
{"name": "dac_search_props", "arguments": {"query": "loading", "component": "Button"}}
{"name": "dac_get_examples", "arguments": {"component": "Chart", "locale": "en-us"}}
```

`dac_get_component` returns property metadata by default. Set
`include_documentation` to `true` to also receive the page's localized Markdown
prose in `documentation`, without frontmatter or internal demo/API directives.
Example source remains available separately through `dac_get_examples`.

`dac_search_chart_examples` searches a bundled, JSON-safe G2 example index by
natural-language chart intent. The docs OpenAI chart generator uses the same
local index before calling the model. Rebuild the corpus from AntV's Content
Retrieval Service when upstream examples change:

```bash
uv run --group dev poe generate-chart-retrieval
```

Run the command from the documentation repository. Its generated corpus is
checked into `src/resources/chart/examples.json`; runtime searches do not call
the AntV service or download an embedding model.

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

## Python typing

Run `pnpm run build:backends` to regenerate Python types from the TypeScript
props and the focused overrides in `dash_prop_typing.py`. A TypeScript-checker
pass restores omitted union branches and literal values before Dash regenerates
the bindings and development validators. Validators recognize serialized Dash
component slots as well as React nodes. The build then derives
instance attribute annotations from the generated constructor signatures and
emits the `py.typed` package marker. No separate handwritten `.pyi` files or
per-component attribute lists are maintained.

Instance declarations are inside `typing.TYPE_CHECKING`: they help IDEs but do
not create runtime attributes or change defaults. An omitted Dash property may
still be absent at runtime. Types that remain `Any` in the generated signature
remain permissive; improve their source metadata rather than patching the output.

## React compatibility

The package requires Python >=3.10 and Dash >=3.0.0. The build and TypeScript
definitions use React/ReactDOM 18.3.1. React is provided by Dash and is not
bundled with the components; importing `dash_antd_components` does not override
the application's React runtime. React 18 is the default supported baseline,
and React 19 remains optional when supplied by the installed Dash release.

The docs application requires Python >=3.13 and pins Dash 4.5.2 for reproducible
development and tests; this does not raise the published component's minimum
Dash version. It uses Dash's default React 18.3.1 runtime. See
[docs setup](https://github.com/c0debeez/dash-antd-components-docs#readme) for installation and startup.

Video.js packages remain version-aligned. No `REACT_VERSION` override is needed
for normal startup. To explicitly select the build baseline:

```bash
REACT_VERSION=18.3.1 python app.py
```
