---
key: icon
title: Icon 图标
category: general
order: 30
icon: SmileOutlined
components: [Icon, IconFont]
---

<!-- demo:icon-basic -->

<!-- demo:icon-two-tone -->

<!-- demo:icon-style -->

<!-- demo:icon-iconfont -->

<!-- demo:icon-iconfont-multiple -->

## API

<!-- api:Icon -->

<!-- api:IconFont -->

<!-- locale:zh-cn -->
## Dash 适配

- `Icon.icon` 使用完整图标名称字符串，例如 `HomeOutlined`、`SmileFilled` 或 `HeartTwoTone`；图标资源按主题异步加载。
- React 的自定义 `component` 函数不能通过 Dash JSON 序列化，因此不作为 `Icon` 参数导出。
- `twoToneColor` 可传单个颜色字符串，也可传 `[主色, 次色]` 两个颜色。
- `IconFont.scriptUrl` 可传单个 URL 或按覆盖优先级排列的 URL 列表。
- `IconFont.extraCommonProps` 必须是 JSON 可序列化的 SVG 属性字典，不能包含函数。
<!-- /locale -->

<!-- locale:en-us -->
## Dash adaptation

- `Icon.icon` uses the full icon-name string, such as `HomeOutlined`, `SmileFilled`, or `HeartTwoTone`; icon resources are loaded asynchronously by theme.
- React custom `component` functions cannot cross the Dash JSON boundary and are therefore not exported as an `Icon` property.
- `twoToneColor` accepts one color string or a `[primary, secondary]` color pair.
- `IconFont.scriptUrl` accepts one URL or an ordered list of URLs with override priority.
- `IconFont.extraCommonProps` must be a JSON-serializable dictionary of SVG attributes and cannot contain functions.
<!-- /locale -->
