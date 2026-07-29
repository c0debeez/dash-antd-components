---
key: typography
title: Typography 排版
category: general
order: 40
icon: FontSizeOutlined
components: [Typography, Title, Text, Paragraph, Link]
---

<!-- locale:zh-cn -->
排版组件用于统一标题、正文、段落和链接的文本层级与样式。

## 何时使用

- 当需要展示标题、段落或列表内容时，例如文章、博客和日志。
- 当文本需要复制、编辑或溢出省略等基础操作时。
<!-- /locale -->

<!-- locale:en-us -->
Typography components provide consistent hierarchy and styling for titles, text, paragraphs, and links.

## When to use

- Use them to display titles, paragraphs, or list content in articles, blogs, and notes.
- Use them when text needs copy, edit, or ellipsis behavior.
<!-- /locale -->

<!-- demo:typography-basic -->

<!-- demo:typography-title -->

<!-- demo:typography-text -->

<!-- demo:typography-editable -->

<!-- demo:typography-copyable -->

<!-- demo:typography-ellipsis -->

<!-- demo:typography-ellipsis-controlled -->

<!-- demo:typography-ellipsis-middle -->

<!-- demo:typography-suffix -->

<!-- demo:typography-table -->

## API

### Typography

<!-- api:Typography -->

### Title

<!-- api:Title -->

### Text

<!-- api:Text -->

### Paragraph

<!-- api:Paragraph -->

### Link

<!-- api:Link -->

<!-- locale:zh-cn -->
## Dash 适配

- `editable`、`copyable` 和 `ellipsis` 均支持布尔值或下列配置字典；嵌套事件必须使用 `FunctionReference`。
- 配置中的 `icon`、`tooltip` 和 `ellipsis.tooltip` 可传入 Dash 组件。
- `Title`、`Text`、`Paragraph` 和 `Link` 点击时更新 `n_clicks`。
- `classNames` 与 `styles` 支持 `root`、`actions`、`action`、`textarea` 语义结构，也支持命名函数引用。
- `Link.refresh=False` 时内部链接使用 Dash 客户端导航；设置为 `True` 时执行浏览器完整刷新。
- `editable` 字典可配置文本、编辑状态、图标、提示、输入限制和命名事件函数；`copyable` 字典可配置复制文本、图标、提示和 `onCopy`。
- `ellipsis` 字典可配置行数、展开状态、后缀、提示和命名事件函数；`Text` 不支持 `rows`、`expandable`、`onExpand`，`Link.ellipsis` 仅支持布尔值。
<!-- /locale -->

<!-- locale:en-us -->
## Dash adaptation

- `editable`, `copyable`, and `ellipsis` accept either booleans or the configuration dictionaries below; nested event handlers must use `FunctionReference`.
- `icon`, `tooltip`, and `ellipsis.tooltip` entries may contain Dash components.
- Clicks on `Title`, `Text`, `Paragraph`, and `Link` update `n_clicks`.
- `classNames` and `styles` support the `root`, `actions`, `action`, and `textarea` semantic elements or named function references.
- With `Link.refresh=False`, internal links use Dash client-side navigation. Set it to `True` for a full browser refresh.
- The `editable` dictionary configures text, edit state, icons, tooltips, input limits, and named event functions; `copyable` configures copied text, icons, tooltips, and `onCopy`.
- The `ellipsis` dictionary configures rows, expanded state, suffixes, tooltips, and named event functions. `Text` does not support `rows`, `expandable`, or `onExpand`, while `Link.ellipsis` accepts only a boolean.
<!-- /locale -->
