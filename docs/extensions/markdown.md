---
key: markdown
title: Markdown 文档渲染
category: extensions
order: 50
icon: FileMarkdownOutlined
components: [Markdown]
---

基于 `@ant-design/x-markdown` 的安全 Markdown 渲染组件，支持流式内容、主题样式和命名 JavaScript 函数引用。

<!-- demo:markdown-basic -->

<!-- demo:markdown-theme -->

<!-- demo:markdown-streaming-syntax -->

<!-- demo:markdown-sse -->

## API

<!-- api:Markdown -->

### streaming

| 参数 | 说明 | 类型 | 默认值 |
| --- | --- | --- | --- |
| hasNextChunk | 是否还有后续 chunk；设为 `false` 时刷新缓存并完成渲染 | boolean | false |
| incompleteMarkdownComponentMap | 未完成语法到自定义组件标签的映射 | Partial\<Record\<StreamCacheTokenType, string\>\> | {} |
| enableAnimation | 是否为块级元素启用淡入动画 | boolean | false |
| animationConfig | 淡入动画参数 | AnimationConfig | { fadeDuration: 200, easing: 'ease-in-out' } |
| tail | 是否显示尾部指示器，或传入自定义配置 | boolean \| TailConfig | false |

### TailConfig

| 属性 | 说明 | 类型 | 默认值 |
| --- | --- | --- | --- |
| content | 尾部显示的内容 | string | '▋' |
| component | 自定义尾部组件函数引用，优先级高于 content | FunctionReference | - |

### AnimationConfig

| 属性 | 说明 | 类型 | 默认值 |
| --- | --- | --- | --- |
| fadeDuration | 动画时长（毫秒） | number | 200 |
| easing | CSS 缓动函数 | string | 'ease-in-out' |
