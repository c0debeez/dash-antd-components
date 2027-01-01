# Change Log for Dash Ant Design

## Unreleased

### Added

- Table and Tree accept optional `eventData` flags. Set Table's `selectedRows` or `currentDataSource`, or Tree's `selectedNodes` or `checkedNodes`, to `false` to omit those updates. Keys still update. Existing callbacks retain full events by default.
- Table columns support `renderType` values `badge` and `tag` with a `valueEnum` mapping, and `actions` with a list of keyed buttons. `rowAction` reports the action, row key and timestamp. Validate actions and row access on the server.

### Performance

- Defer Table source-path indexing until needed, reuse normalized Tree nodes across selection changes and reduce repeated component prop filtering.

### Fixed

- Nesting `Upload` inside `ImgCrop` now works with Dash development prop checks enabled and preserves named `beforeUpload` callbacks after cropping.

## 0.3.0

### Breaking Changes

- Replace `Transition` with `Motion` for visibility and collapse, `MotionGroup` for keyed lists, and `ViewTransition` for synchronous snapshot updates. Use `animation` instead of `effect`, `keepMounted=False` instead of `unmountOnExit=True`, and `appear=False` to skip the initial animation.
- Require Dash 4.5+. Importing DAC selects React and ReactDOM 19.2.4 process-wide, overriding any earlier `REACT_VERSION` selection.
- Use the modern JSX transform and React 19 ref handling. Replace legacy persistence defaults with Dash's `dashPersistence`.

## 0.2.0

### Changed

- Upgrade Ant Design to `6.7.5` for Table filtering and selection fixes, Upload and Form fixes, and improved accessibility and large-list performance.
- Include Cascader `clear` and InputNumber `action` in the generated Python types for `classNames` and `styles`.

### Breaking Changes

- Rename `options["theme"]["dacDark"]` to `options["theme"]["dark"]` in Chart. The old key no longer overrides dark-mode colors.
- Replace `DirectoryTree(...)` with `Tree(directory=True, ...)`. Use `expandAction` to control directory expansion.
- Replace `UploadDragger(...)` with `Upload(..., drag=True)`. The `directory` option still controls folder uploads.
- Replace `TreeSelectNode` children with `TreeSelect(treeData=[...])`. Use nested `children` lists and unique node values.
- Replace `RadioButton` children with `RadioGroup(optionType="button", options=[{"label": "A", "value": "a"}])`.
- Replace `FormList` render functions with `FormItem` rows, stable pattern IDs, and Dash `Patch` callbacks. Validate list-level rules in callbacks and display errors via `FormErrorList`.
- Remove `HappyProvider` and its animation dependency. Use the default click feedback or customize `ConfigProvider.wave`.

## 0.1.8

### Added

- Add `JsonViewer` for read-only JSON inspection with collapsible code, path highlights, virtual scrolling and copy actions.
- Support `highlightItems`, `copyIndent` and `maxHeight` in `JsonTree` with the same semantics as `JsonViewer`.
- Select a Chart palette by name in `options["theme"]`: `default`, `academy`, `lagoon`, `amber`, `mint`, `coral` or `iris`. All seven adapt to the nearest ConfigProvider's light or dark mode.

### Changed

- Split Chart components and Infographic designs into separate lazy chunks to keep each JavaScript file below 200 KiB gzipped.

## 0.1.7 - 2026-12-17

### Added

- Trigger Chart and Infographic downloads from Dash callbacks with `exportRequest`, independently of the built-in export button.
- Add `JsonTree` to browse, search, copy and edit JSON with controlled expansion, array grouping and virtual scrolling.
- Add `Marquee` for continuous scrolling, responsive spacing and direction, masked edges, tilted planes and circular layouts.

### Changed

- Reuse the Chart instance when changing tooltip bounds, responsive sizing or export button visibility.
- Share tree, select and virtual list dependencies across lazy components.
- **Breaking:** Remove `SheetSwitcher` and `SheetExport`. Compose field controls with `DragDropProvider`, `Draggable`, `Droppable` and `CheckboxGroup`, update `Sheet.dataCfg` with a Dash `Patch`, and export application data with `dcc.Download`.

- Use the lightweight SVG engine for Lottie animations.

- **Breaking:** Replace `LoadingBar` with `NavigationProgress`. Use percentages (0-100) for `progress` and `trickleRate`, `initialProgress` instead of `minimum`, `size` instead of `height`, and `stepInterval` instead of `trickleSpeed`. Control individual instances with `command` or render inline with `withinPortal=False`.

- **Breaking:** Replace `VideoPlayer` with `Video`. Compose video controls, captions, overlays, posters and loading indicators with 14 child components.
- Add video source fallback, background playback, focused keyboard shortcuts, fullscreen and picture-in-picture state.

