---
key: layout
title: Layout 布局
category: layout
order: 40
icon: AppstoreOutlined
components: [Layout, Header, Sider, Content, Footer]
---

<!-- demo:layout-basic -->

<!-- demo:layout-top -->

<!-- demo:layout-top-side -->

<!-- demo:layout-top-side-full -->

<!-- demo:layout-side -->

<!-- demo:layout-custom-trigger -->

<!-- demo:layout-collapsible-overlay -->

<!-- demo:layout-responsive -->

<!-- demo:layout-fixed-header -->

<!-- demo:layout-fixed-sider -->

## API

<!-- api:Layout -->

<!-- api:Header,Content,Footer -->

<!-- api:Sider -->

<!-- locale:zh-cn -->
## Dash 适配

- `Layout`、`Header`、`Content`、`Footer` 和 `Sider` 通过 `children` 组合，子节点可为任意 Dash 组件。
- `Layout.hasSider` 通常会自动推断；动态生成 Sider 或需要避免首屏样式闪动时可显式设置。
- `Sider.collapsed` 是可由 Dash 回调读写和持久化的受控属性。
- 折叠变化会更新 `collapseType`、`n_collapses`；响应式断点变化会更新 `breakpointBroken`、`n_breakpoints`。
- `trigger` 支持 Dash 组件，设置为 `None` 可隐藏默认触发器。
- `classNames` 和 `styles` 支持 `root`、`body` 语义结构，也支持 `FunctionReference`。
- 默认持久化属性为 `persisted_props=["collapsed"]`，可通过 `persistence` 和 `persistence_type` 配置存储。
<!-- /locale -->

<!-- locale:en-us -->
## Dash adaptation

- Compose `Layout`, `Header`, `Content`, `Footer`, and `Sider` through `children`; their children may be any Dash components.
- `Layout.hasSider` is normally inferred. Set it explicitly for dynamically generated Siders or to avoid first-render style flicker.
- `Sider.collapsed` is a controlled property that Dash callbacks can read, write, and persist.
- Collapse changes update `collapseType` and `n_collapses`; responsive breakpoint changes update `breakpointBroken` and `n_breakpoints`.
- `trigger` accepts a Dash component; set it to `None` to hide the default trigger.
- `classNames` and `styles` support the `root` and `body` semantic elements or a `FunctionReference`.
- The default persisted property is `persisted_props=["collapsed"]`; configure storage with `persistence` and `persistence_type`.
<!-- /locale -->
