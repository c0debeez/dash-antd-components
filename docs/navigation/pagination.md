---
key: pagination
title: Pagination 分页
category: navigation
order: 50
icon: AppstoreOutlined
components: [Pagination]
---

<!-- locale:zh-cn -->
采用分页的形式分隔长列表，每次只加载一个页面。

## 何时使用

- 当加载或渲染所有数据需要较长时间时。
- 当需要通过页码浏览数据时。
<!-- /locale -->

<!-- locale:en-us -->
A long list can be divided into several pages, with one page loaded at a time.

## When to use

- When loading or rendering all data would take a long time.
- When users need to browse data by navigating through pages.
<!-- /locale -->

<!-- demo:pagination-basic -->

<!-- demo:pagination-align -->

<!-- demo:pagination-more -->

<!-- demo:pagination-changer -->

<!-- demo:pagination-jumper -->

<!-- demo:pagination-size -->

<!-- demo:pagination-simple -->

<!-- demo:pagination-controlled -->

<!-- demo:pagination-total -->

<!-- demo:pagination-all -->

<!-- demo:pagination-item-render -->

<!-- demo:pagination-style-class -->

<!-- demo:pagination-dash-state -->

<h2 id="api">API</h2>

<h3 id="pagination-props">Pagination Props</h3>

<!-- api:Pagination -->

<!-- locale:zh-cn -->
### Dash 适配

- Dash 中导出的组件为 `dac.Pagination`。
- `current` 和 `pageSize` 是可读写的受控属性。用户切换页码或每页条目数后，组件会直接更新这两个属性，可作为 Dash 回调的输入或输出。
- 页码或每页条目数变化会更新 `n_changes`；每页条目数变化还会更新 `n_page_size_changes`。
- `defaultCurrent` 与 `defaultPageSize` 仅设置初始状态。需要由 Dash 回调持续控制状态时，请使用 `current` 与 `pageSize`。
- `itemRender`、`showTotal`、`classNames` 和 `styles` 支持 `{function, options}` 命名 JavaScript 函数引用。`function` 是 `window.dashAntdFunctions` 下的安全路径，`options` 必须可由 JSON 序列化。
- `showQuickJumper` 可以是布尔值，也可以通过 `{"goButton": ...}` 配置跳转按钮；`goButton` 支持 Dash 组件。
- `showSizeChanger` 可以是布尔值或 Select 属性字典；默认在 `total` 大于 `totalBoundaryShowSizeChanger` 时显示。
- `classNames` 和 `styles` 支持 `root` 与 `item` 两个语义结构。
- `size` 支持 `"small"`、`"medium"` 和 `"large"`，默认值为 `"medium"`。
<!-- /locale -->

<!-- locale:en-us -->
### Dash adaptation

- The exported Dash component is `dac.Pagination`.
- `current` and `pageSize` are readable and writable controlled properties. Changing the page or page size updates them directly, so they can be used as Dash callback inputs or outputs.
- Page or page-size changes update `n_changes`; page-size changes also update `n_page_size_changes`.
- `defaultCurrent` and `defaultPageSize` only set initial state. Use `current` and `pageSize` when Dash callbacks must continuously control the state.
- `itemRender`, `showTotal`, `classNames`, and `styles` accept `{function, options}` named JavaScript function references. `function` is a safe path under `window.dashAntdFunctions`, and `options` must be JSON serializable.
- `showQuickJumper` accepts a boolean or a `{"goButton": ...}` configuration; `goButton` accepts a Dash component.
- `showSizeChanger` accepts a boolean or a dictionary of Select properties. By default, it is shown when `total` exceeds `totalBoundaryShowSizeChanger`.
- `classNames` and `styles` support the `root` and `item` semantic elements.
- `size` accepts `"small"`, `"medium"`, and `"large"` and defaults to `"medium"`.
<!-- /locale -->
