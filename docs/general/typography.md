---
key: typography
title: Typography 排版
category: general
order: 40
icon: FontSizeOutlined
components: [Typography, Title, Text, Paragraph, Link]
---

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

### 嵌套配置

- `actions`：通过 `placement` 设置操作按钮位于文本开头或末尾。
- `copyable`：支持 `text`、`format`、`icon`、`tooltips`、`tabIndex` 和 `onCopy`。
- `editable`：支持编辑状态、触发方式、图标、提示、文本域大小限制，以及 `onStart`、`onChange`、`onCancel`、`onEnd` 函数引用。
- `ellipsis`：支持行数、展开状态、后缀、提示、展开符号，以及 `onExpand`、`onEllipsis` 函数引用。`Text` 不支持多行与展开配置，`Link` 仅支持布尔值。

React API 中的 `onClick` 在 Dash 中映射为只读计数属性 `n_clicks`，可直接作为 `Input` 触发回调。
