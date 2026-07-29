---
key: anchor
title: Anchor 锚点
category: navigation
order: 10
icon: AppstoreOutlined
components: [Anchor]
---

<!-- locale:zh-cn -->
用于跳转到页面指定位置，并显示当前浏览位置对应的锚点。

## 何时使用

- 当页面需要展示可供跳转的锚点链接时。
- 当用户需要在同一页面的多个内容区域之间快速跳转，并识别当前浏览位置时。
<!-- /locale -->

<!-- locale:en-us -->
Anchor navigation scrolls to a specified position and highlights the section currently in view.

## When to use

- Use it to display anchor links for sections on the current page.
- Use it when users need to jump quickly between sections and identify the section currently in view.
<!-- /locale -->

<!-- demo:anchor-basic -->

<!-- demo:anchor-horizontal -->

<!-- demo:anchor-static -->

<!-- demo:anchor-on-click -->

<!-- demo:anchor-custom-highlight -->

<!-- demo:anchor-target-offset -->

<!-- demo:anchor-on-change -->

<!-- demo:anchor-replace -->

<!-- demo:anchor-style-class -->

<h2 id="api">API</h2>

<h3 id="anchor-props">Anchor Props</h3>

<!-- api:Anchor -->

<!-- locale:zh-cn -->
<h3 id="anchor-item">AnchorItem</h3>

`items` 中的每一项支持以下字段：

| 参数         | 说明                                             | 类型             | 默认值 | 版本  |
| ------------ | ------------------------------------------------ | ---------------- | ------ | ----- |
| key          | 唯一标识                                         | string \| number | -      | -     |
| href         | 锚点链接                                         | string           | -      | -     |
| target       | 链接资源的显示位置                               | string           | -      | -     |
| title        | 链接标题，支持 Dash 组件                         | component        | -      | -     |
| children     | 嵌套的 AnchorItem；横向模式不支持                | AnchorItem[]     | -      | -     |
| replace      | 是否替换浏览器历史记录中的 href                  | boolean          | false  | 5.7.0 |
| targetOffset | 单个锚点的滚动偏移量，优先于 Anchor.targetOffset | number           | -      | 6.4.0 |

### Dash 适配

- React 的 `getContainer` 使用 `targetContainer` CSS 选择器表示，默认滚动容器为 `window`。
- `getCurrentAnchor`、`onClick`、`onChange` 通过 `{function, options}` 引用 `window.dashAntdFunctions` 下的命名函数。
- 点击链接会更新 `clickedLink` 和 `n_clicks`；当前高亮链接变化会更新 `activeLink` 和 `n_changes`。
- `classNames` 与 `styles` 支持语义结构 `root`、`item`、`itemTitle`、`indicator`，也支持命名函数引用。
<!-- /locale -->

<!-- locale:en-us -->
<h3 id="anchor-item">AnchorItem</h3>

Each item in `items` supports the following fields:

| Property     | Description                                                    | Type             | Default | Version |
| ------------ | -------------------------------------------------------------- | ---------------- | ------- | ------- |
| key          | Unique identifier                                              | string \| number | -       | -       |
| href         | Anchor link target                                             | string           | -       | -       |
| target       | Where to display the linked resource                           | string           | -       | -       |
| title        | Link title; accepts Dash components                            | component        | -       | -       |
| children     | Nested AnchorItem entries; unsupported in horizontal mode      | AnchorItem[]     | -       | -       |
| replace      | Whether to replace the href in browser history                 | boolean          | false   | 5.7.0   |
| targetOffset | Scroll offset for this item; overrides Anchor.targetOffset     | number           | -       | 6.4.0   |

### Dash adaptation

- Represent React's `getContainer` with the `targetContainer` CSS selector; the default scroll container is `window`.
- Reference named functions under `window.dashAntdFunctions` from `getCurrentAnchor`, `onClick`, and `onChange` with `{function, options}`.
- Clicking a link updates `clickedLink` and `n_clicks`; active-link changes update `activeLink` and `n_changes`.
- `classNames` and `styles` support the `root`, `item`, `itemTitle`, and `indicator` semantic elements, as well as named function references.
<!-- /locale -->
