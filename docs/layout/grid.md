---
key: grid
title: Grid 栅格
category: layout
order: 30
icon: AppstoreOutlined
components: [Row, Col, GridBreakpoint]
---

<!-- demo:grid-basic -->

<!-- demo:grid-gutter -->

<!-- demo:grid-offset -->

<!-- demo:grid-sort -->

<!-- demo:grid-flex -->

<!-- demo:grid-flex-align -->

<!-- demo:grid-flex-order -->

<!-- demo:grid-flex-stretch -->

<!-- demo:grid-responsive -->

<!-- demo:grid-responsive-flex -->

<!-- demo:grid-responsive-more -->

<!-- demo:grid-playground -->

<!-- demo:grid-use-breakpoint -->

## API

<!-- api:Row,Col,GridBreakpoint -->

<!-- locale:zh-cn -->
## Dash 适配

- `Row.children` 通常传入 `Col`，`Col.children` 可传任意 Dash 组件。
- `Row.gutter` 支持单值、响应式对象，或 `[水平间距, 垂直间距]`；数组在 Python 中可使用 list 或 tuple。
- `Row.align` 和 `Row.justify` 支持单值或响应式对象。
- `Col.xs` 至 `Col.xxxl` 可传栅格数，也可传 `ColSize` 字典。
- `GridBreakpoint` 不渲染可见内容，通过 `screens`、`activeBreakpoints` 和 `n_changes` 向 Dash 回调暴露当前断点状态。
- 响应式对象使用 `xs`、`sm`、`md`、`lg`、`xl`、`xxl`、`xxxl` 键；Col 配置字典支持 `flex`、`span`、`order`、`offset`、`push` 和 `pull`。
<!-- /locale -->

<!-- locale:en-us -->
## Dash adaptation

- `Row.children` normally contains `Col` components, while `Col.children` accepts any Dash component.
- `Row.gutter` accepts one value, a responsive object, or `[horizontal, vertical]`; Python lists and tuples are both accepted for the pair.
- `Row.align` and `Row.justify` accept either one value or a responsive object.
- `Col.xs` through `Col.xxxl` accept a grid span or a `ColSize` dictionary.
- `GridBreakpoint` renders no visible content. It exposes the current responsive state to Dash callbacks through `screens`, `activeBreakpoints`, and `n_changes`.
- Responsive objects use the `xs`, `sm`, `md`, `lg`, `xl`, `xxl`, and `xxxl` keys; Col configuration dictionaries support `flex`, `span`, `order`, `offset`, `push`, and `pull`.
<!-- /locale -->
