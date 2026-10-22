# Documentation Project

This `docs/` directory is the Vercel root and owns the Dash/FastAPI app,
examples, translations, API services, generated assets, and docs tests. Python
dependencies live in `docs/pyproject.toml`, with one root `uv.lock` and `.venv`.
Deployment resolves that project and its workspace dependencies: the component
library and `packages/dash-splash-plugin`. Vercel must include files outside
the docs Root Directory.
Docs Python tasks live in `docs/pyproject.toml`; docs-only JavaScript tools live
in `docs/package.json` and share the root pnpm lockfile. Do not add a nested
pnpm configuration, Python lockfile or virtual environment inside docs.

Do not add docs dependencies to the component package's published runtime
requirements. Use docs-only Python and JavaScript dependencies.
Runtime metadata comes from `Path(dash_antd_components.__file__).parent`.
Rebuild the component library after editing public props, then regenerate docs.

Install from the repository root, then run docs tasks from `docs/`:

```bash
uv sync --python 3.13 --package dash-ant-design-docs
pnpm install
cd docs
uv run --group dev poe build
uv run --group dev poe check
uv run --group dev poe typecheck
uv run --group dev --group test poe test
uv run --group dev poe serve
```

Use `uv sync --python 3.13 --package dash-ant-design-docs --group test` before
running docs tests directly; `uv run --group dev --group test poe test` selects both groups.

`src/resources/generated/api.json`, the Semantic DOM registry, demo function bundle,
locale catalogs, CSS, and subset font belong here. The JavaScript bundle and
generated Python classes belong in the component project.

Run `uv lock` after changing docs dependencies; do not add a generated
`requirements.txt`. Existing PDF/MCP expectations may lag component APIs; keep
those failures separate from dependency migration regressions. Browser tests
require a working ChromeDriver environment.
