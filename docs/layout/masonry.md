---
key: masonry
title: Masonry 瀑布流
category: layout
order: 50
icon: AppstoreOutlined
components: [Masonry, MasonryItem]
---

<!-- locale:zh-cn -->
Masonry 将不同高度的内容按列紧凑排列，形成瀑布流布局。

## 何时使用

- 展示高度不规则的图片或卡片时。
- 需要按照列数均匀分布内容时。
- 需要根据屏幕宽度响应式调整列数时。
<!-- /locale -->

<!-- locale:en-us -->
Masonry arranges content of different heights into compact columns.

## When to use

- Use it when displaying images or cards with irregular heights.
- Use it when content should be evenly distributed across columns.
- Use it when the number of columns must adapt responsively to screen width.
<!-- /locale -->

<!-- demo:masonry-basic -->

<!-- demo:masonry-responsive -->

<!-- demo:masonry-image -->

<!-- demo:masonry-dynamic -->

<!-- demo:masonry-style-class -->

## API

<!-- api:Masonry -->

<!-- api:MasonryItem -->

<!-- locale:zh-cn -->
## Dash 适配

- `items` 推荐传入 `MasonryItem` 组件列表，每项结构与 React 的 `MasonryItemType` 对齐。
- `MasonryItem.children` 优先于 `itemRender`，适合直接使用 Dash 组件定义单项内容。
- React 的 `itemRender` 函数使用 `{function, options}` 命名函数引用；函数接收当前项数据及 `index`。
- `columns` 和 `gutter` 支持 Grid 相同的 `xs` 至 `xxxl` 响应式对象；`gutter` 还支持 `[水平间距, 垂直间距]`。
- 布局变化会更新只包含 `key`、`column` 的 `layout` 列表和 `n_layout_changes`，可直接作为 Dash 回调输入。
- `classNames` 与 `styles` 支持 `root`、`item` 语义结构，也支持命名函数引用。
- `MasonryItem` 是单独导出的 Dash 组件，其完整属性见上方 API 表；函数引用路径从 `window.dashAntdFunctions` 解析。
<!-- /locale -->

<!-- locale:en-us -->
## Dash adaptation

- Pass a list of `MasonryItem` components to `items`; each item follows the React `MasonryItemType` structure.
- `MasonryItem.children` takes precedence over `itemRender` and is suitable for defining item content directly with Dash components.
- Represent the React `itemRender` function with a `{function, options}` named function reference; it receives the current item data and `index`.
- `columns` and `gutter` accept the same responsive `xs` through `xxxl` object used by Grid; `gutter` also accepts `[horizontal, vertical]`.
- Layout changes update the `layout` list, containing only `key` and `column`, and increment `n_layout_changes`; both can be Dash callback inputs.
- `classNames` and `styles` support the `root` and `item` semantic elements or named function references.
- `MasonryItem` is an independently exported Dash component; see its API table above for complete properties. Function-reference paths resolve from `window.dashAntdFunctions`.
<!-- /locale -->
