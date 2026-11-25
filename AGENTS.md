# Agent Handoff Guide

This file is the operational handoff for agents working in this repository. Read it before editing.

## Repository State

- The worktree is intentionally dirty and contains a large, connected migration. Never reset, restore, or delete changes just because they are uncommitted.
- The docs application and Vercel root live in `docs/`. Python dependencies and tasks are declared in `docs/pyproject.toml` and share the root `uv.lock` and `.venv` locally. The root `tool.uv.sources` override selects the editable component for local development; standalone docs deployment installs the pinned component and splash-plugin releases from PyPI without parent/sibling checkouts. Do not add workspace/path overrides to `docs/pyproject.toml`. Docs-only JavaScript tools live in `docs/package.json` and share the root pnpm lockfile. Do not add docs dependencies to the component's published runtime requirements.
- Do not commit or stage changes unless explicitly asked; leave the worktree dirty and summarize your edits (files touched, commands run, remaining failures) in your final handoff message.
- Work with edits already present in a file. Do not use `git checkout --`, `git reset --hard`, or broad generated-file cleanup.
- Current package version is `0.1.3`; the React package is `dash-ant-design` and the Python namespace is `dash_antd_components`.
- Ant Design is pinned to `^6.7.2`. The component requires Dash `>=3.0.0`, builds against React/ReactDOM `18.3.1` and React 18 type definitions, and does not change Dash's selected React runtime on import. React 19 remains optional. Docs development and tests pin Dash `4.5.1`, default to React `18.3.1` and require Python `>=3.13`. PDFViewer and its dependencies/resources/examples are removed; do not restore them.
- Devtools Plus is a docs-only PyPI dependency declared in `docs/pyproject.toml` and resolved in the root `uv.lock`. Use the upstream release without a Git/path source override, custom theme patches, or vendoring under `packages/`.
- Start docs development with `uv run --group dev poe serve` from `docs/`. This uses FastAPI CLI with `[tool.fastapi] entrypoint = "app:app"`, port 8050, `DEV_TOOLS=true`, and reload limited to `src/`. `docs/app.py` only exports the wrapped ASGI application; Vercel keeps the same entrypoint. Do not restore a custom `uvicorn.run()` launcher.
- G6, L7, and X6 sources/docs/tests are currently removed in the worktree. Treat this as existing project direction, not collateral to restore.
- Legacy public compound wrappers are being removed in favor of modern JSON APIs: Tabs `items`, Collapse `items`, Timeline `items`, Menu `items`, Table `columns`, and Tree `treeData`. Do not remove legitimate child APIs such as Layout, Card, Skeleton, Typography, or Table summary components.

## Current Progress

