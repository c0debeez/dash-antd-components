# Documentation Project

This `docs/` directory is the Vercel root and owns the Dash/FastAPI app,
examples, translations, API services, generated assets, and docs tests. Python
dependencies live in the root `pyproject.toml` docs group, with one root `uv.lock`
and `.venv`. Deployment uses generated `docs/requirements.txt` with `-e ..` for
the component library and published PDF dependencies, not a sibling checkout.
JavaScript dependencies and docs commands live in the root `package.json` and
pnpm lockfile. Do not add nested package manifests, pnpm configuration, Python
projects, lockfiles, or virtual environments.

Do not add docs dependencies to the component package's published runtime
requirements. Use root Python dependency groups and JavaScript devDependencies.
Runtime metadata comes from `Path(dash_antd_components.__file__).parent`.
Rebuild the component library after editing public props, then regenerate docs.

Commands from the repository root:

```bash
uv sync --python 3.13 --group docs
pnpm install
pnpm run build:docs
pnpm run check:docs
pnpm run typecheck:docs
pnpm run test:docs
pnpm run serve:docs
```

`src/resources/generated/api.json`, demo function bundle, locale catalogs, CSS, and subset font belong here. The JavaScript bundle, generated Python classes, and semantic DOM registry belong in the component project.

Run `pnpm run docs:generate:requirements` after changing the root docs group;
`check:docs` detects stale deployment requirements. Existing PDF/MCP expectations
may lag component APIs; keep those failures separate from dependency migration
regressions. Browser tests require a working ChromeDriver environment.
