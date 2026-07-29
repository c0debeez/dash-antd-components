---
key: dropdown
title: Dropdown 下拉菜单
category: navigation
order: 30
icon: AppstoreOutlined
components: [Dropdown]
---

<!-- locale:zh-cn -->
向下弹出的命令列表。适合在操作较多时收纳一组命令；需要选择一个值时应优先使用 Select。

## 何时使用

- 当页面上的操作命令较多，需要收纳为一组时。
- 用户点击、悬停或右键触发元素后，显示菜单并执行相应命令。
- Dropdown 用于命令集合；需要从一组值中选择数据时应使用 Select。
<!-- /locale -->

<!-- locale:en-us -->
A command list that opens from a trigger. Use Dropdown to collect actions; use Select when the user needs to choose a value.

## When to use

- Use it when a page has more than a few commands and they should be collected into one menu.
- Show the menu after the user clicks, hovers over, or context-clicks a trigger, then execute the selected command.
- Dropdown is a collection of commands; use Select when the user needs to choose a data value.
<!-- /locale -->

<!-- demo:dropdown-basic -->

<!-- demo:dropdown-extra -->

<!-- demo:dropdown-placement -->

<!-- demo:dropdown-arrow -->

<!-- demo:dropdown-item -->

<!-- demo:dropdown-arrow-center -->

<!-- demo:dropdown-trigger -->

<!-- demo:dropdown-event -->

<!-- demo:dropdown-button -->

<!-- demo:dropdown-custom -->

<!-- demo:dropdown-sub-menu -->

<!-- demo:dropdown-controlled -->

<!-- demo:dropdown-context-menu -->

<!-- demo:dropdown-loading -->

<!-- demo:dropdown-selectable -->

<!-- demo:dropdown-style-class -->

<h2 id="api">API</h2>

<h3 id="dropdown-props">Dropdown Props</h3>

<!-- api:Dropdown -->

<!-- locale:zh-cn -->
<h3 id="dropdown-menu">DropdownMenu</h3>

`menu` 使用与 `Menu` 相同的数据配置方式，常用字段如下：

| 参数 | 说明 | 类型 | 默认值 |
| --- | --- | --- | --- |
| items | 菜单项数据 | DropdownMenuItem[] | - |
| selectable | 是否允许选择菜单项 | boolean | `False` |
| multiple | 是否允许多选 | boolean | `False` |
| defaultSelectedKeys | 初始选中的菜单项 key | string[] | - |
| selectedKeys | 当前选中的菜单项 key；也可使用 Dropdown 顶层同名属性 | string[] | - |
| defaultOpenKeys | 初始展开的子菜单 key | string[] | - |
| openKeys | 当前展开的子菜单 key | string[] | - |
| theme | 菜单主题 | `'light'` \| `'dark'` | `'light'` |
| triggerSubMenuAction | 展开子菜单的触发方式 | `'hover'` \| `'click'` | `'hover'` |
| onClick | 菜单项点击时调用的命名 JavaScript 函数引用 | FunctionReference | - |
| onSelect | 选择菜单项时调用的命名 JavaScript 函数引用 | FunctionReference | - |
| onDeselect | 取消选择菜单项时调用的命名 JavaScript 函数引用 | FunctionReference | - |

<h3 id="dropdown-menu-item">DropdownMenuItem</h3>

`items` 中的每一项支持以下字段：

| 参数 | 说明 | 类型 | 默认值 |
| --- | --- | --- | --- |
| key | 菜单项唯一标识 | string \| number | - |
| label | 菜单项内容，支持 Dash 组件 | ReactNode | - |
| icon | 菜单项图标，支持 Dash 组件 | ReactNode | - |
| extra | 菜单项尾部附加内容，支持 Dash 组件 | ReactNode | - |
| disabled | 是否禁用菜单项 | boolean | `False` |
| danger | 是否显示危险样式 | boolean | `False` |
| type | 菜单项类型 | `'item'` \| `'submenu'` \| `'group'` \| `'divider'` | `'item'` |
| children | 子菜单或分组中的菜单项 | DropdownMenuItem[] | - |
| href | 点击后打开的内部或外部链接 | string | - |
| target | 链接资源的显示位置 | string | - |
| refresh | 内部链接是否强制整页刷新 | boolean | `False` |
| dashed | `type='divider'` 时是否使用虚线 | boolean | `False` |

<h3 id="popup-render">PopupRender</h3>

Dash 使用声明式对象代替 React 的 `popupRender` 函数：

| 参数 | 说明 | 类型 | 默认值 |
| --- | --- | --- | --- |
| children | 追加到原菜单后的内容，支持 Dash 组件 | ReactNode | - |
| classNames.menu | 原菜单的 CSS class | string | - |
| classNames.content | 扩展内容容器的 CSS class | string | - |
| styles.menu | 原菜单的行内样式 | dict | - |
| styles.content | 扩展内容容器的行内样式 | dict | - |

### Dash 适配

