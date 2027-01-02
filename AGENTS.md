# Agent Handoff Guide

Read this guide before editing. Use the manifests, source and tests for the current contract, not an earlier handoff or a generated artifact in isolation.

## Working agreements

- Inspect `git status -sb` and relevant diffs first. Preserve existing edits, including untracked work. Do not reset, restore, or broadly clean the checkout.
- Do not stage, commit, push, tag or publish unless requested. Report the files changed, commands run, failures and skipped checks.
- This repository owns the component library. The FastAPI documentation app, examples, MCP tools and Vercel configuration live in **`../dac-docs/`**, a separate Git repository. Read its `AGENTS.md` before editing it. Do not assume a `docs/` symlink or add docs dependencies to the library.
- Prefer CodeGraph for symbols, callers and impact; use `rg` for literals, configuration and generated files. Re-read recent edits directly while the index catches up. Use Context7 for current library documentation when available; check installed types and source for version-specific behavior.

## Version and runtime

- Release reference: `v0.3.0` (`d0f2888`). The npm and PyPI distribution name is `dash-ant-design`; Python imports and the browser namespace use `dash_antd_components`. Keep `package.json` and `pyproject.toml` versions aligned. Verify release contents against the tag, not just the Unreleased heading in `CHANGELOG.md`.
- The library requires Python >=3.10 and Dash >=4.5.0. Its dev group pins Dash 4.5.2. Import DAC **before** constructing the Dash app: `dash_antd_components/__init__.py` selects React and ReactDOM 19.2.4 process-wide.
- TypeScript 5.9, React 19 types, Ant Design `^6.7.5`, Webpack 5 and `@plotly/webpack-dash-dynamic-import`. Check `pnpm-lock.yaml` for resolved versions. React and ReactDOM are external to the UMD bundle.
- Docs use Python >=3.13 and a separate environment. Local development uses the built checkout via an editable install. Vercel installs from PyPI and serves `app:app`. Check the docs manifest for its version constraints; do not commit local path overrides.

## Component workflow

Use the local `plotly-dash-component-converter` skill as a starting point.

1. Inspect a similar wrapper, prop contract, export, generated class, chunk registration and tests. Design a serializable Python API before mapping React props.
2. Keep docgen-facing wrappers synchronous in `src/components/core/`, `src/components/extensions/` or `src/components/utilities/`. Runtime implementations live in `src/components/fragments/`; `fragments/async/` contains grouped lazy exports. Use `React.lazy`, the existing `AsyncBoundary` and stable chunk names for heavy code.
3. Document public props in `src/props/`, export the interface from the relevant index and the wrapper from `src/index.ts`. Use `dash_prop_typing.py` for Python typing refinements that docgen cannot infer.
4. Add serialization and metadata tests plus focused browser coverage for rendering, lifecycle and callback behavior. Build before testing a changed public contract. Update corresponding docs, examples and translations.
5. When removing a public component, explicitly check for stale generated Python classes, exports, lazy resources, tests and docs. Do not add compatibility aliases or restore removed wrappers without a migration decision.

## Dash boundary rules

- Public props must be JSON-safe, apart from intentional Dash component slots. Use `renderDashSlot` or path-aware slot helpers for serialized children. Never publish React events, DOM nodes, class instances, Date, Map, Set, functions or cyclic values via `setProps`.
- Keep controlled state independent of optional event subscriptions. Publish changed values at the interaction point. Normalize event details; use the shared publisher for visualization streams. `emitLazy` skips expensive normalization for rejected events; a factory returning `undefined` suppresses publication.
- Resolve named functions through `window.dashAntdFunctions`; handle missing registrations defensively. Look up the current registry at invocation so late registration and replacement work. `resolveProp` preserves unchanged object/array references: copy before writing. Clone Chart/Sheet inputs at the engine boundary.
- Use `getLoadingState(loading_state)` and `data-dash-is-loading` for Dash loading, distinct from product-specific loading props. Use `setPersistence` in `src/index.ts` for `dashPersistence`.
- Preserve `id`, `className`, `style`, `role`, `dir`, `lang`, `tabIndex`, `data-*` and `aria-*` where the wrapper owns a DOM root. Clean up listeners, observers, pending frames and async work on unmount.

## Current component contracts

