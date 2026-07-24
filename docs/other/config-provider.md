---
key: config-provider
title: ConfigProvider 全局化配置
category: other
order: 40
icon: AppstoreOutlined
components: [ConfigProvider, ThemeToken]
---

ConfigProvider 使用 React Context 为子组件提供统一配置。在 Dash 中同样只需要包裹需要应用配置的组件树。

```python
import dash_antd_components as dac

dac.ConfigProvider(
    dac.Button("按钮"),
    direction="rtl",
)
```

主题配置与 Ant Design 的 `ThemeConfig` 保持一致。由于 JavaScript 主题算法函数不能通过 Dash JSON
序列化，`algorithm` 使用 `"default"`、`"dark"`、`"compact"` 或这些名称组成的列表表示：

```python
dac.ConfigProvider(
    app_layout,
    theme={"algorithm": ["dark", "compact"]},
)
```

`theme` 不提供 `mode` 参数。跟随系统、亮色和暗色等应用偏好应由应用状态管理，再转换为对应的
`theme.algorithm`。

### 内容安全策略（CSP）

部分组件使用动态样式实现波纹效果。启用 Content Security Policy 时，可以通过 `csp` 设置 nonce：

```python
dac.ConfigProvider(
    app_layout,
    csp={"nonce": "YourNonceCode"},
)
```

<!-- demo:config-provider-locale -->
<!-- demo:config-provider-direction -->
<!-- demo:config-provider-size -->
<!-- demo:config-provider-theme -->
<!-- demo:config-provider-wave -->
<!-- demo:config-provider-theme-token -->

## API

<!-- api:ConfigProvider,ThemeToken -->

### 函数属性

`getPopupContainer`、`getTargetContainer` 和 `renderEmpty` 在 React 中接收函数。Dash 中使用安全的命名函数引用：

```python
dac.ConfigProvider(
    app_layout,
    getPopupContainer={"function": "configProvider.getPopupContainer"},
)
```

函数应注册在 `window.dashAntdFunctions` 下。ConfigProvider 的 React 静态方法 `config()` 和
Hook `useConfig()` 不属于可序列化组件属性，因此不作为 Dash 组件参数导出。