- The public visualization components are `Chart` (AntV G2) and `Sheet` (AntV S2).
- Keep public source files, props, generated Python classes, docs page keys, tests, and examples on the `Chart`/`Sheet` names. Chart generation modules live under `prompts/chart.py`, `validators/chart.py`, and `docs/src/api/**/chart.py`; docs pages live under `layouts/extensions/{chart,sheet}`. Do not add compatibility aliases or restore `g2`/`s2` public paths.
- Chart and Sheet use a shared JSON-safe event model in `src/props/shared/events.ts` and `src/utils/dashEvents.ts`; protocol sources remain `"g2"` and `"s2"` because they identify the underlying engines.
- Chart/Sheet public options and event props are typed through `Chart*` and `Sheet*` names in `dash_prop_typing.py`; docs and examples must stay synchronized with generated Python metadata.
- Sheet has ConfigProvider token-based theme generation, grid-analysis support, population examples, and custom function contexts.
- Anchor hash navigation is implemented internally through `src/components/fragments/anchorHashNavigation.ts`; the unpublished `hashNavigation` prop was intentionally removed.
- Markdown remains the streaming prose renderer. Highlight is the dedicated source-code renderer based on prism-react-renderer, with copy, line-number, wrap, language, and theme props. The former public Prism component is removed without an alias.
- Highlight and Markdown share `src/utils/highlight.tsx`; language grammars and aliases are registered only there. Webpack emits `async-highlight-shared.js`.
- Chart, Sheet, and Infographic share deep comparison, resize observation, browser download, and theme helpers under `src/utils/`.
- Webpack emits a broad `async-viz-shared.js` for modules used by at least two visualization entry chunks, plus `async-viz-canvas-shared.js` for shared canvas dependencies. The broad group replaces the narrow `async-antv-shared.js` package-name allowlist and captures Lodash, event emitters, AntV internals, and shared exports.
- `SheetSwitcherPatched` uses `@dnd-kit/react`, consistent with `src/components/fragments/DndKit.tsx`. Direct `react-beautiful-dnd` and `@types/react-beautiful-dnd` dependencies are removed; S2 may still retain them transitively.
- DndKit drag feedback stays in React. The Table flat-column adapter commits `columns` through `setProps` on drop; do not register a second column-reorder callback. Table rows, Listy, and generic sortable demos commit through synchronous clientside callbacks in `docs/src/assets/js/bundle.js`. Optimistic sortables use the final `source.index`, even when the target is the source itself. Sortable save callbacks receive only final business IDs and revisions; save acknowledgments must not rebuild the list or overwrite newer orders.
- Unused `@reactuses/core` is removed.
- JavaScript builds, root tests, docs builds, translation/docgen checks and Pyright pass. Chart scenario switching and OpenAPI documentation browser checks pass with ChromeDriver matching the installed Chrome version. Devtools integration tests target the upstream PyPI plugin, not the former fork's host-theme behavior.
- If browser tests cannot run in this environment, do not treat this as a blocker: complete static validation, state explicitly in your handoff which `dash_duo` tests were not executed, and do not mark browser-facing behavior as verified.
- Component contracts are split across `tests/test_*_contracts.py` and related modules. Run the full root test suite; the former `tests/test_component_contracts.py` no longer exists.

## Technology Stack

- TypeScript 5.9, React 18 build/type baseline with React 19-compatible wrappers, Ant Design 6.7
- Plotly Dash component generation through `dash-generate-components`
- Webpack 5 with `@plotly/webpack-dash-dynamic-import`
- AntV G2 and S2 exposed as the lazy `Chart` and `Sheet` extensions, plus Infographic
- PrismJS for source-code highlighting
- `@dnd-kit/react` and `@dnd-kit/dom` for drag and drop
- Python 3.10+ for the component package; `docs/pyproject.toml` owns FastAPI, Babel, and server dependencies and requires Python 3.13+
- pnpm for JavaScript dependencies and uv for Python environments/builds
- Tailwind CSS 4 for docs utility styles

## Project Structure

```text
src/components/core/          public synchronous wrappers used by docgen
src/components/extensions/    public extension wrappers
src/components/fragments/     lazy runtime implementations and internal UI
src/components/fragments/async grouped lazy re-exports
src/props/                    public TypeScript prop contracts and doc comments
src/utils/                    Dash adapters and shared runtime utilities
src/index.ts                  public JavaScript component exports
dash_antd_components/         generated Python components and built JS/CSS
dash_prop_typing.py           custom Python typing overrides consumed by generation
scripts/                      component metadata, semantic DOM, and icon generation
tests/                        component contract tests
webpack.config.js             UMD build, lazy chunks, shared cache groups
docs/                       FastAPI documentation app and Vercel root, demos, translations, and browser tests
../dash-splash-plugin/       Separate startup plugin repository; docs installs its PyPI release
```

## Code Navigation