- **Breaking:** Replace `AudioPlayer` with `Audio`. Existing playback props, commands and event subscriptions carry over.
- Compose custom layouts with audio controls, track details and playlists. Customize the player with `variant`, `size`, `styles` and `classNames`.
- Use native audio playback with optional automatic advance, repeat, shuffle and system media controls.
- Replace Video.js with native video playback and lazy-loaded hls.js. Recognize HLS MIME types and retry native HLS failures with hls.js before switching sources.
- Give Audio and Video matching circular play buttons, Tabler icons and responsive control groups. The player accent colors both playback and seek controls.
- Load waveforms and spectra on demand. Support per-track peak URLs and cache reduced waveforms. Fall back to the timeline for files over 32 MiB or the default 10-minute decode limit.

### Removed

- **Breaking:** Remove Lottie's `renderer` prop and support for Canvas, HTML, expressions and advanced effects. Omit `renderer` and use SVG-compatible JSON with expressions baked into keyframes.

- **Breaking:** Remove `Mermaid` and the `Markdown.mermaid` option. `Markdown` and `Highlight` still highlight Mermaid source without loading a diagram renderer.

## 0.1.6

Built with Ant Design `6.7.4`.

### Added
- Add the `Shortcut`, `MediaQuery`, `SizeObserver`, `ViewObserver`, `ScrollArea`, and `Command` utilities.
- Open a `Dropdown` at a text selection with `trigger=["selection"]` and read the selected text in Dash.
- `TextAreaInput` supports configurable submit shortcuts, selection tracking, and caret insertion and focus commands.
- `ScrollArea` can scroll to an edge or child and preserve the visible content when prepending history. Automatic following honors `bottomThreshold`.
- `Sider` supports pointer and keyboard resizing with `resizable`, and can persist the committed width.
- `Table` supports declarative local sorting, column visibility, and tooltips for clipped cell content.
- `Chart` can constrain built-in tooltips with `tooltipBoundary`.
- `Tabs` supports per-tab context menus and optional middle-click removal requests.
- Set `SocketIO.emit.commandId` to correlate concurrent acknowledgements and errors. Untagged commands retain latest-only acknowledgement handling.
- Both players support Dash persistence for volume, mute and playback speed. Set `persistence=True` to opt in.
- `AudioPlayer` and `VideoPlayer` accept a single `src` and synchronize `playing`, `muted`, `volume`, and `playbackRate` with Dash. Read `duration` and `ended` directly, and subscribe to `timeupdate` for `currentTime`.
- `AudioPlayer` supports binding `trackId` and hiding the built-in controls and playlist independently.
- `GridLayout` supports draggable and resizable panels, responsive layouts, and Dash persistence.
- `Mermaid` renders diagrams on demand, follows the ConfigProvider theme, and falls back to highlighted source on rendering errors.
- `Markdown` renders closed Mermaid fences using the same viewer. Incomplete fences, invalid diagrams and `mermaid=False` show highlighted source. `Highlight` supports `language="mermaid"` for source only.

### Changed
- `EventSource.streamData` retains the latest 1,048,576 UTF-16 code units by default. Set `streamDataMaxLength=0` for unlimited retention.
- `ConfigProvider.popupMatchSelectWidth` accepts a numeric popup width in pixels as well as a boolean.
- `LoadingBar` now renders per-instance indicators instead of sharing NProgress. Use `[data-dac-loading-bar]` instead of `#nprogress` for custom selectors. Custom templates are sanitized.
- `SocketIO` defaults to a 10-second acknowledgement timeout and reports an error for commands sent while manually disconnected. Automatic reconnects still buffer messages.
- `VideoPlayer` uses `src`, optional `sourceType`, and optional `sourceKey` instead of the `source` dictionary. HLS playlists with a `.m3u8` path are detected automatically; use `sourceType="hls"` for extensionless URLs.

- `PasswordInput` no longer accepts Dash persistence options. Remove them from existing layouts and clear any previously persisted passwords from browser storage.
- Subscribe to `afterchangesize` in `Chart.events` to receive `viewState` updates. Size updates honor the event subscription's throttle and debounce settings.

### Removed
- MPEG-DASH playback and its bundled engine. Use a browser-playable file or HLS playlist instead.

