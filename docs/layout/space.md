---
key: space
title: Space 间距
category: layout
order: 60
icon: AppstoreOutlined
components: [Space, SpaceCompact, SpaceAddon]
---

<!-- demo:space-base -->

<!-- demo:space-vertical -->

<!-- demo:space-size -->

<!-- demo:space-align -->

<!-- demo:space-wrap -->

<!-- demo:space-separator -->

<!-- demo:space-compact -->

<!-- demo:space-compact-buttons -->

<!-- demo:space-compact-vertical -->

<!-- demo:space-style-class -->

## API

<!-- api:Space,SpaceCompact,SpaceAddon -->

<!-- locale:zh-cn -->
## Dash 适配

- `Space.children` 和 `SpaceCompact.children` 接受 Dash 组件列表；`SpaceAddon` 用于在紧凑组合中声明附加内容。
- `Space.size` 支持预设值、数值或 `[水平间距, 垂直间距]`；Python 中可使用 list 或 tuple。
- 推荐使用 `orientation` 替代已弃用的 `direction`；`vertical` 是布尔快捷方式，`orientation` 优先。
- 推荐使用 `separator` 替代已弃用的 `split`，两者都支持文本或 Dash 组件。
- `Space.classNames` 和 `styles` 支持 `root`、`item`、`separator` 语义结构，也支持 `FunctionReference`。
- `SpaceCompact` 只负责组合样式，不会自动同步子组件值；输入控件仍通过各自属性参与 Dash 回调。
<!-- /locale -->

<!-- locale:en-us -->
## Dash adaptation

- `Space.children` and `SpaceCompact.children` accept lists of Dash components; use `SpaceAddon` to declare addon content in a compact group.
- `Space.size` accepts a preset, a number, or `[horizontal, vertical]`; Python lists and tuples are both accepted.
- Prefer `orientation` over the deprecated `direction`; `vertical` is a boolean shortcut and `orientation` takes precedence.
- Prefer `separator` over the deprecated `split`; both accept text or Dash components.
- `Space.classNames` and `styles` support the `root`, `item`, and `separator` semantic elements or a `FunctionReference`.
- `SpaceCompact` only provides connected styling and does not synchronize child values; input controls still participate in Dash callbacks through their own properties.
<!-- /locale -->
