---
key: flex
title: Flex 弹性布局
category: layout
order: 20
icon: AppstoreOutlined
components: [Flex]
---

<!-- locale:zh-cn -->
Flex 用于基于 CSS Flexbox 对块级元素进行水平或垂直布局。

## 何时使用

- 适合设置元素之间的间距，以及各种水平、垂直对齐方式。
- 需要控制主轴方向、换行、对齐或伸缩比例时使用。
- Flex 不会为每个子元素增加包裹节点；仅需为内联元素提供等距排列时可使用 Space。
<!-- /locale -->

<!-- locale:en-us -->
Flex lays out block-level elements horizontally or vertically with CSS Flexbox.

## When to use

- Use it to set spacing and horizontal or vertical alignment between elements.
- Use it when the layout needs control over direction, wrapping, alignment, or flex ratios.
- Flex does not add a wrapper around every child; use Space for simple, evenly spaced inline elements.
<!-- /locale -->

<!-- demo:flex-basic -->

<!-- demo:flex-align -->

<!-- demo:flex-gap -->

<!-- demo:flex-wrap -->

<!-- demo:flex-combination -->

## API

<!-- api:Flex -->

<!-- locale:zh-cn -->
## Dash 适配

- 布局元素直接通过 `children` 传入，可使用任意 Dash 组件。
- `component` 是根节点 HTML 标签名称，例如 `"div"`、`"section"`，不是 React 组件或函数。
- `gap` 支持数值、CSS 长度字符串以及 `small`、`middle`、`large` 预设值。
- `justify`、`align` 和 `flex` 对应 CSS 属性值，使用 JSON 可序列化的字符串或数值。
- `vertical` 是布尔快捷方式；同时设置时以 `orientation` 为准。
<!-- /locale -->

<!-- locale:en-us -->
## Dash adaptation

- Layout items are passed directly through `children` and may be any Dash components.
- `component` is an HTML tag name such as `"div"` or `"section"`, not a React component or function.
- `gap` accepts a number, a CSS length string, or the `small`, `middle`, and `large` presets.
- `justify`, `align`, and `flex` map to CSS property values and use JSON-serializable strings or numbers.
- `vertical` is a boolean shortcut; `orientation` takes precedence when both are set.
<!-- /locale -->