- Prefer CodeGraph for symbols, callers, callees, impact, and module surveys. Trust its AST results; use text search for literal strings, generated files, and configs.
- The CodeGraph index lags file writes. For any file you have edited in this session, verify symbols with text search (`rg`/`grep`) or re-read the file instead of trusting CodeGraph results until a build has completed after the edit.
- Use Context7 for current third-party library documentation when available. For installed-version behavior, local package types/source are authoritative.
- Reach for `rg` first for literal searches; this environment may not provide it, so `grep` is an acceptable fallback.

## Dash Component Conversion Workflow

The local `plotly-dash-component-converter` skill is the baseline. Apply this sequence:

1. Inspect a similar wrapper, its public prop interface, export wiring, generated Python class, tests, and async chunk registration.
2. Define the Python-facing API before copying React props. Expose only meaningful, serializable behavior.
3. Put public docgen-facing wrappers under `src/components/core/**` or `src/components/extensions/**`; keep them synchronous.
4. Put heavy runtime code behind `React.lazy` in `src/components/fragments/**` with a stable `webpackChunkName`.
5. Define public props under `src/props/**` with concise doc comments. Export the component from `src/index.ts` and its prop interface from the appropriate props index.
6. Convert callback functions and browser events into JSON-safe Dash output props through `setProps`.
7. Add custom Python types in `dash_prop_typing.py` only when generated docgen types are inaccurate or insufficient.
8. Add serialization/metadata tests plus a browser test for rendering and callback-facing behavior.
9. Run backend generation after public prop/export changes, then the JavaScript build and focused tests.

## Dash Boundary Rules

- `resolveProp` preserves unchanged JSON object/array references. Adapters that write to a resolved configuration must copy that configuration first; Chart/Sheet clone engine inputs at the runtime boundary. Function wrappers look up the current registry at invocation so memoized adapters support late registration and replacement.
- Use `useDashEventPublisher().emitLazy` for optional expensive event normalization. Factories run only for accepted events; returning `undefined` suppresses an invalid event. Controlled selection/sort/filter state remains independent of event subscriptions.
- Fragment publishes changed fields only. Visualization default themes are memoized by token/configuration. Additional locale resources are grouped by language (`async-locale-fr`, etc.); keep generated lazy resource discovery aligned with emitted chunks.
- Public props cross a JSON boundary. Allow strings, numbers, booleans, null, arrays, plain objects, and intentional Dash component slots.
- Never emit React events, DOM nodes, class instances, Date, Map, Set, functions, or cyclic values through `setProps`.
- Normalize events into stable records with a name/type, JSON-safe detail, and timestamp. Use `useDashEventPublisher` for Chart/Sheet event streams.
- Keep interactive state controlled where Dash callbacks need it. Publish changed values at the interaction point.
- Function-as-prop support must use named references resolved from `window.dashAntdFunctions`; functions must fail defensively rather than crash the page when a namespace is missing.
- Use `renderDashSlot`/existing slot helpers for component-valued props. Do not pass serialized Dash descriptors directly to third-party React APIs.
- Use `getLoadingState(loading_state)` and `data-dash-is-loading`; do not invent component-local loading props unless the upstream component has distinct product behavior.
- Use project persistence helpers and `dashPersistence` for persistent controlled values.
- Preserve `data-*`, `aria-*`, `id`, `className`, `style`, `role`, `dir`, `lang`, and `tabIndex` where the wrapper owns a DOM root.

## Generated Files

- `pnpm run build:backends` generates `build/semantic-dom.json` for Python typing and `docs/src/resources/generated/semantic-dom.json` for docs, then runs `dash-generate-components` and generates icons. Neither published distribution includes Semantic DOM data.
- The generator does not reliably remove stale Python component files. When a public component is intentionally deleted, remove its generated `.py` file explicitly and verify `_imports_.py`/`__init__.py` no longer export it.
- Do not hand-edit generated component classes for durable behavior. Fix TypeScript props or `dash_prop_typing.py`, then regenerate.
- `dash_antd_components/package-info.json`, metadata, Python imports, and async `_js_dist` registrations are generated outputs and must match the built chunks.
- `docs/src/resources/generated/api.json`, locale catalogs, bundled docs CSS/JS, and subset fonts are generated in the docs project. Regenerate deliberately and avoid unrelated churn.

