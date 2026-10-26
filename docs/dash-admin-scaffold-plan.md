# Dash Admin 脚手架架构与实施规划

> 调研日期：2026-10-13；本地参考项目与样式构建补充核对：2026-10-14；业务模块组织与移动端接入方案更新：2026-10-16；单应用 Callback 架构修订：2026-10-19。状态：架构提案，尚未实施。
> 目标：使用 Dash 与当前 `dash_antd_components` 构建 One-app, pure-Python, callback-driven 的管理后台；在一个 FastAPI 服务中运行一个 Dash 实例，保留移动端业务 API。
> 本文中的 `dash-admin`、`dash_admin_core`、CLI 和模块接口均为拟定名称；发布前核对包名可用性。示例目录属于未来独立项目，不是在当前组件仓库的 `docs/` 内新增应用或依赖项目。

## 1. 推荐结论与适用范围

采用 **一个 FastAPI 服务 + 一个 Dash 实例 + DAC 管理界面 + PostgreSQL + 共享 Python 业务服务** 的模块化单体。以 Python-Native Reactive Data App 方式组织界面：布局由 Python 定义，交互及组件状态转换由 Dash Callback 编排。首版完成登录、权限、用户管理和移动端 API 的真实业务链路，再抽取脚手架核心与生成模板。

“pure-Python”约束业务应用的页面、回调、规则和状态编排；框架内部仍可封装少量 clientside callback 处理首屏主题、拖拽等即时反馈，Tailwind CLI 在开发与构建阶段生成 CSS。浏览器即时反馈以最终业务状态同步给 Dash，不能成为独立的业务状态源。

面向后续 Android 与 HarmonyOS 应用，采用“一套业务后端、多个独立客户端”，客户端计划使用 **Qt 6.12、Qt Quick/QML、C++ 与 CMake**。DAC 负责通用 Dash 组件，Admin 层负责管理后台公共能力，业务项目负责领域规则和 API。各端共享业务规则、权限语义和 DTO 契约，不共享 ORM 对象、Dash 组件树或回调协议；Qt 的平台支持范围须经目标设备验证。

Dash 回调负责登录、导航、查询、表单和其他管理界面交互；FastAPI 提供移动端 API、健康检查与按需启用的文件传输接口。两者调用同一套业务服务，业务服务拥有授权、事务和审计边界。首版在一个 ASGI 应用内运行，不预建任务中心或独立 worker。

固定两条业务调用路径：`Dash / DAC → callbacks.py → services.py`，以及 `Qt Android / 鸿蒙 App → FastAPI /api/v1 → api.py → 同一 services.py`。优先复用 service，不让后台为统一接口而绕行本机 HTTP；同时从首个业务模块起保留面向客户端的 API，而不是上线 App 时再从回调中提取业务。

默认面向组织内部管理系统、运营平台、数据管理与分析后台。首版支持多用户、角色和部门，不宣称已经支持 SaaS 多租户。公开内容站、大量离线编辑和复杂协同编辑需单独评估交互模型。

### 1.1 关键架构决策

| 决策         | 推荐方案                                                   | 原因与升级边界                                               |
| ------------ | ---------------------------------------------------------- | ------------------------------------------------------------ |
| Dash 集成    | 原生 FastAPI backend                                       | 与当前仓库一致；兼容层集中管理                               |
| 应用形态     | 单 FastAPI 服务、单 Dash 实例、模块化单体                  | 登录与管理页共用一个应用，首版保留移动端业务 API             |
| 交互状态     | Python Dash Callback 驱动；必要的即时反馈封装在浏览器端    | 一个 Output 默认由一个回调维护，可信状态留在服务端           |
| 内部业务访问 | 回调直接调用 service                                       | 避免同进程 HTTP 往返；权限必须位于 service                   |
| 外部业务访问 | `/api/v1` 下的 FastAPI 路由                                | 提供稳定 DTO、OpenAPI 和版本契约                             |
| 数据库       | PostgreSQL、SQLAlchemy 2 Core 风格语句、`mapped_column`、Alembic | 首版统一模型声明、数据访问语法和迁移链                   |
| 身份会话     | 随机不透明 Cookie 会话 ID、PostgreSQL 存储会话             | 支持退出、禁用账号和权限变更后的失效；Redis 按需引入         |
| 权限         | 数据库角色授权 + 代码注册 permission code + 数据范围策略   | 同时约束页面、业务操作和可访问数据；首版不依赖策略引擎       |
| 页面组织     | 代码页面注册表 + 数据库菜单树                              | 路由执行由代码负责，导航结构与角色授权由数据库编排           |
| 样式资产     | 根目录 Tailwind 入口，CLI 输出至 Dash `assets/css`         | 开发时 watch，发布前构建并打包；浏览器不运行 Tailwind        |
| 重计算       | 先优化查询，再按需引入缓存、Background Callbacks 或 Celery | 首版没有离开页面后继续执行的持久任务要求                     |
| 实时更新     | 按需增加轮询、SSE 或 WebSocket                             | 每种传输均须验证身份、撤权与断线恢复                         |
| 目录组织     | `auth/`、`common/`、`extensions/` 与 `modules/<业务>/`     | 一个业务的 API、布局、回调和服务就近维护                     |
| 移动端接入   | Qt Quick/QML + C++；通过 `/api/v1` 使用同一业务服务        | Android 与鸿蒙分别构建、签名和验证；不调用 Dash 内部回调端点 |
| 分发升级     | 先稳定业务应用，再提炼小型核心包与模板                     | 第二个业务应用验证复用需求后再产品化                         |

这是针对本项目的设计建议；参考项目使用的具体实现不等于本项目必须沿用的技术选型。

## 2. 调研依据与参考项目取舍

### 2.1 已核对的项目快照

| 项目                                        | 调研快照                                   | 实际查看内容                                                                                                                             | 主要借鉴                                                                       |
| ------------------------------------------- | ------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| HogaStack/magic-dash                        | `701262f5934fc1d0a1e7f058207c534ffa6ba457` | README、目录树、FastAPI Pro 模板的 `server.py`、`configs/router_config.py`                                                               | CLI 模板生成、管理应用起点、请求级用户与路由组织                               |
| 本地 `../dash-admin`                        | 2026-10-14 工作区快照，无 Git 提交标识     | `package.json`、`tailwind.css`、`app.py`、`src/__init__.py`、`src/extensions/dash/__init__.py`、`src/pages`、`src/static/css/bundle.css` | Tailwind CLI 开发/构建脚本、根入口与应用工厂/扩展/页面分层、Dash 静态资源位置  |
| 本地 `../magic-dash-pro`                    | 2026-10-14 工作区快照，无 Git 提交标识     | `server.py`、`app.py`、`configs/router_config.py`、`views`、`callbacks`、`components`、`models`、`assets/css`                            | FastAPI 下的 Dash server 与页面/回调分层、登录及管理场景；识别重复路由配置风险 |
| fastapi-practices/fastapi-best-architecture | `e90b6f266cc545136a59cd3faf60610958dda44f` | README、目录树、`backend/core/registrar.py`、`backend/common/security/permission.py`                                                     | 服务分层、统一注册入口、权限与数据范围、插件扩展                               |
| 当前 dash-ant-design 仓库                   | 当前工作区，组件版本 `0.1.1`               | 根依赖配置、DAC 生成导出、docs 应用工厂、Dash 注册、路由与 API 模块                                                                      | 已有原生 FastAPI 集成、实际可用组件和工程约定                                  |

