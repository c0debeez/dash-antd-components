---
key: float-button
title: FloatButton 悬浮按钮
category: general
order: 20
icon: RadiusSettingOutlined
components: [FloatButton, FloatButtonGroup, BackTop]
---

<!-- locale:zh-cn -->
悬浮按钮固定在页面上方，用于提供始终可访问的全局操作。

## 何时使用

- 用于网站或应用中的全局功能。
- 用于用户浏览到任意位置时都需要保持可见的操作。
- 多个相关操作可以使用 `FloatButtonGroup` 收纳；返回页面顶部使用 `BackTop`。
<!-- /locale -->

<!-- locale:en-us -->
Float buttons stay above page content and provide globally available actions.

## When to use

- Use them for global functionality in a site or application.
- Use them for actions that must remain visible wherever the user browses.
- Group related actions with `FloatButtonGroup`, and use `BackTop` to return to the top of a page.
<!-- /locale -->

<!-- demo:float-button-basic -->

<!-- demo:float-button-type -->

<!-- demo:float-button-shape -->

<!-- demo:float-button-content -->

<!-- demo:float-button-tooltip -->

<!-- demo:float-button-group -->

<!-- demo:float-button-group-menu -->

<!-- demo:float-button-controlled -->

<!-- demo:float-button-placement -->

<!-- demo:float-button-badge -->

<!-- demo:float-button-back-top -->

<!-- demo:float-button-debounce -->

## API

<!-- api:FloatButton,FloatButtonGroup,BackTop -->

<!-- locale:zh-cn -->
## Dash 适配

- `icon`、`content`、`tooltip` 和 `closeIcon` 支持 Dash 组件。
- `FloatButtonGroup.open` 是可由 Dash 回调读写的受控属性；需要同时设置 `trigger`。
- `FloatButton` 和 `BackTop` 的点击会更新 `n_clicks`，并支持布尔值或毫秒数形式的 `debounce`。
- `BackTop.target` 使用 CSS 选择器指定滚动容器，代替 React 的 DOM 查询函数；默认容器为 `window`。
- `classNames` 与 `styles` 使用 JSON 对象设置语义结构，不能直接传入 React 函数。
- `badge` 使用 JSON 字典配置，支持 `count`、`showZero`、`overflowCount`、`dot`、`color`、`size`、`offset`、`classNames` 和 `styles`，不支持 `status` 等状态类参数。
<!-- /locale -->

<!-- locale:en-us -->
## Dash adaptation

- `icon`, `content`, `tooltip`, and `closeIcon` accept Dash components.
- `FloatButtonGroup.open` is a controlled property that can be read and written by Dash callbacks; set `trigger` with it.
- Clicks on `FloatButton` and `BackTop` update `n_clicks` and support `debounce` as a boolean or millisecond value.
- `BackTop.target` uses a CSS selector for the scroll container instead of a React DOM-query function; the default container is `window`.
- `classNames` and `styles` use JSON objects for semantic elements; raw React functions cannot be passed.
- `badge` uses a JSON dictionary with `count`, `showZero`, `overflowCount`, `dot`, `color`, `size`, `offset`, `classNames`, and `styles`; status-related properties such as `status` are unsupported.
<!-- /locale -->