### Fixed
- Keep the `Sider` resize indicator thin and its drag guide visible above headers and outside clipped containers.
- `LoadingBar` ignores unrelated sibling callbacks and invalid selectors. With `removeOnUnmount=False`, the bar fades out before removal.
- `SocketIO` excludes server acknowledgement callbacks from message data.
- `EventSource` caps server retry hints at `reconnectMaxDelay`.
- `CountDown` respects an empty `completedContent` string.
- `EventSource` respects an explicit close across URL and request configuration changes.
- `CountDown` synchronizes callback values after a controlled date change. `Fragment` honors `refreshOnChange=False` after the first breakpoint snapshot.
- `Sheet` waits for visible dimensions and serializes rendering. `SheetSwitcher` refreshes open drafts when fields change.
- `Infographic` allows CSS height overrides. `GridLayout` can measure its initial width without ResizeObserver.
- `Chart` and `Sheet` discard pending events on instance replacement. Media players report interrupted play commands when sources change.
- `Lottie` preserves readiness on equivalent JSON updates. `CountUp` releases its scroll observer and `Highlight` cancels stale clipboard fallback work.
- `VideoPlayer` waits for HLS metadata before starting playback or seeking, including when preloading is disabled.
- Date, time and cascader controls now honor `debounce`. Cascader commits `selectedOptions` together with its value.
- `SheetSwitcher` keeps measures separate from dimensions and respects `allowExchangeHeader=False` when dragging fields.
- Text inputs publish the latest draft with Enter and blur counts without requiring initial counters. External value changes cancel delayed writes.
- Switching `GridLayout` to fixed mode clears the responsive breakpoint and active layout snapshot.
- Players subscribed to `timeupdate` synchronize playback position on pause, seek completion and playback end even when progress events are rate-limited.
- Switching media cancels pending progress events. Toggling player controls preserves playback position.
- Changing `SocketIO.events` no longer reconnects the socket. Repeated connect commands and delayed acknowledgements no longer overwrite newer state.
- `SocketIO` restores its connection ID and status if Dash refreshes the layout without remounting the socket.
- Clearing optional media, chart and grid configuration with `None` now falls back to defaults.
- Media commands no longer wait indefinitely for metadata with `preload="none"`. Seeking starts loading when needed.
- [`097abe6`](https://github.com/c0debeez/dash-antd-components/commit/097abe6) Responsive charts wait for a visible container before rendering and resize when a tab, drawer, modal, or sidebar changes the available space.
- `Chart` respects CSS height utilities, retries rendering after a subsequent size change, and preserves incremental data updates when options use named browser functions.
- `Chart` no longer writes an already-empty selection on options updates. Element selections retain distinct points with identical data.
- `Chart` rasterizes the rendered scene at the requested export scale, waits for rendering to finish, and fills transparent JPEG backgrounds with white.

## 0.1.5 - 2026-12-08

### Added
- `Form.validateOnly` reports silent validation through `valid` without showing field errors.
- `Tabs.n_edit` counts add and remove actions, including consecutive identical actions. Read `editAction` and `editedKey` alongside it.
- `Tree` and `DirectoryTree` support scrolling to a visible node with `scrollTo`.
- `Tooltip.forceAlign` requests realignment after its trigger moves. `Transfer.listRender` supports custom list bodies, and `StatisticTimer.onChange` accepts a named browser function.
- `DatePicker` supports displaying Buddhist Era years with Day.js format tokens.

### Changed
- `Popconfirm` closes on confirmation regardless of `okButtonProps.loading`. Set `closeOnConfirm=False` to keep it open until an asynchronous Dash callback closes it.

### Fixed
- `Form.fields` updates bound controls in place so displayed values match submitted values. Silent validation no longer reports superseded results as failures or submits values edited during an in-flight validation.
- `Tree` and `DirectoryTree` no longer request asynchronous data when `loadData=False`.
- `Menu.popupRender` receives both upstream arguments, so custom popup renderers can render submenu items.
- `Anchor` skips its additional hash realignment when the click's default action is prevented.

## [0.1.4] - 2026-12-02

### Fixed
- [`67efb59`](https://github.com/c0debeez/dash-antd-components/commit/67efb59) Python type checkers now accept `margin`, `padding`, and their per-side variants in `Chart.options`, including `"auto"` for padding.
- [`e9707d3`](https://github.com/c0debeez/dash-antd-components/commit/e9707d3) Fix a Dash renderer error (`node.map is not a function`) when rendering `Image` with preview settings.
- [`0116c1d`](https://github.com/c0debeez/dash-antd-components/commit/0116c1d) Preserve Ant Design's default folder and file icons in `DirectoryTree` when no custom icon is supplied.
- [`70fcf79`](https://github.com/c0debeez/dash-antd-components/commit/70fcf79) Use schema-valid Webpack aliases for the JSX runtimes so IDEs no longer flag the resolve configuration.

[0.1.4]: https://github.com/c0debeez/dash-antd-components/compare/v0.1.3...v0.1.4