- Use `items` for Tabs, Collapse, Timeline and Menu; `columns` for Table; `treeData` for Tree and TreeSelect. Keep supported children such as Layout, Card, Skeleton, Typography and Table summaries. Use `Tree(directory=True)`, `Upload(drag=True)` and `RadioGroup(optionType="button")`.
- Table and Tree accept **input** flags in `eventData`, unlike visualization event outputs. Table: `selectedRows`, `currentDataSource`; Tree: `selectedNodes`, `checkedNodes`. Each defaults to true. False skips future full-record updates without clearing prior values or suppressing key updates.
- Table columns support `renderType` of `badge` or `tag` with `valueEnum`, or `actions` with keyed buttons. Custom renderers take precedence. `rowAction` reports action, rowKey and timestamp; validate actions and row access server-side. Ordinary tables should not request `async-table-values.js`.
- DndKit keeps drag feedback in React. The Table flat-column adapter publishes reordered `columns` on drop; do not add a second reorder callback. For optimistic sortables use the final `source.index` even when target equals source. Docs row/list callbacks in `../dac-docs/src/assets/js/bundle.js` commit order synchronously. Persist business IDs and revisions, not rendered children; stale acknowledgments must not overwrite newer order.
- Use `Motion` for visibility/collapse, `MotionGroup` for keyed lists and `ViewTransition` for snapshot transitions. Anchor hash navigation lives in `src/components/fragments/anchorHashNavigation.ts`, not a public prop.
- `Markdown` renders streaming prose; `Highlight` renders source. Register Prism grammars and aliases only in `src/utils/highlight.tsx`. Mermaid fences show highlighted source, not diagrams. Reuse `src/utils/fonts.ts` for token-aware font resolution and fallbacks.
- `JsonViewer` is the read-only code view; `JsonTree` adds search, debounce and editing. Share the model and interactions under `src/components/fragments/json/` but keep their chunks independent. Do not pull editors, JsonTree or Prism into JsonViewer.

## Visualization

- Public names: `Chart` (AntV G2), `Sheet` (AntV S2) and `Infographic`. Preserve `"g2"` and `"s2"` as engine source identifiers in the shared event protocol, not public component aliases. See `src/props/shared/events.ts` and `src/utils/dashEvents.ts`.
- Keep React integration in `src/components/fragments/Chart.tsx` separate from `chart/runtime.ts`, `chart/options.ts` and `chart/events.ts`. Use `options.theme` and `dash_antd_components/chart-palettes.json` for Chart presets. Respect explicit overrides, including the `dark` key.
- Sheet uses `async-sheet.js`. Its default theme (including `themeCfg.name="default"`) follows ConfigProvider; preserve named S2 presets. The docs compose copy/download controls in `../dac-docs/src/layouts/extensions/sheet/layout.py` and `../dac-docs/src/callbacks/extensions/sheet_tools.py`. There is no separate switcher or export wrapper to build or test.
- Derive defaults from the nearest ConfigProvider, not DOM classes or media queries. Reuse `useDeepCompareSignal`, `useResizeObserver`, `visualizationTheme` and `browserDownload` as appropriate. Test hidden containers becoming visible and rapid size changes. Keep downloads on the current route and revoke temporary object URLs.
- Offline tooling lives under `dash_antd_components/prompts/` and `dash_antd_components/validators/`. Keep prerecorded generation demos separate from live generation services; do not add public generation endpoints.

## Build and packaging

- `pnpm run build` runs `build:js` then `build:backends`. JS builds refresh icon bundles and `build/chunk-groups.json`. Backend generation builds `build/semantic-dom.json`, runs `dash-generate-components`, normalizes metadata and generates Python typing and icons. Do not hand-edit generated classes, `_imports_.py`, `_types.py`, metadata or bundles.
- `dash_antd_components/__init__.py` is tracked source. At import it discovers `async-*.js` on disk and registers each with `async: "lazy"` in `_js_dist`. Restart long-running Python processes when chunk names change. `proptypes.js` is a development resource. CSS is injected by the owning JS bundles.
- Check `MANIFEST.in`, `pyproject.toml` and npm's `files` list separately. Python distributions include runtime JS, metadata, package info and typing files; npm excludes `proptypes.js` and Python metadata. Neither ships the Semantic DOM registry. Do not remove tracked prompts, validators or chart palettes during cleanup.
- Stable `vX.Y.Z` tag pushes trigger `.github/workflows/publish.yml` for npm and PyPI. Check version alignment and inspect the built distributions before tagging. Do not use a release tag for a dry run.

