---
key: breadcrumb
title: Breadcrumb 面包屑
category: navigation
order: 20
icon: AppstoreOutlined
components: [Breadcrumb]
---

<!-- locale:zh-cn -->
显示当前页面在系统层级结构中的位置，并能向上返回。

## 何时使用

- 当系统拥有超过两级的层级结构时。
- 当需要告知用户当前所在位置时。
- 当用户可能需要返回更高层级时。
<!-- /locale -->

<!-- locale:en-us -->
Displays the current page's location within a hierarchy and allows users to navigate back to higher levels.

## When to use

- When the system has more than two levels in its hierarchy.
- When users need to know their current location.
- When users may need to navigate back to a higher level.
<!-- /locale -->

<!-- demo:breadcrumb-basic -->

<!-- demo:breadcrumb-icon -->

<!-- demo:breadcrumb-params -->

<!-- demo:breadcrumb-separator -->

<!-- demo:breadcrumb-dropdown -->

<!-- demo:breadcrumb-separator-item -->

<!-- demo:breadcrumb-style-class -->

<!-- demo:breadcrumb-click-state -->

<h2 id="api">API</h2>

<h3 id="breadcrumb-props">Breadcrumb Props</h3>

<!-- api:Breadcrumb -->

<!-- locale:zh-cn -->
<h3 id="item-type">ItemType</h3>

`items` 接收由 `RouteItemType` 与 `SeparatorType` 组成的数组。推荐使用 `items`；`routes` 仅用于兼容旧版路由配置。

<h4 id="route-item-type">RouteItemType</h4>

| 参数 | 说明 | 类型 | 默认值 |
| --- | --- | --- | --- |
| key | 项目的唯一标识；同时用于更新 `activeKey` | string \| number | - |
| title | 项目标题，可传文本或 Dash 组件 | ReactNode | - |
| href | 链接地址；不能与 `path` 同时使用 | string | - |
| target | 链接打开位置 | `_self` \| `_blank` \| `_parent` \| `_top` | - |
| refresh | 内部链接是否强制整页刷新 | boolean | `False` |
| path | 与前级路径拼接的路由片段；不能与 `href` 同时使用 | string | - |
| menu | 下拉菜单配置，常用字段见下方说明 | object | - |
| dropdownProps | 下拉菜单的 Dropdown 属性 | object | - |
| dropdownIcon | 自定义下拉箭头，可传 Dash 组件 | ReactNode | - |
| onClick | 项目点击时调用的命名 JavaScript 函数引用 | FunctionReference | - |
| className | 项目 CSS class | string | - |
| style | 项目行内样式 | dict | - |
| children | 旧版 `routes` 的嵌套路由；在 `items` 中请使用 `menu` | RouteItemType[] | - |

`menu` 支持 `items`、`selectable`、`selectedKeys`、`defaultSelectedKeys` 和 `onClick`。菜单项遵循 `Menu` 的数据结构，其中 `label`、`icon` 和 `extra` 可传 Dash 组件，`href`、`target` 与 `refresh` 使用 Dash 客户端导航。

<h4 id="separator-type">SeparatorType</h4>

| 参数 | 说明 | 类型 | 默认值 |
| --- | --- | --- | --- |
| type | 固定为 `separator`，将当前项标记为独立分隔符 | `'separator'` | - |
| separator | 自定义分隔符，可传文本或 Dash 组件 | ReactNode | `'/'` |

### Dash 适配

