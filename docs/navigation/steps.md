---
key: steps
title: Steps 步骤条
category: navigation
order: 60
icon: AppstoreOutlined
components: [Steps]
---

<!-- locale:zh-cn -->
引导用户按照流程完成任务的导航条。

## 何时使用

当任务复杂或者存在先后关系时，将其分解成一系列步骤，从而简化任务。
<!-- /locale -->

<!-- locale:en-us -->
A navigation bar that guides users through the steps of a task.

## When to use

When a task is complex or contains an ordered sequence of subtasks, divide it into steps to make the process easier to understand and complete.
<!-- /locale -->

<!-- demo:steps-basic -->

<!-- demo:steps-error -->

<!-- demo:steps-vertical -->

<!-- demo:steps-clickable -->

<!-- demo:steps-panel -->

<!-- demo:steps-icon -->

<!-- demo:steps-title-placement -->

<!-- demo:steps-max-count -->

<!-- demo:steps-progress-dot -->

<!-- demo:steps-custom-progress-dot -->

<!-- demo:steps-navigation -->

<!-- demo:steps-inline -->

<!-- demo:steps-inline-variant -->

<!-- demo:steps-style-class -->

<!-- demo:steps-dash-state -->

<h2 id="api">API</h2>

<h3 id="steps-props">Steps Props</h3>

<!-- api:Steps -->

<!-- locale:zh-cn -->
### StepItem

`items` 中的每一项支持以下字段：

- `key`：步骤项的唯一标识，类型为字符串或数字。
- `title`：步骤标题，支持字符串、数字或 Dash 组件。
- `content`：步骤详情，支持字符串、数字或 Dash 组件。
- `description`：`content` 的旧版别名，已废弃。
- `subTitle`：步骤副标题，支持字符串、数字或 Dash 组件。
- `icon`：自定义步骤图标，支持 Dash 组件。
- `status`：步骤状态，可选 `"wait"`、`"process"`、`"finish"` 或 `"error"`。
- `disabled`：是否禁用点击。
- `className`、`style`：步骤项根元素的类名和行内样式。
- `classNames`、`styles`：步骤项语义结构的类名和行内样式。

### Dash 适配

- Dash 中导出的组件为 `dac.Steps`。
- Ant Design 通过 `onChange` 使步骤条可点击；Dash 使用 `clickable=True` 启用相同行为。点击后 `current` 和 `n_changes` 会直接更新，可作为 Dash 回调的输入或输出。
- `items` 是推荐的数据驱动配置方式。`title`、`content`、`subTitle` 和 `icon` 均支持 Dash 组件。
- `progressDot`、`iconRender`、`classNames` 和 `styles` 支持 `{function, options}` 命名 JavaScript 函数引用。`function` 是 `window.dashAntdFunctions` 下的安全路径，`options` 必须可由 JSON 序列化。
- `classNames` 和 `styles` 支持 `root`、`item`、`itemWrapper`、`itemIcon`、`itemSection`、`itemHeader`、`itemTitle`、`itemSubtitle`、`itemContent` 和 `itemRail`。
- `direction`、`labelPlacement` 和 `progressDot` 是 Ant Design 的已废弃属性；新代码分别使用 `orientation`、`titlePlacement` 和 `type="dot"`。
- `size` 支持 `"medium"` 和 `"small"`，默认值为 `"medium"`。
<!-- /locale -->

<!-- locale:en-us -->
### StepItem

Each item in `items` supports the following fields:

- `key`: Unique step identifier, as a string or number.
- `title`: Step title; accepts a string, number, or Dash component.
- `content`: Step details; accepts a string, number, or Dash component.
- `description`: Deprecated alias for `content`.
- `subTitle`: Step subtitle; accepts a string, number, or Dash component.
- `icon`: Custom step icon; accepts a Dash component.
- `status`: Step status: `"wait"`, `"process"`, `"finish"`, or `"error"`.
- `disabled`: Whether clicking the step is disabled.
- `className`, `style`: Class name and inline style for the step-item root.
- `classNames`, `styles`: Classes and inline styles for the step item's semantic elements.

### Dash adaptation

- The exported Dash component is `dac.Steps`.
- Ant Design makes Steps clickable through `onChange`; Dash enables the same behavior with `clickable=True`. Clicking updates `current` and `n_changes` directly, so both can be used as Dash callback inputs or outputs.
- `items` is the recommended data-driven configuration. `title`, `content`, `subTitle`, and `icon` all accept Dash components.
- `progressDot`, `iconRender`, `classNames`, and `styles` accept `{function, options}` named JavaScript function references. `function` is a safe path under `window.dashAntdFunctions`, and `options` must be JSON serializable.
- `classNames` and `styles` support `root`, `item`, `itemWrapper`, `itemIcon`, `itemSection`, `itemHeader`, `itemTitle`, `itemSubtitle`, `itemContent`, and `itemRail`.
- `direction`, `labelPlacement`, and `progressDot` are deprecated Ant Design properties. New code should use `orientation`, `titlePlacement`, and `type="dot"`, respectively.
- `size` accepts `"medium"` and `"small"` and defaults to `"medium"`.
<!-- /locale -->
