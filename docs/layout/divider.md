---
key: divider
title: Divider 分割线
category: layout
order: 10
icon: AppstoreOutlined
components: [Divider]
---

<!-- locale:zh-cn -->
分割线用于区隔内容，使页面结构更清晰。

## 何时使用

- 对文章或页面中的不同章节进行分隔。
- 对行内文本或链接进行分隔，例如表格操作列中的多个操作。
<!-- /locale -->

<!-- locale:en-us -->
A divider separates content and makes the page structure easier to scan.

## When to use

- Use it to divide sections of an article or page.
- Use a vertical divider between inline text or links, such as actions in a table column.
<!-- /locale -->

<!-- demo:divider-horizontal -->

<!-- demo:divider-with-text -->

<!-- demo:divider-size -->

<!-- demo:divider-plain -->

<!-- demo:divider-vertical -->

<!-- demo:divider-customize-style -->

<!-- demo:divider-component-token -->

<!-- demo:divider-variant -->

<!-- demo:divider-semantic-style -->

## API

<!-- api:Divider -->

<!-- locale:zh-cn -->
## Dash 适配

- `children` 是分割线标题，可传文本或 Dash 组件。
- 推荐使用 `orientation` 替代 `type`，使用 `titlePlacement` 替代旧版标题位置参数。
- `vertical` 是便于 Dash 使用的布尔别名；同时设置时以 `orientation` 为准。
- `orientationMargin` 已弃用，请通过 `styles={"content": {"margin": ...}}` 设置标题边距。
- `classNames` 和 `styles` 支持 `root`、`rail`、`content` 语义结构，也支持 `FunctionReference`。
- 函数引用使用 `{function, options}`，其中 `function` 是 `window.dashAntdFunctions` 下的安全路径，`options` 必须可由 JSON 序列化。
<!-- /locale -->

<!-- locale:en-us -->
## Dash adaptation

- `children` is the divider title and accepts text or Dash components.
- Prefer `orientation` over `type`, and `titlePlacement` over legacy title-position properties.
- `vertical` is a boolean alias convenient for Dash; `orientation` takes precedence when both are set.
- `orientationMargin` is deprecated. Use `styles={"content": {"margin": ...}}` for title spacing.
- `classNames` and `styles` support the `root`, `rail`, and `content` semantic elements or a `FunctionReference`.
- Function references use `{function, options}`. `function` is a safe path under `window.dashAntdFunctions`, and `options` must be JSON serializable.
<!-- /locale -->