- Dash 中导出的组件为 `dac.Breadcrumb`；`RouteItemType` 和 `SeparatorType` 是 `items` 使用的数据结构，不是独立组件。
- `title`、`separator`、`dropdownIcon` 以及菜单项的 `label`、`icon`、`extra` 都支持 Dash 组件。
- `params` 会替换字符串 `title`、`href`、`path` 和 `breadcrumbName` 中的 `:参数名`，无需手动使用 `dac.Link`。例如 `href="/users/:id"` 与 `params={"id": 1}` 会生成内部链接 `/users/1`。
- 带 `href` 的项目使用 Dash 客户端路由语义；设置 `refresh=True` 可强制整页刷新，设置非 `_self` 的 `target` 使用浏览器原生导航。
- 点击面包屑或其下拉菜单后，`activeKey` 与 `n_clicks` 可作为 Dash 回调输入。
- `itemRender`、项目或菜单的 `onClick`、`classNames` 和 `styles` 支持 `{function, options}` 函数引用。`function` 是 `window.dashAntdFunctions` 下的安全路径，`options` 必须可由 JSON 序列化。
- `classNames` 和 `styles` 支持 `root`、`item`、`separator` 三个语义结构。
- `routes` 与 `breadcrumbName` 仅用于兼容旧版 Ant Design API；新代码应使用 `items` 与 `title`。
<!-- /locale -->

<!-- locale:en-us -->
<h3 id="item-type">ItemType</h3>

`items` accepts an array containing `RouteItemType` and `SeparatorType` entries. Prefer `items`; `routes` is retained only for compatibility with the legacy routing API.

<h4 id="route-item-type">RouteItemType</h4>

| Property | Description | Type | Default |
| --- | --- | --- | --- |
| key | Unique item identifier, also used to update `activeKey` | string \| number | - |
| title | Item title; accepts text or a Dash component | ReactNode | - |
| href | Link destination; cannot be used with `path` | string | - |
| target | Link browsing context | `_self` \| `_blank` \| `_parent` \| `_top` | - |
| refresh | Whether an internal link forces a full-page refresh | boolean | `False` |
| path | Route segment joined with preceding paths; cannot be used with `href` | string | - |
| menu | Dropdown menu configuration; common fields are described below | object | - |
| dropdownProps | Dropdown properties for this item | object | - |
| dropdownIcon | Custom dropdown arrow; accepts a Dash component | ReactNode | - |
| onClick | Named JavaScript function reference invoked when the item is clicked | FunctionReference | - |
| className | Item CSS class | string | - |
| style | Item inline styles | dict | - |
| children | Nested routes for the legacy `routes` API; use `menu` with `items` | RouteItemType[] | - |

`menu` supports `items`, `selectable`, `selectedKeys`, `defaultSelectedKeys`, and `onClick`. Menu entries follow the `Menu` item structure. Their `label`, `icon`, and `extra` fields accept Dash components, while `href`, `target`, and `refresh` use Dash client-side navigation.

<h4 id="separator-type">SeparatorType</h4>

| Property | Description | Type | Default |
| --- | --- | --- | --- |
| type | Set to `separator` to mark the entry as a standalone separator | `'separator'` | - |
| separator | Custom separator; accepts text or a Dash component | ReactNode | `'/'` |

### Dash adaptation

- The exported Dash component is `dac.Breadcrumb`; `RouteItemType` and `SeparatorType` describe `items` data and are not separate components.
- `title`, `separator`, `dropdownIcon`, and menu-entry `label`, `icon`, and `extra` fields accept Dash components.
- `params` replaces `:parameter` placeholders in string `title`, `href`, `path`, and `breadcrumbName` values, so no manual `dac.Link` is required. For example, `href="/users/:id"` with `params={"id": 1}` creates the internal link `/users/1`.
- Items with `href` follow Dash client-side routing semantics. Set `refresh=True` for a full-page refresh, or use a non-`_self` `target` for native browser navigation.
- After a breadcrumb or dropdown-menu item is clicked, `activeKey` and `n_clicks` can be used as Dash callback inputs.
- `itemRender`, item or menu `onClick`, `classNames`, and `styles` accept `{function, options}` references. `function` is a safe path under `window.dashAntdFunctions`, and `options` must be JSON serializable.
- `classNames` and `styles` support the `root`, `item`, and `separator` semantic elements.
- `routes` and `breadcrumbName` are retained for compatibility with the legacy Ant Design API. New code should use `items` and `title`.
<!-- /locale -->
