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

### Icon

`icon` 接收完整的 Ant Design 图标名称，例如 `HomeOutlined`、`SettingFilled` 或 `SmileTwoTone`。React 文档中的 `component` 属性需要传递组件函数，无法通过 Dash 的 JSON 边界序列化，因此不作为 Python API 暴露；自定义字体图标请使用 `IconFont`。

<!-- api:Icon -->

### IconFont

`IconFont` 对应 Ant Design 的 `createFromIconfontCN`。`scriptUrl` 可以是单个地址或地址列表，列表中后加载资源的同名图标会覆盖先加载资源。

<!-- api:IconFont -->

### SVG 图标

内置图标最终以 SVG 渲染，可通过 `style` 和 `className` 设置大小与颜色。双色图标还可通过 `twoToneColor` 设置主色，或传入两个颜色分别设置主色和次色。