## Async Chunk Rules

- Public wrappers stay synchronous; runtime implementations may be lazy.
- Every emitted `async-*.js` must appear in generated Dash resources with `async: "lazy"` and be included in package data.
- `visualizationCommon` in `webpack.config.js` is intentionally based on modules shared by two or more visualization chunks, not a package allowlist.
- `Sheet`, `SheetExport`, and `SheetSwitcher` share the `async-sheet` chunk; keep their public wrappers synchronous and register only the merged chunk.
- `highlightShared` owns prism-react-renderer, `src/utils/highlight.tsx`, and the DAC Highlight CSS shared by Markdown and Highlight.
- Register language grammars and aliases only in `src/utils/highlight.tsx`; avoid imports that duplicate grammar modules across chunks.
- Keep chunk budget assertions in `tests/test_component_contracts.py` aligned with measured production output, but do not raise budgets to hide accidental duplication.

## Visualization Conventions

- Reuse `useDeepCompareSignal`, `useResizeObserver`, `browserDownload`, and `visualizationTheme` utilities.
- Theme defaults must derive from the nearest Ant Design ConfigProvider token, not DOM classes or `prefers-color-scheme`.
- User-supplied explicit visualization themes override defaults. Sheet `themeCfg.name="default"` uses the ConfigProvider token-derived theme, including in dark mode; other named S2 themes keep their presets.
- Resize observers must be cleaned up and animation-frame work canceled on unmount.
- Export controls must keep the current Dash route and revoke temporary object URLs.
- Chart/Sheet options may contain named function references but the Python-visible payload remains JSON-safe.
- Offline Chart tooling uses `dash_antd_components/prompts/chart.py` and `validators/chart.py`. Docs Chart/Infographic examples read local prerecorded results through ordinary Dash callbacks; no generation HTTP APIs are exposed. Do not restore the former `g2` module or generation route aliases.

## Documentation Conventions

- Component prose lives in `docs/src/resources/markdown/<category>/<component>.md`.
- Executable demos live in the docs project's `docs/src/layouts/**`; callbacks live in its `docs/src/callbacks/**`.
- Use `dac.Markdown` for prose/streaming Markdown and `dac.Highlight` for source code and “view code” modals.
- Keep Chinese and English messages synchronized through Babel catalogs.
- API tables are generated from component metadata and Python typing. Fix source metadata rather than patching table output.
- After docs changes run translation update/compile/check and docgen checks.

## Validation Commands

Run the narrowest command first, then broaden:

```bash
pnpm prettier --write <changed-ts-files>
pnpm run build:js
pnpm run build:backends
uv run --package dash-ant-design --group dev pytest -q
pnpm run lint
pnpm run build

# From the repository root after component generation:
uv sync --python 3.13 --package dash-ant-design-docs
uv run --package dash-ant-design-docs --group dev poe -C docs build
uv run --package dash-ant-design-docs --group dev poe -C docs check
uv run --package dash-ant-design-docs --group dev poe -C docs typecheck
```

For UI behavior, run the relevant `dash_duo` test and confirm browser logs are empty. For release work also run `uv build --no-sources` and inspect the wheel/sdist contents.

## Known Follow-ups

- Finish browser verification of Highlight; static contracts and Python exports are current.
- Validate SheetSwitcher drag reorder within a group, across allowed groups, into an empty group, reset, and submit.
- Measure production visualization chunks after each dependency update; the common chunk should reduce total transfer for users opening multiple visualization pages without loading visualization code on unrelated pages.
- Audit README examples periodically when public component APIs change.
- Keep full pyright clean after docs generation; correct public prop types or `dash_prop_typing.py` rather than suppressing errors.
