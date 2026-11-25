# Documentation Project

This `docs/` directory is the Vercel root and owns the Dash/FastAPI app,
examples, translations, API services, generated assets, and docs tests. Python
dependencies live in `docs/pyproject.toml`, with one root `uv.lock` and `.venv`.
Local development resolves the editable component through the root project's
workspace source override. Standalone deployment installs the component and
splash plugin from their pinned PyPI releases. Keep workspace/path overrides
out of `docs/pyproject.toml`; Vercel does not require a parent or sibling checkout.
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
`poe serve` runs `python app.py` with `DEV_TOOLS=true`; direct runs use the environment or `.env.local`.
`DEV_TOOLS=false` disables debug/reload and API documentation, including the
header button, `/docs`, and `/api/openapi.json`. Vercel sets this explicitly in
`vercel.json`; the credential-bearing `.env.local` stays excluded from deployment.

`src/resources/generated/api.json`, the Semantic DOM registry, demo function bundle,
locale catalogs, CSS, and subset font belong here. The JavaScript bundle and
generated Python classes belong in the component project.

Run `uv lock` after changing docs dependencies; do not add a generated
`requirements.txt`. Browser tests require ChromeDriver matching the installed
Chrome version.
