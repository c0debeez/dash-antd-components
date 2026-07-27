---
key: button
title: Button 按钮
category: general
order: 10
icon: ControlOutlined
components: [Button]
---

<!-- demo:button -->

<!-- demo:button-color-variant -->

<!-- demo:button-icon -->

<!-- demo:button-icon-placement -->

<!-- demo:button-size -->

<!-- demo:button-disabled -->

<!-- demo:button-loading -->

<!-- demo:button-multiple -->

<!-- demo:button-ghost -->

<!-- demo:button-danger -->

<!-- demo:button-block -->

<!-- demo:button-gradient -->

<!-- demo:button-wave -->

<!-- demo:button-chinese-space -->

<!-- demo:button-disabled-background -->

<!-- demo:button-semantic -->

<!-- demo:button-debounce -->

<!-- demo:loading -->

<!-- demo:browser-action -->

## API

<!-- api:Button -->

<!-- locale:zh-cn -->
## Dash 适配

- `children`、`icon` 和 `loading.icon` 可传入文本或 Dash 组件。
- React 的点击函数使用 `onClick={"function": "...", "options": ...}` 命名函数引用表示，不能直接传入 JavaScript 函数。
- 点击会更新 `n_clicks`；`debounce=True` 使用 300ms 防抖，也可直接传入毫秒数。
- `classNames` 和 `styles` 可按 `root`、`icon`、`content` 设置，也可使用 `FunctionReference`。
- `loading` 的字典形式支持 `delay` 和 `icon`；函数引用中的 `options` 必须可由 JSON 序列化。
<!-- /locale -->

<!-- locale:en-us -->
## Dash adaptation

- `children`, `icon`, and `loading.icon` accept text or Dash components.
- React click handlers are represented by `onClick={"function": "...", "options": ...}` named function references; raw JavaScript functions cannot be passed directly.
- Clicks update `n_clicks`. Set `debounce=True` for the default 300ms delay, or provide a delay in milliseconds.
- `classNames` and `styles` support the `root`, `icon`, and `content` semantic elements or a `FunctionReference`.
- The dictionary form of `loading` supports `delay` and `icon`; function-reference `options` must be JSON serializable.
<!-- /locale -->