- Dash 中导出的组件为 `dac.Dropdown`；`DropdownMenu`、`DropdownMenuItem` 和 `PopupRender` 是属性使用的数据结构，不是独立组件。
- `menu.items` 的 `label`、`icon` 和 `extra` 支持 Dash 组件；`href` 使用 Dash 客户端路由，`refresh=True` 或非 `_self` 的 `target` 使用浏览器原生导航。
- 菜单点击更新 `activeKey` 和 `n_clicks`；菜单选择更新 `selectedKeys` 和 `n_selects`；显示状态变化更新 `open`、`openChangeSource` 和 `n_open_changes`。
- `onOpenChange`、`menu.onClick`、`menu.onSelect`、`menu.onDeselect`、`classNames` 和 `styles` 支持 `{function, options}` 函数引用。`function` 是 `window.dashAntdFunctions` 下的安全路径，`options` 必须可由 JSON 序列化。
- `classNames` 和 `styles` 支持 `root`、`item`、`itemTitle`、`itemIcon`、`itemContent` 五个语义结构。
- React 的 `getPopupContainer` 使用 `popupContainer` CSS 选择器表示，默认将菜单渲染到 `document.body`。
- Ant Design 6 的带下拉框按钮由 `Button`、`CompactSpace` 和 `Dropdown` 组合，不存在单独的 Dash 组件。
<!-- /locale -->

<!-- locale:en-us -->
<h3 id="dropdown-menu">DropdownMenu</h3>

`menu` follows the same data-driven configuration as `Menu`. Common fields are listed below:

| Property | Description | Type | Default |
| --- | --- | --- | --- |
| items | Menu item data | DropdownMenuItem[] | - |
| selectable | Whether menu items can be selected | boolean | `False` |
| multiple | Whether multiple items can be selected | boolean | `False` |
| defaultSelectedKeys | Initially selected item keys | string[] | - |
| selectedKeys | Currently selected item keys; also available as a top-level Dropdown property | string[] | - |
| defaultOpenKeys | Initially opened submenu keys | string[] | - |
| openKeys | Currently opened submenu keys | string[] | - |
| theme | Menu theme | `'light'` \| `'dark'` | `'light'` |
| triggerSubMenuAction | Action that opens a submenu | `'hover'` \| `'click'` | `'hover'` |
| onClick | Named JavaScript function reference invoked when an item is clicked | FunctionReference | - |
| onSelect | Named JavaScript function reference invoked when an item is selected | FunctionReference | - |
| onDeselect | Named JavaScript function reference invoked when an item is deselected | FunctionReference | - |

<h3 id="dropdown-menu-item">DropdownMenuItem</h3>

Each entry in `items` supports the following fields:

| Property | Description | Type | Default |
| --- | --- | --- | --- |
| key | Unique menu item identifier | string \| number | - |
| label | Menu item content; accepts a Dash component | ReactNode | - |
| icon | Menu item icon; accepts a Dash component | ReactNode | - |
| extra | Trailing content; accepts a Dash component | ReactNode | - |
| disabled | Whether the item is disabled | boolean | `False` |
| danger | Whether to use the danger style | boolean | `False` |
| type | Menu item kind | `'item'` \| `'submenu'` \| `'group'` \| `'divider'` | `'item'` |
| children | Items in a submenu or group | DropdownMenuItem[] | - |
| href | Internal or external link opened on click | string | - |
| target | Link browsing context | string | - |
| refresh | Whether an internal link forces a full-page refresh | boolean | `False` |
| dashed | Whether a `type='divider'` entry uses a dashed line | boolean | `False` |

<h3 id="popup-render">PopupRender</h3>

Dash uses a declarative object instead of React's `popupRender` function:

| Property | Description | Type | Default |
| --- | --- | --- | --- |
| children | Content appended after the original menu; accepts Dash components | ReactNode | - |
| classNames.menu | CSS class for the original menu | string | - |
| classNames.content | CSS class for the extended-content container | string | - |
| styles.menu | Inline styles for the original menu | dict | - |
| styles.content | Inline styles for the extended-content container | dict | - |

### Dash adaptation

- The exported Dash component is `dac.Dropdown`; `DropdownMenu`, `DropdownMenuItem`, and `PopupRender` describe property data and are not separate components.
- `label`, `icon`, and `extra` in `menu.items` accept Dash components. `href` uses Dash client-side routing; `refresh=True` or a non-`_self` `target` uses native browser navigation.
- Menu clicks update `activeKey` and `n_clicks`; selections update `selectedKeys` and `n_selects`; visibility changes update `open`, `openChangeSource`, and `n_open_changes`.
- `onOpenChange`, `menu.onClick`, `menu.onSelect`, `menu.onDeselect`, `classNames`, and `styles` accept `{function, options}` references. `function` is a safe path under `window.dashAntdFunctions`, and `options` must be JSON serializable.
- `classNames` and `styles` support the `root`, `item`, `itemTitle`, `itemIcon`, and `itemContent` semantic elements.
- Represent React's `getPopupContainer` with the `popupContainer` CSS selector. Menus render into `document.body` by default.
- In Ant Design 6, a dropdown button is composed from `Button`, `CompactSpace`, and `Dropdown`; there is no separate Dash component.
<!-- /locale -->
