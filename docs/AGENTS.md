# Documentation Project

This `docs/` directory is the Vercel root and owns the Dash/FastAPI app,
examples, translations, API services, generated assets, and docs tests. Python
dependencies live in `docs/pyproject.toml`, with one root `uv.lock` and `.venv`.
Deployment resolves that project and its workspace dependencies: the component
library and `packages/dash-splash-plugin`. Vercel must include files outside
the docs Root Directory.
JavaScript dependencies and docs commands live in the root `package.json` and
pnpm lockfile. Do not add nested package manifests, pnpm configuration, Python
lockfiles or virtual environments inside docs.

Do not add docs dependencies to the component package's published runtime
requirements. Use docs dependencies and root JavaScript devDependencies.
Runtime metadata comes from `Path(dash_antd_components.__file__).parent`.
Rebuild the component library after editing public props, then regenerate docs.

Commands from the repository root:

```bash
uv sync --python 3.13 --package dash-ant-design-docs
pnpm install
pnpm run build:docs
pnpm run check:docs
pnpm run typecheck:docs
pnpm run test:docs
pnpm run serve:docs
```

Use `uv sync --python 3.13 --package dash-ant-design-docs --group test` before
running docs tests directly; `pnpm run test:docs` selects that group itself.

`src/resources/generated/api.json`, demo function bundle, locale catalogs, CSS, and subset font belong here. The JavaScript bundle, generated Python classes, and semantic DOM registry belong in the component project.

Run `uv lock` after changing docs dependencies; do not add a generated
`requirements.txt`. Existing PDF/MCP expectations may lag component APIs; keep
those failures separate from dependency migration regressions. Browser tests
require a working ChromeDriver environment.
