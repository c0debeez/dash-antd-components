---
key: button
title: Button 按钮
category: general
order: 10
icon: ControlOutlined
components: [Button]
---

<!-- locale:zh-cn -->
按钮用于标记一个操作或一组操作。用户点击按钮后，会触发相应的业务逻辑。

## 何时使用

- 主按钮用于主要操作，同一操作区域最多保留一个主按钮。
- 默认按钮用于没有优先级差异的一组操作；虚线按钮常用于添加操作。
- 文本按钮用于次要操作；链接按钮用于导航到其他位置。
- 危险按钮用于删除、移动或修改权限等高风险操作，通常需要二次确认。
- 幽灵按钮适合复杂背景；禁用状态用于不可执行的操作；加载状态用于异步等待并避免重复提交。
<!-- /locale -->

<!-- locale:en-us -->
A button represents an operation or a series of operations. Clicking it triggers the corresponding business logic.

## When to use

- Use a primary button for the main action, with at most one primary button in an action area.
- Use default buttons for actions without priority and dashed buttons for actions such as adding an item.
- Use text buttons for secondary actions and link buttons for navigation.
- Use danger buttons for risky actions such as deleting, moving, or changing permissions, usually with confirmation.
- Use ghost buttons on complex backgrounds, disabled buttons for unavailable actions, and loading buttons for asynchronous feedback and duplicate-submit prevention.
<!-- /locale -->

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
