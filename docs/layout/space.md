---
key: space
title: Space 间距
category: layout
order: 60
icon: AppstoreOutlined
components: [Space, CompactSpace, AddonSpace]
---

<!-- locale:zh-cn -->
Space 为一组组件提供统一间距，避免相邻元素紧贴。

## 何时使用

- 适合设置内联元素之间的水平或垂直间距。
- 需要简单地排列多个子元素并设置对齐方式时。
- 表单组件需要紧凑连接并合并边框时使用 `CompactSpace`。
- 需要更灵活的块级布局、换行和伸缩控制时使用 Flex。
<!-- /locale -->

<!-- locale:en-us -->
Space applies consistent spacing to a group of components so adjacent elements do not cling together.

## When to use

- Use it for horizontal or vertical spacing between inline elements.
- Use it for simple arrangements of multiple children with a shared alignment.
- Use `CompactSpace` when form controls need connected borders and compact spacing.
- Use Flex when block-level layout needs more control over wrapping and flex behavior.
<!-- /locale -->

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

<!-- api:Space,CompactSpace,AddonSpace -->

<!-- locale:zh-cn -->
## Dash 适配

- Ant Design 的 `Space.Compact` 和 `Space.Addon` 在 Dash 中分别导出为 `dac.CompactSpace` 和 `dac.AddonSpace`。
- `Space.children` 和 `CompactSpace.children` 接受 Dash 组件列表；`AddonSpace` 用于在紧凑组合中声明附加内容。
- `Space.size` 支持预设值、数值或 `[水平间距, 垂直间距]`；Python 中可使用 list 或 tuple。
- 推荐使用 `orientation` 替代已弃用的 `direction`；`vertical` 是布尔快捷方式，`orientation` 优先。
- 推荐使用 `separator` 替代已弃用的 `split`，两者都支持文本或 Dash 组件。
- `Space.classNames` 和 `styles` 支持 `root`、`item`、`separator` 语义结构，也支持 `FunctionReference`。
- `CompactSpace` 只负责组合样式，不会自动同步子组件值；输入控件仍通过各自属性参与 Dash 回调。
<!-- /locale -->

<!-- locale:en-us -->
## Dash adaptation

- Ant Design's `Space.Compact` and `Space.Addon` are exported as `dac.CompactSpace` and `dac.AddonSpace` in Dash.
- `Space.children` and `CompactSpace.children` accept lists of Dash components; use `AddonSpace` to declare addon content in a compact group.
- `Space.size` accepts a preset, a number, or `[horizontal, vertical]`; Python lists and tuples are both accepted.
- Prefer `orientation` over the deprecated `direction`; `vertical` is a boolean shortcut and `orientation` takes precedence.
- Prefer `separator` over the deprecated `split`; both accept text or Dash components.
- `Space.classNames` and `styles` support the `root`, `item`, and `separator` semantic elements or a `FunctionReference`.
- `CompactSpace` only provides connected styling and does not synchronize child values; input controls still participate in Dash callbacks through their own properties.
<!-- /locale -->
