---
key: tabs
title: Tabs 标签页
category: navigation
order: 70
icon: AppstoreOutlined
components: [Tabs, TabPane]
---

<!-- locale:zh-cn -->
选项卡切换组件。

## 何时使用

提供平级的区域将大块内容进行收纳和展现，保持界面整洁。

Ant Design 依次提供了三级选项卡，分别用于不同的场景：

- 卡片式页签提供可关闭的样式，常用于容器顶部。
- 线条式页签既可用于容器顶部，也可用于容器内部，是最通用的 Tabs。
- `RadioButton` 可作为更次级的页签使用。
<!-- /locale -->

<!-- locale:en-us -->
A component for switching between tabbed views.

## When to use

Use tabs to organize large blocks of content into peer sections while keeping the interface compact.

Ant Design provides three levels of tab navigation for different scenarios:

- Card tabs provide a closable style and are commonly used at the top of a container.
- Line tabs work both at the top of a container and inside it, making them the most general-purpose option.
- `RadioButton` can be used for a lower-level tab switcher.
<!-- /locale -->

<!-- demo:tabs-basic -->

<!-- demo:tabs-disabled -->

<!-- demo:tabs-centered -->

<!-- demo:tabs-icon -->

<!-- demo:tabs-indicator -->

<!-- demo:tabs-slide -->

<!-- demo:tabs-extra -->

<!-- demo:tabs-size -->

<!-- demo:tabs-placement -->

<!-- demo:tabs-card -->

<!-- demo:tabs-editable -->

<!-- demo:tabs-custom-add -->

<!-- demo:tabs-custom-tab-bar -->

<!-- demo:tabs-draggable -->

<!-- demo:tabs-style-class -->

<!-- demo:tabs-dash-state -->

<h2 id="api">API</h2>

<h3 id="tabs-props">Tabs Props</h3>

<!-- api:Tabs -->

<!-- locale:zh-cn -->
### TabItem

`items` 中的每一项支持以下字段：

- `key`：页签的唯一字符串标识，对应 `activeKey`。
- `label`：页签标题，支持字符串、数字或 Dash 组件。
- `children`：页签内容，支持字符串、数字或 Dash 组件。
- `icon`：页签标题图标，支持 Dash 组件。
- `disabled`：是否禁用页签。
- `forceRender`：是否在页签隐藏时仍提前渲染内容。
- `destroyOnHidden`：页签隐藏时是否销毁内容。
- `closable`：在 `type="editable-card"` 时是否显示关闭按钮。
- `closeIcon`：自定义关闭图标，支持 Dash 组件。
- `className`、`style`：页签内容根元素的类名和行内样式。

### MoreProps

`more` 支持以下字段：

- `icon`：自定义折叠菜单图标，支持 Dash 组件。
- `trigger`：折叠菜单触发方式，可选 `"hover"` 或 `"click"`。

### Dash 适配

- Dash 中导出的组件为 `dac.Tabs` 和 `dac.TabPane`。自定义页签头示例通过 `renderTabBar` 浏览器函数中的 CSS `position: sticky` 实现吸顶，不需要额外组件。
- 推荐使用 `items` 配置页签。`dac.TabPane` 用于兼容复合子组件写法，新代码优先使用 `items`。
- Ant Design 的 `onChange`、`onTabClick`、`onEdit` 和 `onTabScroll` 在 Dash 中分别映射为 `activeKey/n_changes`、`clickedKey/n_clicks`、`editAction/editedKey/n_edits` 和 `scrollDirection/n_scrolls`。
- 设置 `defaultActiveKey` 后，Dash 会用它初始化 `activeKey`，且不会增加 `n_changes`。点击当前活动页签只更新 `clickedKey/n_clicks`；切换到其他页签会同时更新 `activeKey/n_changes` 和 `clickedKey/n_clicks`。
- `renderTabBar`、`classNames`、`styles` 以及 `indicator.size` 支持 `{function, options}` 命名 JavaScript 函数引用。`function` 是 `window.dashAntdFunctions` 下的安全路径，`options` 必须可由 JSON 序列化。
- `tabBarExtraContent` 使用包含 `left`、`right` 的对象；只需一侧内容时仅设置对应字段。
- `classNames` 和 `styles` 支持 `root`、`header`、`item`、`remove`、`indicator`、`body`、`content` 和 `popup.root` 语义结构。
- `tabPosition`、`destroyInactiveTabPane` 和 `popupClassName` 已废弃；新代码分别使用 `tabPlacement`、`destroyOnHidden` 和 `classNames.popup.root`。
- `size` 支持 `"small"`、`"medium"` 和 `"large"`，默认值为 `"medium"`。
<!-- /locale -->

<!-- locale:en-us -->
### TabItem

Each item in `items` supports the following fields:

- `key`: Unique string identifier corresponding to `activeKey`.
- `label`: Tab label; accepts a string, number, or Dash component.
- `children`: Tab content; accepts a string, number, or Dash component.
- `icon`: Tab-label icon; accepts a Dash component.
- `disabled`: Whether the tab is disabled.
- `forceRender`: Whether to render content before the tab becomes active.
- `destroyOnHidden`: Whether to destroy content when the tab is hidden.
- `closable`: Whether to show the close button for `type="editable-card"`.
- `closeIcon`: Custom close icon; accepts a Dash component.
- `className`, `style`: Class name and inline style for the tab-content root.

### MoreProps

`more` supports the following fields:

- `icon`: Custom overflow-menu icon; accepts a Dash component.
- `trigger`: Overflow-menu trigger, either `"hover"` or `"click"`.

### Dash adaptation

- The exported Dash components are `dac.Tabs` and `dac.TabPane`. The custom tab-bar demo uses CSS `position: sticky` inside the `renderTabBar` browser function, so no additional component is required.
- Prefer `items` for tab configuration. `dac.TabPane` supports the legacy compound-child form; new code should use `items`.
- Ant Design's `onChange`, `onTabClick`, `onEdit`, and `onTabScroll` map to `activeKey/n_changes`, `clickedKey/n_clicks`, `editAction/editedKey/n_edits`, and `scrollDirection/n_scrolls`, respectively.
- When `defaultActiveKey` is provided, Dash uses it to initialize `activeKey` without incrementing `n_changes`. Clicking the current tab only updates `clickedKey/n_clicks`; switching tabs updates both `activeKey/n_changes` and `clickedKey/n_clicks`.
- `renderTabBar`, `classNames`, `styles`, and `indicator.size` accept `{function, options}` named JavaScript function references. `function` is a safe path under `window.dashAntdFunctions`, and `options` must be JSON serializable.
- `tabBarExtraContent` uses an object containing `left` and `right`; set only the required field for one-sided content.
- `classNames` and `styles` support the `root`, `header`, `item`, `remove`, `indicator`, `body`, `content`, and `popup.root` semantic elements.
- `tabPosition`, `destroyInactiveTabPane`, and `popupClassName` are deprecated. Use `tabPlacement`, `destroyOnHidden`, and `classNames.popup.root`, respectively.
- `size` accepts `"small"`, `"medium"`, and `"large"` and defaults to `"medium"`.
<!-- /locale -->

<h3 id="tab-pane-props">TabPane Props</h3>

<!-- api:TabPane -->
