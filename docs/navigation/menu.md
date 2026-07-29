---
key: menu
title: Menu 导航菜单
category: navigation
order: 40
icon: AppstoreOutlined
components: [Menu, MenuItem, MenuDivider, MenuItemGroup, SubMenu]
---

<!-- locale:zh-cn -->
为页面和功能提供导航的菜单列表。

## 何时使用

导航是网站和应用的重要组成部分，用户依赖它在不同页面和功能之间移动。

- 顶部导航用于提供全局类别和功能。
- 侧边导航用于通过多级结构收纳和排列页面架构。
- 需要组合导航与页面框架时，可参考 Layout 组件。
<!-- /locale -->

<!-- locale:en-us -->
A menu provides navigation for pages and application features.

## When to use

Navigation is an important part of a site or application because users rely on it to move between pages and features.

- Use top navigation to expose global categories and functions.
- Use side navigation to organize the page structure into multiple levels.
- Combine Menu with Layout when building a complete navigation shell.
<!-- /locale -->

<!-- demo:menu-horizontal -->

<!-- demo:menu-inline -->

<!-- demo:menu-inline-collapsed -->

<!-- demo:menu-tooltip -->

<!-- demo:menu-single-parent -->

<!-- demo:menu-vertical -->

<!-- demo:menu-theme -->

<!-- demo:menu-submenu-theme -->

<!-- demo:menu-switch-mode -->

<!-- demo:menu-style-class -->

<!-- demo:menu-custom-popup -->

<!-- demo:menu-dash-state -->

<h2 id="api">API</h2>

<h3 id="menu-props">Menu Props</h3>

<!-- api:Menu -->

<!-- locale:zh-cn -->
<h3 id="item-type">ItemType</h3>

`items` 接收由 `MenuItemType`、`SubMenuType`、`MenuItemGroupType` 与 `MenuDividerType` 组成的数组。

<h4 id="menu-item-type">MenuItemType</h4>

| 参数 | 说明 | 类型 | 默认值 |
| --- | --- | --- | --- |
| key | 菜单项唯一标识 | string \| number | - |
| label | 菜单项标题，可传 Dash 组件 | ReactNode | - |
| icon | 菜单项图标，可传 Dash 组件 | ReactNode | - |
| extra | 菜单项尾部附加内容，可传 Dash 组件 | ReactNode | - |
| danger | 是否展示危险状态样式 | boolean | `False` |
| disabled | 是否禁用菜单项 | boolean | `False` |
| title | 菜单收起时展示的悬浮标题 | string | - |
| href | 点击后打开的内部或外部链接 | string | - |
| target | 链接资源的显示位置 | string | - |
| refresh | 内部链接是否强制整页刷新 | boolean | `False` |

<h4 id="sub-menu-type">SubMenuType</h4>

| 参数 | 说明 | 类型 | 默认值 |
| --- | --- | --- | --- |
| key | 子菜单唯一标识 | string | - |
| label | 子菜单标题，可传 Dash 组件 | ReactNode | - |
| icon | 子菜单图标，可传 Dash 组件 | ReactNode | - |
| children | 子菜单项目 | ItemType[] | - |
| disabled | 是否禁用子菜单 | boolean | `False` |
| popupClassName | 弹出子菜单的 CSS class；`mode='inline'` 时无效 | string | - |
| popupOffset | 弹出子菜单偏移量；`mode='inline'` 时无效 | [number, number] | - |
| popupStyle | 弹出子菜单的行内样式；`mode='inline'` 时无效 | dict | - |
| theme | 子菜单主题，默认继承 Menu | `'light'` \| `'dark'` | - |
| onTitleClick | 点击子菜单标题时调用的命名 JavaScript 函数引用 | FunctionReference | - |
| popupRender | 自定义当前子菜单弹出框的命名 JavaScript 函数引用 | FunctionReference | - |

<h4 id="menu-item-group-type">MenuItemGroupType</h4>

设置 `type='group'` 后作为菜单分组：

| 参数 | 说明 | 类型 | 默认值 |
| --- | --- | --- | --- |
| type | 固定为 `group` | `'group'` | - |
| label | 分组标题，可传 Dash 组件 | ReactNode | - |
| children | 分组中的菜单项 | ItemType[] | - |

<h4 id="menu-divider-type">MenuDividerType</h4>

设置 `type='divider'` 后作为分割线，仅在弹出菜单中使用：

| 参数 | 说明 | 类型 | 默认值 |
| --- | --- | --- | --- |
| type | 固定为 `divider` | `'divider'` | - |
| dashed | 是否使用虚线 | boolean | `False` |

### Dash 适配