## Bundle safeguards

- Keep App, Typography and Button synchronous. The v0.3.0 split experiments reduced entry size but increased docs first-load transfer and introduced failure modes for root context and text. Re-evaluate only with actual cold/warm page measurements, delayed/failed chunks and first Message, Notification and Modal calls.
- Do not expose all of Ant Design on `window`. Use ESM imports. Keep async component CSS with its owning chunk, additional locales grouped by language, and `async-highlight-shared.js` shared between Markdown and Highlight.
- `visualizationCommon` in `webpack.config.js` groups modules used by at least two visualization chunks. Keep `async-viz-canvas-shared.js` for shared canvas dependencies and check `async-viz-lodash.js` stays out of unrelated pages.
- Check per-file gzip (200 KiB maximum) and first-load group budgets in `tests/test_release_contracts.py`, plus icon and locale tests. Do not raise budgets to hide duplication. For dependency changes, compare one-off Webpack Stats and actual compressed bytes against a matched baseline. Keep temporary data outside Git; do not add permanent analysis scripts or CI artifacts by default.

## Validation

Run focused tests first. For component changes, use the relevant steps below from the repository root:

```bash
pnpm install --frozen-lockfile
uv sync --locked --group dev
pnpm run build
pnpm run lint
pnpm exec tsc --noEmit
pnpm test
pnpm run test:browser
```

- For runtime-only iterations use `pnpm run build:js`; rebuild backends after public prop, export or typing changes. Run `uv build --no-sources` for release checks and inspect both wheel and sdist.
- Root contract tests are split across `tests/test_*_contracts.py` and related modules. `pnpm test` alone skips opt-in browser cases. `pnpm run test:browser` enables the React 19 and JsonViewer suites, not the separate docs browser tests. Use compatible Chrome and ChromeDriver versions, check browser logs and explicitly report any unverified scenarios.

## Documentation workflow

Paths in this section are relative to `../dac-docs/`. Use `src/resources/markdown/` for prose, `src/layouts/` for runnable examples and `src/callbacks/` for callbacks. Use DAC Markdown for prose and Highlight for code. Keep Chinese and English catalogs synchronized.

- Build the library first. Follow the docs repository's environment setup; preserve the editable checkout with `.venv/bin/poe` or `uv run --no-sync poe`. Start the development app with `uv run --no-sync poe serve`.
- When Semantic DOM changes, sync the library's `build/semantic-dom.json` to `src/resources/generated/semantic-dom.json`. Regenerate `src/resources/generated/api.json` from package metadata and Python typing. Fix source types instead of patching generated tables.
- Run `.venv/bin/poe translate-update` for catalog changes, then `.venv/bin/poe build` (compile translations, generate API, subset fonts and build CSS), `.venv/bin/poe check` and `.venv/bin/poe typecheck`. Review generated diffs and run relevant docs tests with `.venv/bin/python -m pytest -q --headless` and explicit test paths.

## Regression coverage and follow-up

- Highlight: root coverage in `tests/test_highlight_contracts.py` and `tests/test_highlight_theme.py`. Browser coverage in `../dac-docs/`: `tests/test_component_rendering.py` (theme and line numbers) and `tests/test_highlight_mermaid_browser.py` (source and streaming). Re-run these when changing fonts, themes or shared grammars.
- Sheet: tests in `../dac-docs/` cover copy/download in `tests/test_sheet_export.py` and deferred rendering in `tests/test_extension_lifecycle_browser.py`. Keep the grid-analysis, theme and population demos covered when changing S2 integration.
- Open issue in `../dac-docs/` (2027-01-02): `tests/test_component_rendering.py::test_sheet_documented_examples_render` reaches its final console assertion but loads `src/assets/scene/view.js` as a classic script. Align the standalone test fixture with `src/extensions/init_dash.py` (`assets_path_ignore=[r"^scene$"]`) and re-run it; do not suppress console errors. Remove this note once verified.