magic-dash 已提供 FastAPI 模板，因此不应以“Dash 只能运行在 Flask 上”为前提设计新项目。它的模板适合作为开发体验参考；本方案使用代码页面注册表管理可执行路由、数据库菜单树管理导航，避免菜单、有效路径和面包屑各自维护独立的路径清单。[项目介绍](https://github.com/HogaStack/magic-dash)、[已查看的 FastAPI 模板](https://github.com/HogaStack/magic-dash/blob/701262f5934fc1d0a1e7f058207c534ffa6ba457/magic_dash/templates/magic-dash-pro-fastapi/server.py)。

本地 `dash-admin` 的 `dev`/`build` 脚本通过 `@tailwindcss/cli` 将根目录 `tailwind.css` 生成到 `src/static/css/bundle.css`，Dash 用显式 `assets_folder` 提供该目录；`@custom-variant dark` 与 HTML 初始主题类配合。它使用 **Flask**、FAC、全局 Dash 实例，且同时留有 pnpm/npm 锁文件；新项目只借鉴样式构建和目录职责，不复制 Flask 扩展、全局实例或双锁文件。

本地 `magic-dash-pro` 将 FastAPI Dash 实例、根布局/回调、路由配置、业务视图和组件分开，`assets/css/{base,core,login}.css` 为手写样式而非 Tailwind CLI 产物。其菜单、有效路径、公开路径与侧栏展开配置分别维护；用户只保存单个 `user_role`，数据库权限组以 `all/include/exclude` 路径列表为核心，侧栏据此裁剪、根回调再次检查页面路径。这能限制页面入口，却不足以单独约束按钮操作、直接调用 Dash 回调及记录级数据访问。新项目借鉴分层和用例，不照搬多份路由清单、路径即权限或认证捷径。两份本地目录均无 Git 元数据，本文仅说明核对时状态，不把它们标作可追溯提交快照。

FBA 的 API/schema/service/crud/model 分层适合作为后端责任划分的依据。新项目进一步按业务模块聚合文件；请求对象在入口转换为业务上下文，以便同一个权限策略也能服务 Dash 回调和后台任务。[FBA 介绍](https://github.com/fastapi-practices/fastapi-best-architecture)、[权限实现参考](https://github.com/fastapi-practices/fastapi-best-architecture/blob/e90b6f266cc545136a59cd3faf60610958dda44f/backend/common/security/permission.py)。

### 2.2 与当前仓库的关系

- Python 安装分发名是 `dash-ant-design`，导入名是 `dash_antd_components`，本文简称 DAC。
- 当前组件包要求 `dash>=3.0.0`，构建基线为 React 18.3.1；新脚手架依赖 Dash 4 的 FastAPI 等能力，不能据组件最低版本推断脚手架支持 Dash 3。
- 当前 docs 依赖锁定 `dash[async,fastapi]==4.5.0rc2`（预发布版本）；原型优先使用这一实际基线，并冻结经过测试的依赖锁文件。
- Dash 官方文档将可选服务器后端列为 4.2 功能；可向 Dash 传入 FastAPI 实例，FastAPI 后端支持原生异步回调。[Server Backends](https://dash.plotly.com/server-backends)
- 当前 `docs/src/extensions/init_dash.py` 涉及 Dash 私有请求上下文函数、`_setup_server()` 和开发工具兼容补丁。脚手架需逐项验证必要性，并集中到兼容适配器，避免业务模块依赖这些实现。
- 当前 docs 已使用 Tailwind 4 CLI 从 `docs/src/resources/styles/tailwind.css` 生成 `docs/src/assets/css/bundle.css`；新模板沿用“源码入口与可发布 CSS 分开”的构建边界，不把 docs 的样式文件或构建依赖塞进 DAC 运行时。
- docs 示例中的进程内任务取消字典属于演示实现；若后续增加持久业务任务，须使用共享任务记录与取消状态。
- 新项目初期通过已发布 wheel 或经验证的构建产物依赖 DAC。组件库、脚手架核心和业务应用分别维护发布节奏。

## 3. 总体结构与请求流

```mermaid
flowchart TD
    B[浏览器：Dash 与 DAC] --> G[反向代理：TLS 与同域路由]
    X[Qt Android / 鸿蒙 App] --> G
    G --> A[FastAPI ASGI 应用]
    A --> M[可信身份与 PostgreSQL 会话]
    M --> D[单个 Dash：登录页、管理页与 Callback]
    M --> R[FastAPI /api/v1 与按需文件接口]
    D -->|进程内直接调用| S[共享 services.py：授权、校验、事务、审计]
    R --> S
    S --> DB[(PostgreSQL：受控 Session 与事务)]
```

### 3.1 统一业务入口

每个业务用例有显式输入 DTO、`ActorContext` 和事务范围。例如 `UserService.update(actor, command)`：

1. API 入口解析请求，Dash 入口解析组件事件，分别生成相同的 command。
2. 从可信会话生成 actor；客户端提交的用户、部门、租户字段不能替代 actor。
3. service 检查操作权限与目标对象范围，执行业务校验。
4. 在同一数据库事务内修改数据并写入审计记录，成功后提交。
5. API 转成 HTTP 响应；Dash 转成表格、字段错误与通知状态。

service 不返回 Dash 组件，不接收 FastAPI `Request`，也不导入 `dash.ctx`、页面 ID 或 `set_props`。service 接收可信 actor、DTO 和显式数据库 session；简单模块可直接使用 SQLAlchemy 2 的 Core 风格语句构造，不要求先建立 Repository 或 Unit of Work 类。数据访问使用 `select()`、`insert()`、`update()`、`delete()` 及 `AsyncSession.execute()` / `scalars()`，不用旧式 `Session.query()` 链式查询；模型声明统一使用 `Mapped[...]` 与 `mapped_column()`。查询重复或复杂度增长后，再增加模块内 `queries.py` 或 `repository.py`；这些查询函数不决定用户角色、不单独提交事务，缺少受控数据范围时默认拒绝。

首版回调直接调用模块公开的业务函数或服务对象，不预建 `LocalUserGateway`。确实需要独立部署时，再增加 HTTP 客户端适配；远程调用要携带可验证的用户委托凭据并在目标服务重新授权，不能信任普通请求头里的用户 ID。

`api.py` 与 `callbacks.py` 都是薄入口，不互相调用，不复制 SQL、权限判断、审计或状态流转规则。两者可以使用不同的展示字段，但应转换成相同业务 DTO。service 返回普通结果 DTO 或抛出框架无关业务异常，由 API 映射 HTTP 状态码，由回调映射 DAC 字段错误和通知。session 的创建与关闭由入口上下文管理，事务开始、提交和回滚由业务用例统一控制；API 和回调不得再次提交，也不得将 ORM 实体延迟到响应序列化时加载。

例如用户查询与修改的入口对应关系如下；函数名称仅表达拟定职责，不要求增加服务基类：

| 用例     | Dash / DAC 入口    | Qt 使用的 API                   | 唯一业务入口                                          |
| -------- | ------------------ | ------------------------------- | ----------------------------------------------------- |
| 查询用户 | 表格筛选与分页回调 | `GET /api/v1/users`             | `users.services.list_users(actor, query, session)`    |
| 查询详情 | 详情页回调         | `GET /api/v1/users/{user_id}`   | `users.services.get_user(actor, user_id, session)`    |
| 修改用户 | 表单提交回调       | `PATCH /api/v1/users/{user_id}` | `users.services.update_user(actor, command, session)` |

详情、统计、导出和后台任务也必须走受控业务入口，不能因不是表单写入就绕过数据范围检查。复合操作在一个顶层用例内协调事务，避免相互调用的 service 各自提交。

### 3.2 URL 与响应契约

| 路径                                       | 用途                                       | 访问策略                                 |
| ------------------------------------------ | ------------------------------------------ | ---------------------------------------- |
| `/login/`、`/admin/`                       | 同一个 Dash 实例的匿名登录页与受保护管理页 | 登录回调限流；管理布局不预装敏感数据     |
| `/_dash-update-component` 等 Dash 协议端点 | 登录与管理 Callback 共用入口               | 只放行最小匿名回调，其余按身份和用例授权 |
| `/api/v1/*`                                | 业务 API                                   | 身份认证 + service 授权                  |
| `/api/v1/files/*`                          | 按需添加上传与受控下载                     | 校验文件归属及操作权限                   |
| `/health/live`、`/health/ready`            | 存活与就绪                                 | 只返回必要状态                           |
| `/api/docs`、`/api/openapi.json`           | 开发接口文档                               | 生产关闭或限制管理员访问                 |

`/login/` 和 `/admin/` 是同一 Dash 实例下的页面路径，不是两个应用挂载点。工厂只创建一次 Dash，回调全部注册到该实例；Dash 的路由前缀和代理前缀与 Pages 路由分别处理。P0 验证 Pages、匿名登录回调及受保护布局在同一实例中的生命周期。

受保护 service 始终拒绝匿名调用，匿名布局只含登录壳。登录回调使用精确的匿名允许列表；不得为解决登录问题公开其他回调。权限检查不能只依赖路径，因为所有业务回调共用 Dash 协议端点。

登录表单通过 Python Callback 校验凭据并创建 PostgreSQL 会话，由 Dash 回调响应设置 HttpOnly Cookie，成功后导航至 `/admin/`；退出 Callback 撤销会话并清除 Cookie。Dash 4.4.1 的 FastAPI 回调响应适配器已有 Cookie 写入路径，但实际浏览器收到响应、跳转、退出、会话轮换和跨 worker 行为均需 P0 验证。密码不写入 Store，也不通过服务器端 HTTP 客户端代浏览器登录。

### 3.3 Qt Android 与鸿蒙客户端接入

移动端使用 `/api/v1` 的业务 API，不依赖管理菜单、Dash 组件 ID 或 `/_dash-update-component`。API 和 Dash 回调复用 `services.py` 中的授权、数据范围、事务与审计；新增 App 不要求先把模块化单体拆成微服务。

以 OpenAPI 和 Pydantic DTO 维护接口契约，约定分页、错误码、时间、金额、文件上传下载及幂等行为。为 Web 管理端与移动端分别设置身份客户端和允许权限；身份标识在后端映射为相同的 actor。Web 继续采用同域 Cookie 会话；原生 App 的身份方案独立设计，优先评估 OIDC/OAuth 授权码与 PKCE、短期访问令牌、可撤销刷新令牌和系统安全存储，不要求 App 复用浏览器 Cookie 桥接。

Qt 客户端以 Qt Quick/QML 实现触控界面，以 C++ 实现网络、状态模型与平台适配，使用 CMake 管理构建。Python 继续运行于服务端；不以在手机中嵌入 Python/Dash、Qt Widgets 桌面界面或 WebView 后台作为默认移动方案。Android 与鸿蒙共用可移植客户端代码，但权限申请、凭据存储、扫码、推送、文件选择和后台运行等能力通过各自平台适配实现，不假定 Qt 模块和第三方插件在两端完全对等。

截至本次核对，Qt 6.12 发布公告称 HarmonyOS 为正式支持的 LTS 平台，但 Qt 6.12 平台文档仍注明技术预览，并列出 HarmonyOS 6.1.0 / API 23 起、`arm64-v8a` 等配置。因此本计划采用 Qt 路线，**不将其等同于覆盖所有鸿蒙版本或已具备生产验证**；冻结具体 Qt 补丁版本、SDK、编译工具链和真机系统矩阵，在交付前核对支持状态差异。[Qt 6.12 发布公告](https://www.qt.io/blog/qt-6.12-released)、[Qt for HarmonyOS](https://doc.qt.io/qt-6/harmonyos.html)

Android 使用独立构建、签名与发布配置；鸿蒙验证 HAP 构建、签名、安装及 DevEco 工具链流程。首个双端原型必须覆盖登录、分页列表、详情、表单修改、上传下载、令牌过期和应用前后台切换；扫码、推送等业务必需能力也须在选型阶段完成真机验证。PySide 不作为本方案的默认移动运行时；如后续希望使用，需另行证明双端部署链路，不由 Qt C++ 的平台支持推断 Python 绑定具有相同能力。

共享资产包括权限码、API schema、业务枚举和语义化设计 token，不是 Python service 源码在客户端的再次实现。Qt 只负责交互校验和本地状态，最终权限、数据范围与业务决策仍在服务端。DTO 通过 JSON 传输，金额和大整数采用明确的无损编码约定，时间携带时区；OpenAPI 客户端生成须先验证所选工具对本项目 schema 的兼容性，也可维护小型手写网络适配层。客户端统一处理超时、取消、分页、401/403/409 和错误关联 ID；读取可受控重试，写入不能无条件自动重试，需幂等键或明确的冲突处理。

令牌仅经 HTTPS 发送，不放在 QML 源码、普通配置文件或日志中。访问令牌尽量仅保留在内存，刷新令牌由双端安全存储适配器管理；并发 401 合并为一次刷新，退出和撤权清除会话及用户缓存。原生应用不保存客户端密钥，不通过忽略 TLS 错误解决连通问题。默认在线工作，仅缓存必要展示数据；离线写入、同步队列及冲突解决在确有业务需求时另立设计。

### 3.4 API 作为持续维护的客户端契约

每个对客户端开放的用例随 service 同时交付 `/api/v1` 路由、请求/响应 schema、错误语义与契约测试。后台专用运维能力可按权限不向 App 开放，但不得因此复制另一套 App 业务实现。API 不接受组件 props 或回调 ID，响应不包含 Dash 布局；文件和任务使用受控资源 ID 与状态 DTO。

Web Cookie 会话与 App 令牌分别验证，再构造统一 actor；身份来源可以不同，但账号禁用、权限撤销和数据范围规则必须一致。API 文档受限不替代 API 自身认证。已发布客户端可能滞后升级，`/api/v1` 内优先兼容性增加字段；删除字段、改变含义或分页语义需迁移窗口，必要时引入新版本，不随后台页面调整直接破坏客户端。

## 4. 应用工厂、异步与依赖管理

推荐工厂入口 `create_app(settings=None)`，返回 FastAPI 应用。工厂完成配置校验、模块解析、移动端 API 注册、单 Dash 实例初始化与回调注册；`app.py` 导出 `server = create_app()`，将 Dash 实例保存在 `server.state.dash`。数据库连接池由 lifespan 创建和关闭；Redis、HTTP 客户端仅在相应能力启用时初始化。资源实际属于每个 ASGI worker；容量计算须考虑 worker 数量。[FastAPI lifespan](https://fastapi.tiangolo.com/advanced/events/)

FastAPI 的 `Depends` 用于其路由依赖解析；普通 Dash 回调调用 service 时不会自动获得这套注入。提供项目自己的轻量 `callback_context()` 异步上下文管理器，显式取得 actor 和数据库 session。首版使用普通函数、构造参数与应用状态传递依赖，不预建通用服务容器。

上下文桥接优先采用项目自己的 ASGI 中间件和 `ContextVar`，每个请求在 `finally` 中 reset token。P0 验证中间件顺序、异步回调与同步线程执行时的传播行为。若确需 Dash 私有访问函数，限制在 `extensions/dash_backend.py`，建立固定版本契约测试。

I/O 型业务回调使用 `async def`，数据库和网络也使用异步驱动。CPU 重计算先减少重复查询和数据传输，再按需使用缓存或 Dash Background Callbacks；需要独立可靠执行时才增加 Celery worker。同步库调用显式隔离至受限线程池，不能直接阻塞事件循环。

SQLAlchemy `AsyncSession` 不跨并发任务共享。一个业务事务使用一个 session；`asyncio.gather()` 内独立工作须各自创建 session，若要求原子性则按同一事务串行操作。响应前生成 DTO，避免序列化阶段触发 ORM 隐式查询。[SQLAlchemy 并发说明](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html#using-asyncsession-with-concurrent-tasks)

工厂可在测试中重复创建，不在 import 阶段连接数据库、不自动建表、不在每个 web worker 启动时跑迁移或启动定时调度器。

## 5. 建议目录与模块契约

### 5.1 生成的业务项目

```text
my-admin/
├── app.py                    # server = create_app()；ASGI 导出与本地开发入口
├── pyproject.toml
├── uv.lock
├── package.json              # 仅样式构建工具，不放 DAC 运行依赖
├── pnpm-lock.yaml            # JS 只保留一个锁文件
├── tailwind.css              # Tailwind 4 输入、主题变体和少量全局样式
├── .env.example
├── scaffold.lock.json        # 模板版本、核心版本与生成参数
├── src/
│   ├── __init__.py           # create_app；创建一个 FastAPI 和一个 Dash 实例
│   ├── config.py             # Pydantic Settings
│   ├── extensions/           # 数据库及单个 Dash 实例的初始化
│   │   ├── dash.py
│   │   ├── db.py
│   │   └── sessions.py       # PostgreSQL 会话读写
│   ├── auth/                 # 登录与可信身份上下文
│   │   ├── schemas.py
│   │   ├── services.py
│   │   ├── layout.py
│   │   ├── callbacks.py
│   │   └── ids.py
│   ├── common/               # 已被多个模块使用的公共能力
│   │   ├── layout.py         # 后台外壳、状态页和布局工厂
│   │   ├── navigation.py     # 页面规范与菜单/面包屑投影
│   │   ├── callbacks.py      # 外壳导航、主题等回调
│   │   ├── permissions.py    # 授权与数据范围的公共约定
│   │   ├── errors.py
│   │   └── ids.py
│   └── modules/
│       ├── __init__.py       # 显式模块清单与统一注册入口
│       ├── users/
│       │   ├── __init__.py    # 页面/API/回调的注册入口
│       │   ├── ids.py         # 本业务页面及回调的组件 ID
│       │   ├── models.py
│       │   ├── schemas.py
│       │   ├── services.py
│       │   ├── permissions.py
│       │   ├── api.py
│       │   ├── layout.py
│       │   └── callbacks.py
│       ├── roles/
│       ├── departments/
│       ├── audit/
│       └── inventory/        # 完整业务示范模块
├── assets/                  # 显式设为 Dash assets_folder
│   └── css/bundle.css        # Tailwind CLI 生成
├── migrations/
├── tests/{unit,integration,browser,contracts}/
├── deploy/
│   ├── Dockerfile
│   └── compose.yaml
└── docs/{architecture,development,upgrade}/
```

沿用本地 `dash-admin` 的 `app.py`、`src/__init__.py` 和 `extensions/` 命名习惯，业务统一聚合在 `modules/<name>/`；不再分别建立全局业务 `pages/`、`callbacks/`、`models/` 目录。`auth/` 管理登录和身份会话，`modules/users/` 管理用户资料及用户管理用例；公共授权机制放在 `common/permissions.py`，业务权限定义放在对应模块。

`app.py` 导出 ASGI 应用与本地运行入口，`src/__init__.py` 负责工厂和注册顺序。目录是职责示意，不一次性生成所有空文件；仅有复杂查询时新增 `queries.py` 或 `repository.py`，单文件过大时才将 `layout.py`、`callbacks.py` 拆为模块内的同名包。按需增加 `extensions/cache.py`、`extensions/storage.py`、`extensions/jobs.py`；需要 Dash 私有 API 时才增加 `extensions/dash_backend.py`。

组件 ID 放在所属 `auth/ids.py`、`common/ids.py` 或 `modules/<name>/ids.py`，由统一辅助函数组合模块、页面和角色，布局与回调引用同一声明，不手写重复字符串。不设泛用 `constants/` 目录；Dash args grouping 负责回调参数和结果命名，具体规则见 6.2。

首版业务项目以容器部署，根目录 `assets/` 与 `src/` 一同进入构建产物。在 `extensions/dash.py` 中从项目根路径解析绝对 `assets_folder`，不依赖当前工作目录；验证根路径、`/admin/` 与代理前缀下的 CSS、JS、字体加载。以后将 Admin 公共能力提炼为 Python 包时，包自身的静态资源放到包内并声明 package-data，生成项目的 Tailwind 产物仍属于该项目。开发时 watch 输入 CSS 和 Python class 来源，不在请求或工厂初始化时运行 Tailwind。

### 5.2 模块最小声明

首版使用 `modules/__init__.py` 中的显式模块清单。每个模块公开 `pages`、`permissions`、面向移动客户端的 `api_router` 和 `register_callbacks(app)`，无相关能力时可省略；统一注册函数顺序加载，检查重复路由、页面键、组件 ID 和未注册权限码。`app` 始终指同一个 Dash 实例；不要求每个模块实现版本号、依赖图、任务插件或迁移描述对象。

需要类型约束时，用一个小型 `ModuleSpec` 数据类承载上述注册信息；确有第三方模块或依赖排序需求后，再增加 `version`、`requires` 等字段。启动后冻结路由和回调集合；角色调整只改变可见性与授权，不按用户动态注册回调。数据库迁移继续使用同一 Alembic 迁移链。

模块间调用公开 service 或发布业务事件；不得直接查询另一个模块的私有 ORM 模型。初期使用显式模块清单，插件包稳定后才支持受信任的 Python entry points。安装插件视为部署操作，不提供在线上传并执行任意 Python 包的管理按钮。

核心包只收纳稳定能力：应用组合、身份上下文、权限契约、页面规范、DAC 公共布局、错误适配、基础测试工具。业务特有 ORM 模型和流程留在生成项目。

### 5.3 单个业务的实现顺序

以库存模块为例，先定义 `schemas.py` 的查询和写入 DTO，再实现 `models.py`、迁移及 `services.py` 中的用例，随后接入 `api.py`、`layout.py` 和 `callbacks.py`。API 与回调分别做传输层转换，调用同一业务入口。将授权、事务和审计作为服务测试的主要对象，再验证页面与 API 结果一致。

小模块可从 `services.py`、`layout.py`、`callbacks.py` 开始，按能力补齐其他文件。公共代码仅在多个模块实际复用后移入 `common/`；不为了目录对称引入空层，也不让 `common/` 收纳用户或库存特有规则。

### 5.4 Qt 客户端独立目录

客户端建议独立仓库与发布节奏，不引入 Python 后端依赖；以 OpenAPI 契约和联调环境连接后台。目录同样保持简单，按业务组织，不复制服务端 ORM 或权限实现：

```text
my-admin-app/
├── CMakeLists.txt
├── CMakePresets.json         # 公共构建预设，不提交本机路径或签名秘密
├── src/
│   ├── main.cpp
│   ├── common/              # 网络客户端、会话、错误与共享 UI
│   └── modules/
│       ├── users/           # QML 页面、展示模型与 API 适配
│       └── inventory/
├── platforms/
│   ├── android/             # 平台权限、打包与原生桥接
│   └── harmonyos/
├── tests/
└── docs/
```

构建预设、平台清单和 Qt QML 模块配置在原型验证后确定，不将该示意目录当作已经可运行的 Qt 模板。客户端 API 适配层只转换 HTTP/JSON 和展示模型，不承担后台 service 的业务规则。通用 C++/QML 代码共享，平台实现保留窄接口，签名凭据交由独立安全配置或 CI 管理。

## 6. Dash 页面、回调与状态最佳实践

### 6.1 路由与菜单统一

`PageSpec` 是代码注册的可执行页面清单，定义稳定 `key`、`path` 或 `path_template`、页面权限码、`layout_factory` 与 `shell`（`admin` 或 `standalone`）；默认标题和图标可作为数据库尚未配置时的回退值。通过适配器生成 Dash Pages 注册与路由匹配，数据库不保存任意 Python 导入路径或页面工厂。Dash Pages 提供页面注册和页面容器，项目层负责授权与导航规则。[Dash Pages](https://dash.plotly.com/urls)

本地 `magic-dash-pro` 将菜单、有效路径、公开路径和展开项分别列在 `RouterConfig` 中，根回调再执行授权；它验证了多种页面形态的需求，但不应成为模板的四份配置源。若 P0 发现 Dash Pages 与认证不兼容，改用自有路由适配器也必须使用同一个 `PageSpec` 注册表匹配路径和执行页面授权，不得另建有效路径清单。

数据库 `MenuItem` 才是导航树的权威来源：保存稳定 `key`、`parent_id`、`kind`（目录、页面或外链）、`page_key`/受控 `href`、标题翻译键、图标、排序、启用及显示状态。页面项只引用已注册的 `PageSpec.key`；目录可任意分层，未挂菜单的页面仍可通过受控深链访问。菜单的标题、顺序和父子关系由数据库决定，面包屑优先从可见菜单祖先生成；无菜单页面使用 `PageSpec` 的默认标题。新增数据库菜单项不需要部署 Python 代码，但新增页面实现和 permission code 必须经过代码注册与部署。外链限制协议和目标，禁止数据库配置可执行代码或未经校验的 URL。首次部署用幂等种子初始化系统菜单；后续迁移不覆盖管理员编辑的标题、层级和排序。

菜单查询按当前 actor 的有效权限过滤叶子项，再保留有可见后代的目录；只隐藏菜单不能阻止深链访问，路由仍须单独授权。导航、`selectedKeys`、`openKeys` 和面包屑由数据库菜单树与当前 `dcc.Location` 共同投影，避免在 Python 中维护第二棵菜单树。

将参考项目的四类路由场景作为同一页面清单的验收用例，而非四套导航实现：

| 场景 | 页面清单与 URL 规则 | Dash / DAC 实现 |
| --- | --- | --- |
| 子菜单演示 | 数据库 `parent_id` 定义菜单层级，叶子项引用稳定的 `PageSpec.key` | `Menu.items` 嵌套 `children`，链接使用 `href`；由 `dcc.Location.pathname` 同步 `selectedKeys`、`openKeys`、面包屑和活动正文，浏览器前进/后退也必须同步。 |
| 独立页面渲染入口 | 为固定路径登记不带管理骨架的页面；入口页本身仍在骨架内 | `Link(target="_blank")` 可打开新标签页；顶层路由对目标路径直接渲染独立布局，不挂载侧栏和页签，但仍执行登录与页面授权。 |
| 独立通配页面 | 为动态路径登记 `path_template` 或等价匹配规则，并关联同一页面权限 | 先完整匹配路径并校验参数，再将路径变量传给独立布局工厂；不能因匹配通配规则而绕过授权或接受任意未登记路径。 |
| URL 参数提取 | 路径标识页面，查询参数表示该页面的筛选或展示状态 | 将 `dcc.Location.search`（必要时为 `hash`）纳入路由输入，使用结构化解析并保留重复参数；同一路径仅查询参数变化时也更新相关页面状态。 |

`Menu` 和 `Link` 只负责发起导航，`dcc.Location` 是当前 URL 的输入源，Callback 决定页面与布局。管理骨架应在普通站内导航时保持挂载，仅替换活动正文；不要依赖浏览器历史事件的 `trigger == "load"` 判定是否重建骨架。路径匹配、查询参数校验及页面授权集中在路由适配层，不让菜单可见性充当访问控制。

页面按需构建布局；回调在启动时完整注册。页面布局工厂不做隐式全表查询、不在无请求的验证阶段要求登录。敏感数据只在带 actor 的查询服务中读取。

路径参数、查询参数必须经过 DTO 校验。数据库菜单编辑须校验父子环、重复键、页面引用、外链协议与排序约束；停用菜单不自动撤销页面或操作权限，撤权必须修改角色授权。

首版采用“单个活动页面 + 页签导航记录”：`Tabs.items` 记录已访问页，切换时重建活动页面，按命名空间恢复必要筛选状态。不要同时保留所有页面布局，以免重复 ID、后台轮询和隐藏回调不断累积。后续确需保留草稿时按页面显式启用。

### 6.2 回调设计约定

- ID 统一带模块和页面前缀；可重复业务面板使用字典 ID，如 `{"module":"inventory","page":"list","role":"edit","key":"123"}`。
- 简单固定页面使用明确字符串 ID；动态行操作与可重复表单才使用 pattern matching。
- 回调默认使用 Dash 的 flexible callback signatures，以 `inputs={...}`、`state={...}` 和 `output={...}` 按语义命名依赖；函数参数和返回字典的键与声明一致。参数名表达业务含义，不用 `input1`、`output1` 或位置顺序承载语义。组件 ID 仍由所属页面/业务模块的 `ids.py` 定义；参数分组不替代 ID 命名和跨布局唯一性校验。
- 回调保持一个明确用途：读取状态、校验输入、调用用例、映射结果；业务规则进入 service。
- 同一 Output 默认由一个回调维护，通过 `ctx.triggered_id` 分派相关事件。仅在写入互不冲突且有测试时使用重复 Output。
- 写操作设置 `prevent_initial_call`，提交阶段禁用按钮；服务端仍使用幂等键或乐观锁处理重试与重复点击。
- 局部更新按需使用 `Patch`；主题、菜单折叠等纯 UI 操作优先 clientside callback。
- 登录、导航、查询、写入及受控组件状态由 Python Callback 编排；浏览器端只负责即时视觉反馈，最终业务结果同步给 Dash。
- 搜索设置防抖与查询版本；连续查询的返回结果需与当前查询版本匹配，避免较慢旧请求覆盖新结果。
- `running` 只用于局部反馈；路由切换、组件卸载、异常时要保证可恢复状态，不能承担事务正确性。
- 动态布局尽量提供有效的验证布局或契约测试；启用 `suppress_callback_exceptions` 时仍校验 ID 和 props。
- 所有组件 props 和事件结果保持 JSON 安全，不向客户端发送 ORM 对象、函数或数据库连接。

### 6.3 状态归属

| 状态                   | 保存位置                                | 规则                                               |
| ---------------------- | --------------------------------------- | -------------------------------------------------- |
| 主题、语言、侧栏展开   | 浏览器 persistence / 小型 Store         | 非敏感数据，加 schema 版本                         |
| 筛选、页码、排序       | URL query 与页面 Store                  | 规定 URL 为可分享查询来源，避免双向更新循环        |
| 登录身份、账号状态     | PostgreSQL 会话 + 用户表                | 每次业务调用建立可信 actor；Cookie 只持有不透明 ID |
| 角色权限与数据范围     | PostgreSQL；缓存按需启用                | 权限版本变化后失效                                 |
| 查询结果缓存           | 按需引入的共享缓存                      | 键包含用户或数据范围指纹、参数和版本               |
| 后台计算结果           | Background Callback manager；按需持久化 | 页面计算与长期业务任务分开设计                     |
| 大表、完整数据集、密钥 | 服务端                                  | 不放在 `dcc.Store` 或组件隐藏属性                  |

浏览器 Store 的任何值都可被修改。退出或切换账号必须清除用户范围的持久化状态。多 worker 下不使用可变全局变量存放用户筛选、权限或任务进度。[Dash 状态与多进程说明](https://dash.plotly.com/sharing-data-between-callbacks)

## 7. DAC 界面体系与组件边界

### 7.1 当前组件映射

下表依据当前生成导出核对组件名称；事件字段与受控 props 在实现时以安装版本的 Python 类型、元数据及浏览器行为为准。

| 后台能力     | 当前 DAC 组件                                                   | 实施重点                                 |
| ------------ | --------------------------------------------------------------- | ---------------------------------------- |
| 应用外壳     | `ConfigProvider`、`App`、`Layout`、`Header`、`Sider`、`Content` | 主题、语言、导航和通知统一               |
| 导航与多页签 | `Menu`、`Breadcrumb`、`Tabs`                                    | 使用 `items`；稳定页面键                 |
| 查询与编辑   | `Form`、`FormItem`、`Input`、`Select`、`DateRangePicker`        | 客户端体验校验 + Pydantic 服务端校验     |
| 列表与详情   | `Table`、`Pagination`、`Descriptions`                           | 服务端分页、排序白名单、字段裁剪         |
| 操作反馈     | `Modal`、`Drawer`、`Popconfirm`、`Message`、`Notification`      | 防重复提交、字段错误与失败恢复           |
| 权限与组织   | `Tree`、`TreeSelect`、`Transfer`                                | Tree 使用 `treeData`，授权树与部门树分开 |
| 数据分析     | `Chart`、`Sheet`、`Statistic`                                   | 先聚合后传输、按需加载、遵循主题 token   |
| 文件与任务   | `Upload`、`UploadDragger`、`Progress`                           | 自定义受控上传接口和持久任务状态         |
| 内容与帮助   | `Markdown`、`Highlight`                                         | Markdown 展示说明；Highlight 展示代码    |
| 加载与错误   | `Skeleton`、`Spin`、`Result`、`Alert`                           | 空态、无权限、错误态分别设计             |

不沿用已移除的 `G2`、`S2`、`Prism` 名称；采用 `Chart`、`Sheet`、`Highlight`。不把 React Ant Design 的函数 props 直接抄成 Python 接口；需要浏览器函数时使用组件库已支持的命名函数机制，函数资源由项目构建发布。

### 7.2 提供少量业务组合组件

首版从真实页面抽取 `AdminShell`、`PageHeader`、`QueryBar`、`CrudTable`、`EditDrawer`、`PermissionAction` 等 Python 工厂函数或配置对象。`TaskPanel` 等任务组合待实际需要后台任务时再提炼；这些名称属于脚手架组合层，不是现有 DAC 导出。

每个组合保留原始 DAC props 扩展入口。`PermissionAction` 只控制显示，不能替代 service 授权。先写好用户管理和库存示范页，再提炼共同部分，避免先造通用低代码页面引擎。

服务端表格统一 DTO：`page`、`page_size`、`sort`、`filters`；结果为 `items`、`total`、`page`、`page_size`。`rowKey` 使用稳定业务 ID。排序字段与过滤运算符采用白名单；数据库字段名称不直接由客户端拼接。

## 8. 认证、授权与 Dash 协议保护

### 8.1 会话与登录

默认同域部署，使用安全随机会话 ID；PostgreSQL 保存会话的用户 ID、创建时间、绝对期限、空闲期限及权限版本。登录后轮换 ID，退出撤销会话，禁用账号或修改密码使相关会话失效。生产 Cookie 设置 `HttpOnly`、`Secure`、合适的 `SameSite`，覆盖 Dash 页面与协议端点；移动端令牌独立校验。

密码采用成熟库的 Argon2id 实现；配置登录失败限流、统一失败提示和首次管理员创建命令。管理员凭据由部署人员输入，模板不得内置生产默认密码。后续通过 `IdentityProvider` 接口接入 OIDC/企业 SSO，身份认证与内部角色授权保持独立。

所有 Cookie 认证的写请求，包括 Dash 回调 POST，需做 CSRF 防护。P0 实现并验证同源 Origin/Referer 校验、严格的请求内容类型策略和会话绑定的 CSRF token；最小浏览器适配层为 Dash 请求附加必要验证数据。明确缺失 Origin 的合法客户端策略，不以 `SameSite` 代替完整验证。

### 8.2 三层权限

| 层级       | 例子                                     | 实际执行位置                      |
| ---------- | ---------------------------------------- | --------------------------------- |
| 页面可见性 | 用户管理菜单可见                         | 数据库菜单投影 + 页面路由授权     |
| 操作权限   | `system:user:read`、`system:user:update` | service 强制执行；UI 提前反馈     |
| 数据范围   | 仅本人、所属部门、部门子树、自定义部门   | service 约束的 SQL 查询与写入条件 |

`Permission` 仅由代码注册的 permission code 集合同步，角色与权限的关联由数据库配置；菜单表不代替权限表，操作权限不要求有对应菜单。页面权限码可复用该页面的读取权限，特殊页面使用独立 `page:*` 权限。数据库中的未知、停用或已从代码移除的权限码不得放行，迁移时报告悬空授权。角色可聚合允许权限，首版不引入复杂 allow/deny 优先级，也不让 `include/exclude` 路径规则与 permission code 并存。匿名默认拒绝，只有显式声明的公开页面和登录用例例外。

统一 `AuthorizationService` 提供 `require_permission(actor, code)` 和针对具体资源/动作的 `scope_query(actor, resource, action, statement)` 等窄接口。页面入口、Dash Callback、API、导出与后台任务都使用它；菜单与 `PermissionAction` 只消费同一决策结果作显示，不承担最终授权。身份必须由可信会话或令牌建立，不能根据客户端 Store、菜单项或回调请求参数提升权限。登录后会话与缓存不长期冻结角色列表；角色变更、账号禁用和部门调整递增权限版本，跨 worker 重新读取或失效，撤权测试要覆盖正在打开的页面。

数据范围按资源声明 `owner_id`、`department_id` 等归属字段，并明确 `all/self/department/department_tree/custom_departments` 的组合规则；多角色范围合并必须先定义语义，不能从 UI 菜单推断。空数据范围表示没有访问权；跨部门访问必须明确授权。使用 SQLAlchemy 表达式在数据库查询阶段施加条件，不拼接权限 SQL 字符串，也不在查询完成后过滤结果。读取详情、分页总数、统计、导出、批量修改均使用同一范围策略；记录级特殊规则放在该资源的 service，不做全局任意表达式引擎。[RuoYi 数据权限参考](https://doc.ruoyi.vip/ruoyi-vue/document/htsc.html)、[OWASP 授权原则](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

更新与删除将数据范围及记录版本写入 SQL 条件，避免“先查后改”期间越权或覆盖。管理员不能通过普通用户编辑接口提高自身权限；授权操作使用独立用例，并防止删除或禁用最后一个有效超级管理员。

### 8.2.1 Casbin 的采用边界

首版不引入 Casbin：单应用、角色权限码和固定数据范围由 SQLAlchemy 关系表及上述授权服务即可表达，减少策略表与业务授权表双写、策略同步及撤权延迟。保留授权服务接口作为将来的替换边界；当出现真实的多租户域、角色继承、复杂对象属性规则，或多个独立服务需要共享同一策略决策时，再评估 Casbin 的 RBAC with domains/ABAC 模型。[Casbin RBAC with domains](https://casbin.apache.org/docs/rbac-with-domains/)、[Casbin ABAC](https://casbin.apache.org/docs/abac/)

引入时须先指定唯一的策略事实来源、数据库 adapter、多 worker 策略刷新/版本机制、默认拒绝及冲突语义；并证明 Dash 和 API 通过同一授权接口得到相同结果。Casbin 只负责决策，不生成菜单，也不自动为 SQLAlchemy 查询添加数据范围条件；后者仍由业务资源的受控查询实现。未实现 tenant 全链路隔离前，不以 Casbin domain 参数宣称支持多租户。

### 8.3 Dash 特有的保护面

Dash 业务操作常共享 `/_dash-update-component` 入口，不能仅按 URL 判断“查看用户”或“删除用户”。每个操作进入 service 后重新授权；不信任客户端回调标识、Output、Store 权限值或用户 ID。

保护范围包括 `/admin/` 页面、布局 JSON、依赖描述、共用的回调端点及未来启用的实时连接。`/login/` 只暴露最小匿名布局和登录回调；公开组件静态资源可放行，敏感数据不能预先进入公共布局或 assets。生产默认关闭开发工具和 MCP。

普通页面请求未登录时可以跳转登录页。Dash 回调请求不可简单返回 HTML 登录页面：中间件只放行精确的匿名登录回调，其余未授权请求返回明确 401，最小客户端适配识别并导航；service 层的会话失效也映射为可识别状态。过期会话、失效 CSRF 与 403 分别处理，避免无限刷新。该行为必须完成真实浏览器测试后才能作为模板默认实现。

## 9. 数据模型、事务与审计

首版核心模型建议：`User`、`Role`、`Permission`、`UserRole`、`RolePermission`、`MenuItem`、`Department`、`UserDepartment`、`RoleDataScope`、`AuditEvent`。文件与后台任务进入下一阶段再加入 `FileObject`、`Job`。权限定义由代码同步，菜单结构、角色授权和用户角色关联由数据库保存。`MenuItem.page_key` 引用代码注册键而非数据库外键；启动时校验引用并明确处理失效项。菜单主键/父键、权限码和角色关联设唯一约束及必要索引；部门树和菜单树都禁止环。页面引用可以一对多，但同一路由的菜单选中项需有确定规则。

模型采用 SQLAlchemy 2 声明式映射：字段以 `Mapped[T]` 标注并用 `mapped_column()` 定义，约束和索引显式声明；不在声明式模型中使用旧式 `Column()` 字段写法。业务查询和写入统一构造 Core 风格的 `select()`、`insert()`、`update()`、`delete()` 语句，通过受控 `AsyncSession` 执行；可引用映射类及其字段构造表达式，需纯 Core 表语义时使用对应 `__table__`。批量写入须核对 ORM 映射属性键与表列名的差异；带数据范围、版本条件的修改和删除在语句执行后检查受影响行数，再决定冲突或拒绝结果。

用户可属于多个部门，并标记主部门；部门树禁止环。业务资源明确选择 `owner_id`、`department_id` 等归属字段。每类资源声明数据范围如何计算，不把用户组织关系直接等同于全部业务可见范围。

统一 UTC 时间、数据库约束和索引；金额使用 Decimal，在 JSON 中约定精度安全的表示。可编辑实体增加 `version` 做乐观并发控制；表单带旧版本提交，冲突反馈“记录已变化，请重新加载”。

审计在业务用例层记录 actor、动作、对象、结果、脱敏差异和 request ID。成功操作的审计与业务写入在同一事务内；失败或拒绝记录使用独立日志通道。普通 HTTP 访问日志无法表达某次 Dash 回调真正修改了什么。

涉及“数据库提交后必须发送任务/事件”的流程采用 outbox 或持久补偿扫描，处理提交成功但消息未发出的情况。缓存失效也以提交成功为前提；权限撤销采用权限版本检查，不能只依赖一次可能丢失的 Pub/Sub 通知。

Alembic 是唯一生产 schema 迁移入口。迁移由部署 job 单次执行，种子数据命令必须幂等。SQLite 可作为可选演示模式，生产和 CI 集成测试使用 PostgreSQL，不承诺无成本切换所有数据库。

## 10. 长任务、文件与实时能力

### 10.1 任务生命周期

首版短业务操作由普通 Dash Callback 完成；没有离开页面后仍需持续运行的业务任务。先测量重复查询、响应大小和 CPU 耗时，再选择共享缓存或 Dash Background Callbacks。Background Callback 仍由 Dash 驱动，耗时任务不得阻塞 Web worker；生产部署时需验证所选 manager 在多 worker 下的共享状态和清理机制。[Dash Background Callbacks](https://dash.plotly.com/background-callbacks)

只有实际出现跨页面、跨重启、可审计的持久业务任务时，才增加 `JobService`、数据库任务记录和独立 worker，并定义 `queued → running → succeeded / failed / cancelled` 状态与受控重试。任务消息只含 ID、参数和必要身份引用，不序列化请求对象、数据库 session 或用户 Cookie；执行时重建 actor 并再次授权。

若需要队列，优先验证 Celery 作为 Background Callback manager 或持久任务 worker 的适配性；两类任务的生命周期和结果语义仍须区分。async service 的 worker 适配器为自己的执行循环管理连接池，不能复用 Web 进程的异步资源。队列按可能重复交付设计，操作幂等。

持久任务 UI 引入时，再使用 Callback 查询有权查看的任务状态，页面卸载停止轮询，采用退避与并发限制。取消是服务端可观察的协作协议；已提交的业务结果不会因浏览器关闭而自动回滚。

缓存需包含权限范围、查询参数和数据版本，撤权或数据变更后失效；不能通过缓存绕开 service 授权。Background Callback 的结果也须在返回给当前用户时检查会话与权限，防止过期结果或跨用户数据泄漏。

### 10.2 文件处理

有文件业务时，上传经 FastAPI 流式处理或受控对象存储上传；校验大小、类型、文件名和归属。上传内容不以大块 base64 在回调间传递。服务端生成存储键，文件不直接暴露在 Dash assets 下。

下载按权限签发短期地址或由受控接口输出；每次签发重新授权。若导出需要持久任务，记录过滤参数与数据范围版本，并在执行和下载时重新确认权限。CSV 导出处理公式注入，临时文件设置清理期限。

### 10.3 实时升级路径

单向进度和通知优先评估 SSE + `dac.EventSource`；需要交互式持续回调时评估 Dash 原生 WebSocket callbacks。`dac.SocketIO` 是另一种协议适配，不等同于原生 WebSocket，不默认同时启用。[Dash WebSocket Callbacks](https://dash.plotly.com/websocket-callbacks)

实时能力上线前验证连接身份、Origin、重连、会话到期、撤权、多 worker 消息路由、代理超时和客户端卸载。长期连接不能只在握手时检查一次权限；身份上下文传播另设测试，不直接假定与 HTTP 回调一致。

### 10.4 Dash MCP 按需接入

首版 `enable_mcp=False`。需要 Agent 工具时，在同一个 Dash 实例启用 MCP，以 `configure_mcp_server(include_callbacks=False, include_layout=False, include_clientside_callbacks=False, include_pages=False)` 关闭默认公开内容，只给审查过的 Callback 显式设置 `mcp_enabled=True`。Dash MCP 默认会公开所有 Callback，不能仅打开 `enable_mcp` 就投入生产。[Dash MCP Callback 文档](https://dash.plotly.com/dash-mcp/callbacks)

暴露工具前验证 MCP 请求身份如何映射为可信 actor；工具不得依赖浏览器 Cookie、未签名 Store 或页面内的隐含状态。查询工具仍走同一 service 授权与数据范围；写入工具需单独定义授权、确认、幂等和审计。MCP 是现有 Python 用例的可选入口，不替代浏览器交互 Callback 或移动端 `/api/v1`。

## 11. 工程化、配置与部署

应用使用独立 `pyproject.toml`、`uv.lock` 与 Python 3.13 基线。这是新项目的约束，不提高 DAC 组件包的最低 Python 版本。运行依赖、开发依赖和可选任务/SSO 扩展分开声明。

配置使用 Pydantic Settings；`.env.example` 提供变量说明和安全的开发示例。启动时校验生产关键配置，密钥来自环境或部署密钥系统，不写入前端资源、Store、URL 或日志。

业务服务与 DAC 本身不需要重新构建 JavaScript；**生成项目的前端样式构建**固定使用 Node/pnpm 和 Tailwind CLI。开发环境与 CI 需要该工具链，已构建的 Python 发布产物只需要 CSS/JS 资产，不在运行时安装 Node 或启动 Tailwind。业务开发以 Python 页面和 Callback 为中心；构建阶段有 Node 不改变运行架构。若将来提供不需要 Node 构建的模板，应作为显式的不同模板。

### 11.1 Tailwind CLI 与 Dash 资产流水线

参照 `dash-admin` 的根目录输入和 watch/build 区分，`standard` 模板固定以下命令；使用 **pnpm 单锁文件**与锁定的 Tailwind 4 CLI 版本，开发者不能用 CDN、JIT 浏览器脚本或每次请求动态生成 CSS 替代构建。

```json
{
    "scripts": {
        "dev:css": "tailwindcss -i tailwind.css -o assets/css/bundle.css --watch",
        "build:css": "tailwindcss -i tailwind.css -o assets/css/bundle.css --minify"
    },
    "devDependencies": {
        "@tailwindcss/cli": "4.3.3",
        "tailwindcss": "4.3.3"
    }
}
```

上例版本是当前组件仓库已安装的本地验证基线，模板发布前仍需锁定并重跑构建。`tailwind.css` 至少包含以下内容，显式覆盖 `src/` 下的 `auth/`、`common/`、`modules/` 及必要模板文件的 class 扫描范围：

```css
@import "tailwindcss";
@source "./src";
@custom-variant dark (&:where(.dark, .dark *));
```

对无法静态枚举的类使用有限的显式源声明或映射表，禁止直接拼接 `bg-${color}` 等动态类名。仅添加少量复用的全局 CSS；优先使用 DAC/Ant Design token 和语义化类，避免对 Ant 内部 DOM 写大面积选择器。`@iconify/tailwind4` 是 `dash-admin` 的选择，不作为默认依赖；图标优先用 DAC `Icon`。

主题以同一持久偏好驱动 HTML 根节点 `.dark` 和 `dac.ConfigProvider` 的亮/暗算法；`@custom-variant dark (&:where(.dark, .dark *))` 只负责静态 utility 变体。首屏在 Dash 资源加载前同步设置根主题类，服务端默认主题、CSS 变量与 ConfigProvider token 必须一致，避免亮色闪烁。Ant Design 组件本身的颜色由 token 控制，不能仅靠 `.dark` 覆盖；自定义背景/边框优先使用稳定的 token/CSS 变量，并提供未注入 token 前的合理初值。

构建顺序：`pnpm install --frozen-lockfile` → `pnpm run build:css` → 构建包含 `src/` 和 `assets/` 的应用镜像 → 浏览器冒烟。独立发布核心 Python 包时，另检查其 wheel/sdist 包含自身静态资源。CI 从干净目录重复生成 CSS 并检查产物可复现、文件非空、代表性的 Python class 与 `dark:` 变体存在；还需验证开发 watch 后页面刷新可获取新样式、深层路由与前缀部署无 404。应用启动时若关键 CSS 缺失应明确失败或在构建检查中阻断发布，而不是呈现无样式管理后台。

### 11.2 环境拓扑

| 环境         | 组成                                           | 说明                                     |
| ------------ | ---------------------------------------------- | ---------------------------------------- |
| 开发         | 本地单应用 + PostgreSQL                        | 可复现依赖；提供初始化命令               |
| CI           | 临时 PostgreSQL + 单应用 + 浏览器              | 使用真实数据库验证权限与事务             |
| 首个生产环境 | 反向代理 + ASGI 应用 + PostgreSQL              | 所有实例共享会话；缓存和文件存储按需启用 |
| 重计算阶段   | 按需增加共享缓存或 Background Callback manager | 先测量瓶颈，再验证多 worker 行为         |
| 持久任务阶段 | 增加数据库任务记录与独立 worker                | 调度器不随 Web worker 数量复制           |

默认以 `uvicorn app:server --host 0.0.0.0 --port 8050` 运行应用；需要多 worker 时可使用 Gunicorn 配合经过验证的 ASGI worker。API 与单个 Dash 实例共用 `server`，所有模块按稳定顺序注册。Waitress 是 WSGI 服务器，不能直接运行本计划的 FastAPI ASGI 应用；不为支持它同时维护 Flask 模板。[Dash Server Backends](https://dash.plotly.com/server-backends)

Plotly Cloud 部署需验证平台对 FastAPI backend、外部 PostgreSQL、会话和构建资产的支持；Dash Enterprise 按官方要求使用 `dash[fastapi]`、`uvicorn[standard]` 与指向 `app:server` 的 Uvicorn Procfile。两者都需实测路由前缀、FastAPI `root_path`、深层链接和静态 chunk 地址；不能将 WSGI 示例直接用于 FastAPI 后端。[Dash 平台部署说明](https://dash.plotly.com/server-backends)

发布顺序：构建不可变镜像 → 备份/确认恢复点 → 单次迁移 → 发布应用 → 就绪验证 → 冒烟测试；启用持久任务后才纳入 worker 发布。schema 使用先扩展再收缩的迁移策略，让上一应用版本在回滚窗口内仍可运行。

滚动升级时，旧浏览器的 Dash 回调图可能与新服务器不一致。提供构建版本检查和受控刷新提示；对协议变化采用版本一致的流量切换或维护窗口，不依赖普通滚动发布自动解决。带内容指纹的静态资源保留覆盖旧会话的时间窗口。

当前 docs 的 Vercel 部署定位不直接作为管理后台默认生产架构。数据库连接池与按需启用的长连接、任务 worker、文件持久化须由平台明确支持。

### 11.3 可观测性与性能基线

统一结构化日志：`request_id`、模块、用例、耗时、结果、受控用户标识；不记录密码、Cookie 或完整表单。API 与 Dash 回调沿用关联 ID；引入后台任务后扩展到 worker。首先监测回调耗时、SQL 耗时、连接池等待和错误率，再按需增加队列积压指标。

首轮压测可用“10 万行示例业务表、50 个并发已登录用户、分页 20～50 行”建立基线，记录机器配置、网络、p50/p95/p99 和错误率。暂定热查询 p95 小于 500ms、普通回调响应小于 200KB 作为工程预算，P0/P1 测量后再确定承诺；这些数值不是已验证性能。

优先治理重复查询、N+1、过大的组件树和 Store 传输。图表采用聚合 DTO，Sheet 限制单次数据规模；只有在证据表明瓶颈后才增加缓存或拆分服务。

## 12. 模板生成、升级与插件策略

### 12.1 分三层交付

实施顺序是先交付可用业务应用，再用第二个业务应用验证复用点，最后提炼核心包、模板和 CLI。以下三层描述最终交付边界，不要求首版同时完成。

1. **核心包**：稳定基础能力和兼容适配器，通过常规依赖升级。
2. **项目模板**：配置、目录、部署和示范业务，生成后由用户维护。
3. **可选模块包**：经过版本约束的文件、任务、SSO、通知等能力。

初期先维护一个 `standard` 模板。后续存在真实需求再增加数据分析预设；避免同时维护多个几乎相同的技术栈变体。

### 12.2 拟议 CLI

```text
dash-admin new <name>                 创建 standard 项目
dash-admin add-module <name>          生成显式业务模块骨架
dash-admin doctor                    检查版本、注册冲突与环境配置
dash-admin create-admin              交互式创建首个管理员
dash-admin upgrade --check           展示核心与模板差异
```

以上命令是目标接口，当前尚不可执行。数据库迁移继续使用 Alembic，减少 CLI 对第三方工具的重复包装。生成器可采用 Copier，但选择前先验证模板升级与冲突演练，不能将自动生成等同于安全合并。

模板记录生成版本和文件归属。升级先生成差异报告，再三方合并；禁止静默覆盖业务文件。生成器版本、模板版本、核心版本、DAC 版本分别记录，核心发布提供兼容矩阵与迁移说明。

业务代码只引用稳定公共扩展接口；Dash 与 DAC 破坏性变化集中通过适配器和组合层吸收。支持一个当前基线和一个明确的过渡基线即可，不做无限兼容。

### 12.3 后续扩展的触发条件

| 扩展                            | 何时引入                                         | 必要工作                                                                     |
| ------------------------------- | ------------------------------------------------ | ---------------------------------------------------------------------------- |
| 企业 SSO                        | 存在统一身份源                                   | OIDC 映射、账号关联、登出和会话策略                                          |
| 多租户                          | 明确服务多个独立客户                             | tenant 边界、复合唯一约束、查询/缓存/任务/文件全链路隔离                     |
| ABAC / Casbin 策略引擎          | RBAC 与固定数据范围不足，或有跨服务/租户策略需求 | 在统一授权服务后增加 adapter、策略同步及冲突语义测试；数据查询仍自行限定范围 |
| Qt 移动客户端                   | Android / 鸿蒙有明确业务需求；双端原型应提前验证 | Qt 6.12 工具链、QML/C++ 复用、平台适配、安全存储与发布验证；API 从 P1 即维护 |
| 独立后端服务                    | 存在独立扩容、部署或团队边界                     | HTTP 客户端适配、委托认证、追踪与超时；增加 App 本身不触发拆分               |
| 共享缓存 / Background Callbacks | 实测重复查询或重计算影响交互                     | 缓存键与失效策略、manager 多 worker 行为、取消及过期结果处理                 |
| 持久业务任务                    | 离开页面或进程重启后仍需继续执行                 | 数据库任务记录、队列、幂等、恢复和再次授权                                   |
| Dash MCP                        | 有明确 Agent 工具需求                            | 默认关闭公开内容、Callback 显式允许、身份映射和权限测试                      |
| 实时消息                        | 轮询负载或交互需求有证据                         | SSE/WS 接入、撤权和恢复机制                                                  |
| 代码生成                        | 已有两个稳定业务模块模式                         | 从显式 schema 生成可读代码，生成后可人工维护                                 |
| 国际化                          | 有第二语言交付要求                               | 提取固定消息键、Babel 目录、日期与时区显示策略                               |

首版 `ActorContext` 可保留可选 tenant 字段作为扩展点，但未实施租户隔离前必须拒绝启用多租户配置；增加字段本身不代表实现多租户。

## 13. 验证与验收矩阵

| 测试层                                   | 核心案例                                           | 通过标准                                                                       |
| ---------------------------------------- | -------------------------------------------------- | ------------------------------------------------------------------------------ |
| service 单元测试                         | 授权、字段校验、数据范围、版本冲突                 | 同一输入与 actor 的结果确定                                                    |
| 菜单与权限模型测试                       | 数据库菜单层级、悬空页面键、角色授权、外链校验     | 页面注册表不由数据库执行代码；无权叶子和空目录被过滤，深链独立授权             |
| 数据库集成测试                           | 事务回滚、唯一约束、分页、审计、条件写入           | 使用真实 PostgreSQL；Core 风格语句与 `mapped_column()` 模型生效，越权数据不可读写 |
| API 测试                                 | 移动端身份、DTO、HTTP 状态码                       | 未登录 401、无权限 403、并发冲突 409                                           |
| 跨入口契约测试                           | 同一用户经 Dash、API 执行同一用例                  | 授权、数据范围和业务结果一致，API 无 Dash 组件与回调 ID 耦合                   |
| 客户端契约测试                           | OpenAPI 变更、旧客户端 DTO、分页、金额与错误语义   | 已发布客户端不因后台页面修改失效；兼容性变化有测试与迁移方案                   |
| Qt 双端真机测试                          | 登录、列表、表单、文件、过期刷新、退出、前后台切换 | Android 与目标鸿蒙配置均通过；安全存储和业务必需平台能力有验证记录             |
| Dash 协议测试                            | 伪造 callback POST、Store、对象 ID                 | 无法绕过 service；不泄露异常堆栈                                               |
| 撤权与数据范围测试                       | 打开页面后撤权、跨部门详情/计数/导出/批量写入     | 多 worker 下下次受保护操作按新权限拒绝；读写范围一致                           |
| 浏览器测试                               | 登录、菜单、查询、表单、失效导航                   | 无 JS 控制台错误；失败状态可恢复                                               |
| 并发隔离测试                             | 两用户、两个 worker、同时修改                      | 无串号、无跨用户缓存、冲突明确                                                 |
| 框架契约测试                             | 私有适配、Pages、动态 ID、事件字段                 | 固定版本与候选升级版本都验证                                                   |
| 登录 Callback 测试                       | Cookie 写入、会话轮换、匿名允许列表、CSRF、退出    | 单个 Dash 实例下页面与回调均正确隔离                                           |
| Background Callback / 缓存测试（引入时） | 多 worker、取消、结果过期、缓存撤权                | 不阻塞请求，不向其他用户返回结果                                               |
| 持久任务测试（引入时）                   | 重复投递、取消、撤权、进程重启                     | 业务幂等；任务可追踪，不静默丢失                                               |
| Dash MCP 测试（启用时）                  | 默认暴露面、显式允许、身份映射和伪造参数           | 不公开敏感布局或未授权用例                                                     |
| 发布测试                                 | 空库升级、旧库迁移、模板生成                       | 新项目按文档能独立启动                                                         |
| 样式资产测试                             | Tailwind 干净构建、class 扫描、暗色首屏、前缀路由  | 应用镜像包含 CSS，核心包如有资产则验证 wheel；页面无 FOUC/404，无需运行时 Node |
| 升级测试                                 | 修改过业务文件后升级模板                           | 冲突可见，业务改动不被覆盖                                                     |

测试重点包括：隐藏菜单后直接访问受保护路径、手工构造删除回调、篡改 Store 的管理员标志、跨部门访问详情/统计/导出、权限撤销后继续操作、登录在途与退出后的旧请求、连续筛选结果乱序。另需验证同一页面被多个菜单项引用、无菜单深链、悬空 `page_key`、菜单/部门树成环及外链协议拦截。

API 错误使用真实 HTTP 状态码和稳定错误码；Dash 回调通过符合自身协议的反馈适配，不能假定 API 异常处理器会自动产生正确组件输出。未知错误只显示关联 ID，详细堆栈记录在服务端。

CI 顺序：格式与类型 → Tailwind CLI 干净构建及资产检查 → service 与契约 → 数据库/API → 浏览器 → 应用镜像冒烟。提炼核心包和模板后，再增加生成项目冒烟与 Python 包产物检查。浏览器环境不可用时明确标记未执行，不将静态检查替代登录、回调与组件行为验证。

## 14. 分阶段实施计划

时间为一名熟悉 Python/Dash 工程师的粗略有效工作日估算，不包含业务需求反复或外部系统等待。每阶段以验收门槛作为进入下一阶段的条件。

| 阶段             | 预计投入   | 交付物                                                                                                        | 验收门槛                                                                                                      |
| ---------------- | ---------- | ------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| P0：单应用验证   | 3～5 天    | 单 FastAPI 服务与单 Dash 实例、Callback 登录、PostgreSQL 会话、受保护页面、Tailwind CLI 首屏样式、版本 ADR    | 登录 Cookie、CSRF、匿名回调允许列表、两个用户/worker、Pages 和静态资源路径验证通过                            |
| P1：可用管理底座 | 8～12 天   | 外壳、数据库菜单树、用户/角色/部门、权限、数据库迁移、用户 CRUD、审计；同用例 `/api/v1` 与 OpenAPI             | 回调直接调用 service，API 调用同一 service；菜单/深链/伪造回调授权一致；数据范围、事务和明暗主题浏览器链路通过 |
| P2：模块化与性能 | 5～8 天    | 库存模块、第二个应用的复用验证、开发文档、CSS 构建与部署检查；测量回调、SQL、传输负载，按证据提炼核心包与模板 | 新模块能接入同一 Dash；按实际瓶颈验证共享缓存或 Background Callbacks，生成项目可独立运行                      |
| P3：生产准备     | 按部署评估 | 指标、备份恢复、ASGI 部署与压测手册；有需求时增加文件接口                                                     | 跨实例 PostgreSQL 会话、压测和发布演练通过                                                                    |
| P4：按需扩展     | 按需求评估 | 持久任务、Celery worker、Dash MCP、SSO、实时更新、租户与远程服务适配；Qt 双端按独立计划推进                   | 每项扩展有独立需求与测试；Qt 完成目标双端真机验证                                                             |

P0 失败时先修正认证、路由或运行时适配方案，再扩大页面数量。P1 的用户管理纵向链路是后续所有业务模块的参考实现。

### 14.1 首个迭代的可执行任务清单

- [ ] 创建独立项目与冻结依赖，记录 Dash/DAC/FastAPI/Python 兼容矩阵；只保留 pnpm 锁文件。
- [ ] 实现工厂、lifespan、配置校验及健康检查。
- [ ] 按 `src/{auth,common,extensions,modules}` 建立最小目录，业务从 `modules/users/` 开始，不生成空层。
- [ ] 添加根 `tailwind.css`、Tailwind CLI 的 watch/build 命令、显式 `assets_folder` 与暗色首屏初始化；确认根 `assets/` 随应用镜像交付。
- [ ] 验证一个 Dash 实例内 `/login/` 与 `/admin/` 的 Pages、Cookie 响应及匿名回调允许列表。
- [ ] 实现 PostgreSQL 会话、actor 上下文、登录/退出 Callback、CSRF 和回调失效导航。
- [ ] 建立 DAC 外壳、代码 `PageSpec` 注册表、数据库菜单树、ID 约定及受保护页面；用幂等种子初始化菜单，不覆盖后续管理员编辑。
- [ ] 在 `modules/users/` 用 `Mapped[...]` / `mapped_column()` 定义模型，以 Core 风格 `select()` / `insert()` / `update()` / `delete()` 实现 service 数据访问；补齐 DTO、API、布局、回调及 Alembic 初始迁移，复杂查询出现后再抽取 repository。
- [ ] 加入 `Permission`/`RolePermission`、`UserRole`、统一授权服务、部门数据范围、权限版本失效、版本冲突和审计。
- [ ] 用两个不同权限用户验证 UI、深链、API 与伪造回调结果一致；测试隐藏菜单、悬空页面引用及跨 worker 撤权。
- [ ] 固化 `/api/v1` 的 OpenAPI、分页和错误契约，确认业务服务不依赖 Dash 或 FastAPI 请求对象。
- [ ] 用相同 actor 与 DTO 验证 Dash 直调和 API 调用的业务结果、权限、回滚和审计一致，不存在后台到本机 API 的 HTTP 绕行。
- [ ] 验证两个 ASGI worker 下 PostgreSQL 会话与并发隔离；启用缓存时另测缓存隔离。
- [ ] 固化一个完整浏览器场景与发布冒烟命令，形成第一版 ADR。
- [ ] 从空目录执行 CSS 与镜像构建，检查代表性的 Python utility、暗色变体、深层路由资源和无运行时 Node 的启动。

### 14.2 Qt 路线的提前验证与交付门槛

Qt 原型在 P0/P1 期间按独立客户端工作项推进，不等到 P4 才发现平台能力缺口；上述 Python 工程师工期不包含 Qt 双端开发、设备准备或上架等待。

1. 冻结 Android 与鸿蒙目标系统、设备、Qt 6.12 补丁及 SDK/编译环境；核对模块覆盖和所需 Qt 模块的许可、分发要求。
2. 分别完成 Android 安装包和鸿蒙 HAP 的构建、签名、真机安装及最小 QML 页面，记录可复现命令和限制。
3. 接入测试身份服务与用户模块 `/api/v1`，完成登录、查询、修改、文件与错误恢复；不使用开发者固定令牌或关闭 TLS 校验作为验收方案。
4. 验证安全存储、前后台恢复、并发刷新、退出清理；提前验证扫码、推送等必需平台能力。
5. 将 OpenAPI 兼容检查、客户端契约和双端构建纳入各自 CI；生产发布前执行目标设备回归，保留服务端对仍受支持客户端版本的兼容窗口。

任一必需鸿蒙能力未通过时，先记录阻塞并评估局部原生适配或客户端选型，不把未验证能力标为已支持；不因此改变 Dash/API 复用 service 的后端结构。

## 15. 风险与决策门槛

| 风险                                          | 控制方式                                                             | 何时重新评估                  |
| --------------------------------------------- | -------------------------------------------------------------------- | ----------------------------- |
| Dash 私有 API 或单实例 Pages 行为变化         | 单文件适配、固定版本、启动与协议测试                                 | 每次 Dash 升级                |
| 只保护 API，遗漏回调权限                      | service 强制授权、伪造回调测试                                       | 每个新业务用例                |
| 菜单隐藏被误当作授权、数据库引用任意页面      | 菜单只引用代码注册页面；路由与 service 分别授权；拒绝未知页面键        | 菜单编辑或新增页面时          |
| 登录 Callback Cookie 或请求适配不稳定         | P0 浏览器验证，过期、登录与 CSRF 全覆盖                              | 认证/传输升级                 |
| 大页面回调图与 JSON 传输膨胀                  | 活动页渲染、分页、聚合、响应预算                                     | 性能预算超限                  |
| 多进程状态不一致                              | PostgreSQL 会话、按需共享缓存与文件存储                              | 增加实例或 worker             |
| 启用权限缓存后失效延迟                        | 版本检查、撤权测试、明确失效策略                                     | 权限变更路径调整              |
| 核心包抽象过早                                | 先完成业务模块，再由第二个业务应用验证可复用接口                     | P2 提炼公共能力时             |
| 模板生成后无法升级                            | 版本记录、差异与三方合并演练                                         | 每次模板发布                  |
| Python class 未被 Tailwind 扫描或部署遗漏 CSS | 显式扫描范围、干净构建、镜像资产与首屏浏览器测试；公共包另检查 wheel | 每次模板/CLI 升级             |
| 移动端依赖后台页面协议或重复业务规则          | API 独立契约，Dash/API 同一 service，跨入口测试                      | 新增用例与客户端版本发布前    |
| Qt 鸿蒙支持声明与具体工具链能力不一致         | 记录公告与平台文档差异，冻结版本，双端真机和必需平台能力原型         | Qt/SDK 升级或目标设备范围变化 |
| App 版本滞后、身份刷新或本地凭据泄露          | API 兼容窗口、统一 actor 授权、安全存储、刷新与撤权测试              | 身份方案及客户端发布流程变更  |
| 开启 MCP 后意外公开业务回调                   | 默认关闭公开内容、显式允许和真实身份授权测试                         | 每次启用 MCP 或新增工具       |
| 滚动发布回调图不兼容                          | 构建版本、受控刷新、协议变更发布策略                                 | Dash 或页面结构升级           |

## 16. 资料与本次交付边界

### 16.1 官方资料

- [Dash Server Backends](https://dash.plotly.com/server-backends)：原生 FastAPI 集成与异步回调。
- [Dash Multi-Page Apps](https://dash.plotly.com/urls)：Pages 与 URL。
- [Dash Sharing Data Between Callbacks](https://dash.plotly.com/sharing-data-between-callbacks)：状态与多进程。
- [Dash Background Callbacks](https://dash.plotly.com/background-callbacks)：后台 manager 机制。
- [Dash MCP Callback 工具](https://dash.plotly.com/dash-mcp/callbacks)：默认暴露行为与显式允许配置。
- [Dash WebSocket Callbacks](https://dash.plotly.com/websocket-callbacks)：持续连接回调。
- [FastAPI Lifespan](https://fastapi.tiangolo.com/advanced/events/)：资源生命周期。
- [FastAPI Dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/)：路由依赖注入。
- [FastAPI 客户端生成](https://fastapi.tiangolo.com/advanced/generate-clients/)：OpenAPI 与客户端 SDK。
- [Android 架构建议](https://developer.android.com/topic/architecture/recommendations)：Android 客户端分层与 Compose。
- [HarmonyOS 开发平台](https://developer.huawei.com/consumer/cn/app/planning)：ArkTS、ArkUI 与开发工具。
- [Qt 6.12 发布公告](https://www.qt.io/blog/qt-6.12-released)：版本与 HarmonyOS 支持声明，须结合平台文档核对。
- [Qt for Android](https://doc.qt.io/qt-6/android.html)：Android 平台、开发与部署资料。
- [Qt for HarmonyOS](https://doc.qt.io/qt-6/harmonyos.html)：平台支持状态、目标系统与构建部署入口。
- [Qt for Python 部署](https://doc.qt.io/qtforpython-6/deployment/index.html)：Python 绑定的部署路径需单独验证，不等同于 Qt C++ 支持矩阵。
- [SQLAlchemy AsyncIO](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)：异步会话约束。
- [SQLAlchemy 声明式表配置](https://docs.sqlalchemy.org/en/20/orm/declarative_tables.html)：`Mapped[...]` 与 `mapped_column()` 模型声明。
- [SQLAlchemy ORM 查询指南](https://docs.sqlalchemy.org/en/20/orm/queryguide/index.html)：Core 风格语句与 Session 执行。

### 16.2 本地核对入口

- [根 Python 依赖](../pyproject.toml)、[根 JavaScript 配置](../package.json)。
- [当前 FastAPI 应用工厂](src/__init__.py)、[当前 Dash 注册](src/extensions/init_dash.py)。
- [当前 docs 路由](src/callbacks/app/routing.py)、[当前 DAC 导出](../dash_antd_components/_imports_.py)。
- 本地 `../dash-admin`：[样式脚本](../../dash-admin/package.json)、[Tailwind 输入](../../dash-admin/tailwind.css)、[Dash 扩展](../../dash-admin/src/extensions/dash/__init__.py)、[Flask 工厂](../../dash-admin/src/__init__.py)。
- 本地 `../magic-dash-pro`：[FastAPI Dash server](../../magic-dash-pro/server.py)、[根应用](../../magic-dash-pro/app.py)、[路由配置](../../magic-dash-pro/configs/router_config.py)、[CSS 资产](../../magic-dash-pro/assets/css/base.css)。

原有调研使用 Context7 CLI 检索 Dash/FastAPI 文档，并结合官方页面与本地已安装 Dash 4.4.1 源码核对。2026-10-14 的补充核对直接读取本地 `../dash-admin`、`../magic-dash-pro` 和当前 docs 的目录、构建脚本与入口文件；本地项目无可记录提交 ID，本文不是完整代码审计。

2026-10-16 按业务模块聚合方案修订目录、注册契约、事务依赖与交付阶段；进一步确定 Qt 6.12 QML/C++ 作为 Android/鸿蒙客户端的计划路线，明确 Dash 直接复用 service、Qt 经 `/api/v1` 调用同一 service。已核对 Qt 官方发布及平台文档，记录鸿蒙支持状态描述差异；尚未进行双端构建、真机或发布验证。

2026-10-19 依据已确认的方案，将默认架构修订为单 FastAPI 服务、单 Dash 实例、Python Callback 驱动交互、PostgreSQL 会话与首版移动端 API。Uvicorn 为默认入口，Gunicorn 配合 ASGI worker 为可选入口；Redis、Background Callbacks、持久任务与 Dash MCP 均按实际需求引入。

本次仅修订架构规划 Markdown，没有实现脚手架、修改运行依赖或更改现有组件。单实例 Callback 登录与 Cookie、Pages 授权、Tailwind 模板构建、ASGI 部署及性能预算均属于后续验证项，不能据本文标记为已实现或已通过测试。