- Dash 中导出的组件为 `dac.Menu`、`dac.MenuItem`、`dac.MenuDivider`、`dac.MenuItemGroup` 与 `dac.SubMenu`。推荐使用 `dac.Menu(items=[...])`；其余组件用于兼容 React children 写法。
- `items` 中的 `label`、`icon` 和 `extra` 支持 Dash 组件。带 `href` 的项目使用 Dash 客户端路由；设置 `refresh=True` 或非 `_self` 的 `target` 时使用浏览器原生导航。
- 点击菜单项会更新 `activeKey` 和 `n_clicks`；选择或取消选择会更新 `selectedKeys` 和 `n_selects`；展开状态变化会更新 `openKeys` 和 `n_open_changes`。
- `onClick`、`onSelect`、`onDeselect`、`onOpenChange`、`expandIcon`、`popupRender`、项目中的 `onTitleClick` 与 `popupRender`，以及 `classNames`、`styles` 均支持 `{function, options}` 函数引用。
- `function` 是 `window.dashAntdFunctions` 下的安全路径，`options` 必须可由 JSON 序列化。事件函数仍会保留 Menu 原有的选择、展开与链接跳转逻辑。
- `classNames` 和 `styles` 支持 `root`、`itemTitle`、`list`、`item`、`itemIcon`、`itemContent`、`popup.root`，以及 `subMenu` 下的 `itemTitle`、`list`、`item`、`itemIcon`、`itemContent`。
- React 的 `getPopupContainer` 使用 `popupContainer` CSS 选择器表示，默认将弹出子菜单渲染到 `document.body`。
<!-- /locale -->

<!-- locale:en-us -->
<h3 id="item-type">ItemType</h3>

`items` accepts an array containing `MenuItemType`, `SubMenuType`, `MenuItemGroupType`, and `MenuDividerType` entries.

<h4 id="menu-item-type">MenuItemType</h4>

| Property | Description | Type | Default |
| --- | --- | --- | --- |
| key | Unique menu item identifier | string \| number | - |
| label | Menu item title; accepts a Dash component | ReactNode | - |
| icon | Menu item icon; accepts a Dash component | ReactNode | - |
| extra | Trailing content; accepts a Dash component | ReactNode | - |
| danger | Whether to use the danger style | boolean | `False` |
| disabled | Whether the item is disabled | boolean | `False` |
| title | Tooltip title shown when the menu is collapsed | string | - |
| href | Internal or external link opened on click | string | - |
| target | Link browsing context | string | - |
| refresh | Whether an internal link forces a full-page refresh | boolean | `False` |

<h4 id="sub-menu-type">SubMenuType</h4>

| Property | Description | Type | Default |
| --- | --- | --- | --- |
| key | Unique submenu identifier | string | - |
| label | Submenu title; accepts a Dash component | ReactNode | - |
| icon | Submenu icon; accepts a Dash component | ReactNode | - |
| children | Submenu entries | ItemType[] | - |
| disabled | Whether the submenu is disabled | boolean | `False` |
| popupClassName | CSS class for the popup submenu; ignored in `mode='inline'` | string | - |
| popupOffset | Popup submenu offset; ignored in `mode='inline'` | [number, number] | - |
| popupStyle | Popup submenu inline styles; ignored in `mode='inline'` | dict | - |
| theme | Submenu theme; inherits from Menu by default | `'light'` \| `'dark'` | - |
| onTitleClick | Named JavaScript function reference invoked when the submenu title is clicked | FunctionReference | - |
| popupRender | Named JavaScript function reference used to customize this submenu popup | FunctionReference | - |

<h4 id="menu-item-group-type">MenuItemGroupType</h4>

Set `type='group'` to create a menu-item group:

| Property | Description | Type | Default |
| --- | --- | --- | --- |
| type | Must be `group` | `'group'` | - |
| label | Group title; accepts a Dash component | ReactNode | - |
| children | Entries in the group | ItemType[] | - |

<h4 id="menu-divider-type">MenuDividerType</h4>

Set `type='divider'` to create a divider. Dividers are only used in popup menus:

| Property | Description | Type | Default |
| --- | --- | --- | --- |
| type | Must be `divider` | `'divider'` | - |
| dashed | Whether to use a dashed line | boolean | `False` |

### Dash adaptation

- The exported Dash components are `dac.Menu`, `dac.MenuItem`, `dac.MenuDivider`, `dac.MenuItemGroup`, and `dac.SubMenu`. Prefer `dac.Menu(items=[...])`; the other components retain compatibility with React's children form.
- `label`, `icon`, and `extra` in `items` accept Dash components. Entries with `href` use Dash client-side routing; `refresh=True` or a non-`_self` `target` uses native browser navigation.
- Item clicks update `activeKey` and `n_clicks`; selection and deselection update `selectedKeys` and `n_selects`; submenu visibility changes update `openKeys` and `n_open_changes`.
- `onClick`, `onSelect`, `onDeselect`, `onOpenChange`, `expandIcon`, `popupRender`, item-level `onTitleClick` and `popupRender`, `classNames`, and `styles` accept `{function, options}` references.
- `function` is a safe path under `window.dashAntdFunctions`, and `options` must be JSON serializable. Event functions preserve Menu's original selection, expansion, and link-navigation behavior.
- `classNames` and `styles` support `root`, `itemTitle`, `list`, `item`, `itemIcon`, `itemContent`, `popup.root`, plus `itemTitle`, `list`, `item`, `itemIcon`, and `itemContent` under `subMenu`.
- Represent React's `getPopupContainer` with the `popupContainer` CSS selector. Popup submenus render into `document.body` by default.
<!-- /locale -->

<h3 id="menu-item-props">MenuItem Props</h3>

<!-- api:MenuItem -->

<h3 id="menu-divider-props">MenuDivider Props</h3>

<!-- api:MenuDivider -->

<h3 id="menu-item-group-props">MenuItemGroup Props</h3>

<!-- api:MenuItemGroup -->

<h3 id="sub-menu-props">SubMenu Props</h3>

<!-- api:SubMenu -->
