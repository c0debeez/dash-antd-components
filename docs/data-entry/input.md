---
key: input
title: Input 输入框
category: data-entry
order: 70
icon: AppstoreOutlined
components: [Input, PasswordInput, SearchInput, TextAreaInput, OTPInput]
---

<!-- empty-demo -->

## API

<!-- api:Input,PasswordInput,SearchInput,TextAreaInput,OTPInput -->

<!-- locale:zh-cn -->
## Dash 适配

Ant Design 的 `Input.Password`、`Input.Search`、`Input.TextArea` 和 `Input.OTP` 在 Dash 中分别导出为
`dac.PasswordInput`、`dac.SearchInput`、`dac.TextAreaInput` 和 `dac.OTPInput`。这些名称采用“语义在前、基础组件在后”的顺序，所有组件都直接从 `dac` 命名空间访问。
<!-- /locale -->

<!-- locale:en-us -->
## Dash adaptation

Ant Design's `Input.Password`, `Input.Search`, `Input.TextArea`, and `Input.OTP` are exported in Dash as
`dac.PasswordInput`, `dac.SearchInput`, `dac.TextAreaInput`, and `dac.OTPInput`. These names put the semantic variant before the base component, and every component is accessed directly from the `dac` namespace.
<!-- /locale -->
