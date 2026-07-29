---
key: splitter
title: Splitter 分隔面板
category: layout
order: 70
icon: AppstoreOutlined
components: [Splitter, Panel]
---

<!-- locale:zh-cn -->
Splitter 将容器划分为可调整大小的面板区域。

## 何时使用

- 需要水平或垂直分隔内容区域时。
- 需要通过拖拽自由调整各区域大小时。
- 需要为区域指定最小、最大或受控尺寸时。
<!-- /locale -->

<!-- locale:en-us -->
Splitter divides a container into resizable panel areas.

## When to use

- Use it to separate content areas horizontally or vertically.
- Use it when users need to resize areas freely by dragging.
- Use it when an area needs minimum, maximum, or controlled dimensions.
<!-- /locale -->

<!-- demo:splitter-basic -->

<!-- demo:splitter-control -->

<!-- demo:splitter-vertical -->

<!-- demo:splitter-collapsible -->

<!-- demo:splitter-collapsible-icon -->

<!-- demo:splitter-multiple -->

<!-- demo:splitter-group -->

<!-- demo:splitter-lazy -->

<!-- demo:splitter-customize -->

<!-- demo:splitter-style-class -->

<!-- demo:splitter-reset -->

<!-- demo:splitter-events -->

## API

<!-- api:Splitter,Panel -->

<!-- locale:zh-cn -->
## Dash 适配

- `Splitter.children` 仅支持 `Panel` 组件；每个 `Panel.children` 可包含任意 Dash 组件。
- `sizes` 是受控面板尺寸列表，拖拽结束或折叠后会更新，可作为 Dash 回调输入和输出。
- 折叠会更新 `collapsed` 和 `n_collapses`；拖拽更新 `n_resizes`；双击拖拽条更新 `draggerDoubleClickIndex` 和 `n_dragger_double_clicks`。
- `draggerIcon`、`collapsible.icon.start` 和 `collapsible.icon.end` 支持 Dash 组件。
- `classNames` 与 `styles` 支持 `root`、`panel`、`dragger` 语义结构，也支持 `FunctionReference`；`dragger` 可进一步区分 `default` 和 `active`。
- 推荐使用 `orientation` 替代 `layout`，使用 `collapsible.icon` 替代 `collapsibleIcon`。
- `Splitter.collapsible` 字典支持 `motion` 及 `icon.start`、`icon.end`；`Panel.collapsible` 字典支持 `start`、`end`、`showCollapsibleIcon`。
<!-- /locale -->

<!-- locale:en-us -->
## Dash adaptation

- `Splitter.children` accepts only `Panel` components; each `Panel.children` may contain any Dash component.
- `sizes` is the controlled panel-size list. It updates after resizing or collapsing and can be both a Dash callback input and output.
- Collapsing updates `collapsed` and `n_collapses`; resizing updates `n_resizes`; double-clicking a drag bar updates `draggerDoubleClickIndex` and `n_dragger_double_clicks`.
- `draggerIcon`, `collapsible.icon.start`, and `collapsible.icon.end` accept Dash components.
- `classNames` and `styles` support the `root`, `panel`, and `dragger` semantic elements or a `FunctionReference`; `dragger` can further distinguish `default` and `active`.
- Prefer `orientation` over `layout`, and `collapsible.icon` over `collapsibleIcon`.
- The `Splitter.collapsible` dictionary supports `motion` plus `icon.start` and `icon.end`; the `Panel.collapsible` dictionary supports `start`, `end`, and `showCollapsibleIcon`.
<!-- /locale -->
