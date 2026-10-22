# Dash Antd Components documentation

This directory contains the Dash/FastAPI documentation app and is the Vercel
project root. Python dependencies are declared in `pyproject.toml` and resolved
in the repository's shared `uv.lock`. JavaScript tooling stays at the root.

Run these commands from the repository root:

```bash
uv sync --python 3.13 --package dash-ant-design-docs
pnpm install
pnpm run build:docs
pnpm run check:docs
pnpm run typecheck:docs
pnpm run serve:docs
```

For browser and pytest tests, install the optional docs test group with
`uv sync --python 3.13 --package dash-ant-design-docs --group test`.

Change documentation dependencies in this directory's `pyproject.toml` and
run `uv lock` at the repository root. The component package and vendored
`packages/dash-splash-plugin` are editable workspace dependencies. Do not add
a nested `uv.lock` or virtual environment. Pyright uses the root `.venv`.
Tailwind, TypeScript, and Pyright belong to the root `package.json`; do not add
docs JavaScript package manifests or pnpm configuration.

The app lives in `src/`, demos in `src/layouts/`, callbacks in `src/callbacks/`,
and documentation prose in `src/resources/markdown/`. Run
`pnpm run docs:translate:update` after changing translatable text, then rebuild
and check docs. Generated API metadata comes from the installed component package.

Chart and Infographic LLM demos replay checked-in results from
`src/resources/llm/`; deployed requests never contact OpenAI and do not need an
API key. Their "view example code" panels still show live integration examples.
To refresh the prerecorded responses locally, configure `OPENAI_API_KEY`,
`OPENAI_MODEL`, and optionally `OPENAI_BASE_URL`, then run
`PYTHONPATH=docs uv run --package dash-ant-design-docs python docs/scripts/generate_llm_fixtures.py`
from the repository root. Regenerate after changing a demo prompt.

Format example modules with `pnpm run docs:format:examples`. The source viewer
also formats assembled Python examples with Ruff, collecting module-level imports
at the top and separating functions with two blank lines. Local imports remain
in place to preserve deferred imports and avoid circular dependencies. Formatting
is cached per source and runs after localization, including dynamically selected
examples; Ruff therefore belongs to the docs dependencies.

The Table dynamic-settings example keeps row data JSON-only and renders its
static actions through a named browser function. Its `shouldCellUpdate` predicates
compare the corresponding field so checkbox selection does not rerender unchanged
cells. The Table adapter keeps normalized columns stable across selection changes;
named functions still receive the current component props.

The default `font-sans` and ConfigProvider `fontFamily` share the locally bundled
`AlibabaSans` font (Alibaba PuHuiTi 3.0, including Chinese glyphs). `font-mono`
and `fontFamilyCode` use system monospace fonts for code, with the same Chinese
font fallback. Highlight, Markdown code blocks, and the example source viewer
share the token-based syntax palette; default dark token colors target a
minimum 4.5:1 contrast against the code background. Named Highlight themes
retain their original palettes.

Sheet resolves CSS-variable font families in its own container before measuring
Canvas text. When web fonts finish loading, it clears cached text measurements
and recalculates the layout so content-sized headers and values remain readable.

The Vercel project root is this `docs/` directory. Vercel installs from
`docs/pyproject.toml` and the shared root `uv.lock`; both the component and
the bundled startup plugin are workspace dependencies. Enable Vercel's
inclusion of source files outside the Root Directory so it can read the
workspace root and `packages/dash-splash-plugin`.

Vercel's configured build step publishes the checked-in assets to `public/assets`
for CDN delivery and excludes the large original PDF gallery assets from the
Python function. Dash layout, dependency, and callback JSON support gzip;
downloads, uploads, SSE, and Socket.IO bypass it. The Select demo constructs its
100,000 options clientside instead of including them in the initial page response.

The standard Python function bundle limit is **500 MB uncompressed**; request
and response payloads are limited to **4.5 MB**. Hobby with Fluid compute allows
up to **300 seconds**, as configured in `vercel.json`. Check actual packaged size
with `vercel build`; compression does not bypass payload limits. No Node build
is required on Vercel because generated docs assets are checked in.
