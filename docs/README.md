# Documentation application

Run `uv run python app.py` from `docs` for the combined FastAPI/Dash application.

## Structure and generation

```text
src/
  api/                  # Backend routes, schemas and services
  extensions/           # Application lifecycle integrations
  resources/generated/  # api.json and semantic-dom.json
  resources/styles/     # tailwind.css source; output in assets/css/bundle.css
  utils/
    catalog.py          # Documentation page catalog
    frontmatter.py      # Markdown discovery and metadata parsing
    renderer.py         # Documentation page rendering
    i18n.py             # Runtime translation and localization
    translation.py      # Gettext update, compile and check commands
    api.py              # Shared HTTP API client
    docgen.py           # Documentation generation and validation
```

From the repository root, use `pnpm run build:docs` and `pnpm run check:docs`.
For documentation metadata only:

```sh
uv run python -m docs.src.utils.docgen generate
uv run python -m docs.src.utils.docgen check
```

Inside `docs`, use `uv run python -m src.utils.docgen generate` or `check`.
`pnpm run generate:semantic-dom` updates `src/resources/generated/semantic-dom.json`
under `docs` and remains part of `build:backends`.

生成产物统一存放于 `src/resources/generated/`，请求封装与生成工具集中在
`src/utils/`。仓库根目录运行 `build:docs` / `check:docs`；在 `docs` 目录内
可以运行 `uv run python -m src.utils.docgen generate` 或 `check`。

## Translation commands

Translation commands remain `pnpm run translate:update`, `translate:compile`, and
`translate:check` from the repository root. Inside `docs`, use
`uv run python -m src.utils.translation update` (or `compile` / `check`).
Locale resources remain in `src/resources/locales/`.

## Backend API access

G2 generation retrieves relevant options from `src/resources/chart/examples.json`
and maintained `references.json` before calling the model. The shared system prompt
contains general constraints, not full chart examples. `pnpm run generate:chart-retrieval`
rebuilds the generated corpus without overwriting maintained references.

G2 生成前按用户请求检索本地示例，仅将相关 options 加入模型上下文。
完整配置保存在示例库，系统提示词只保留通用规范；手工维护的 `references.json`
不会被示例抓取命令覆盖。

### Standalone G2 prompt

The prompt is a plain string and does not depend on this documentation app,
OpenAI, or retrieval. An optional standard-library-only validator is available:

```python
import json

from dash_antd_components.prompts.chart import system_prompt
from dash_antd_components.validators.chart import validate_options

# Pass system_prompt and the user's request to your preferred model.
options = json.loads(response_text)
errors = validate_options(options)
if errors:
    raise ValueError("; ".join(errors))
```

仅导入 `system_prompt` 不会执行检索或调用模型。可选的 `validate_options`
无第三方依赖，返回错误列表，不修改输入，也不会把业务数据字段当成配置。
提示词不再限制用户数据为 100 条；只有用户明确允许时才生成并标注模拟数据。

The docs generation endpoint checks results before returning them and requests
at most one repair for invalid or incomplete output. Transport errors and model
refusals are not retried by this repair loop. Valid results are not passed through
the older property-removal normalizer, preserving explicit user styling.

Retrieval uses local TF-IDF, token overlap, and mark matching, not a neural
embedding model. References below a 0.12 retrieval score are omitted. Context
assembly excludes configurations that fail the generation-contract checks,
deduplicates options, and limits the serialized reference array to 16,000
characters (a character budget, not a token limit); oversized entries are skipped
instead of truncating their JSON. Empty retrieval falls back to the standalone
prompt. The archived source corpus is left unchanged.

文档接口先校验模型输出，结构错误或输出不完整时最多要求修复一次；不会无限重试。
检索会过滤低相关结果和不符合生成约定的配置，并去重、限制上下文长度。
结构检查不是完整的 G2 Schema，也不验证任意业务公式或证明渲染成功。
常量、继承数据和数据变换不能统一当成原始字段校验；无法静态判断的绑定保留给运行时。

For release evaluation, test paired Chinese/English requests and render with the
installed G2 version in both themes. Track data fidelity, first-render success,
repair success, clipping and label readability, and latency separately. A passing
JSON/structure check must not be recorded as a passing rendering test. The current
API does not start a browser or automatically retry client-side render failures.

发布前仍需用实际安装的 G2 在亮暗主题下做浏览器验证，分别记录数据正确性、首次渲染、
修复成功率、标签可读性和耗时；当前接口不启动浏览器，也不自动修复客户端渲染失败。

Dash callbacks perform backend work through `API` in `src/utils/api.py`. The shared
`httpx.AsyncClient` is opened and closed by the FastAPI lifespan. Callbacks await
typed client methods; API routers validate inputs with Pydantic and invoke backend
services. UI state, localization and client-side event rendering stay in callbacks.

回调通过 `src/utils/api.py` 中的 `API` 访问后端业务。HTTPX 连接池由 FastAPI 生命周期管理；
接口负责参数校验和业务调用，回调负责界面状态、翻译及结果展示。

| Interface | Purpose |
| --- | --- |
| `POST /api/chart/generate` | Accept `{"prompt": "..."}` and return `{"options": {...}}` |
| `GET /api/chart/examples` | Search the local chart example index |
| `POST /api/socketio/tasks` | Accept `task` (`stream`, `progress`, `file`), `socket_id`, and optional `locale`; respond after completion |

Open `/api/docs` for the complete OpenAPI contract, including upload and SSE APIs.
Validation errors use HTTP 422. G2 provider failures use 502, provider timeouts
use 504, and missing generation configuration uses 503. Error responses do not
include provider credentials or raw provider responses. POST requests are not
automatically retried, to avoid duplicate generation, messages and downloads.

Default deployment uses HTTPX's ASGI transport: requests still pass through the
FastAPI router, validation and response serialization without a loopback network
connection. This works with the combined Vercel deployment.

To use a separately deployed backend for server-side callbacks, configure these
settings in `docs/.env.local` or the deployment environment:

```dotenv
BACKEND_API_URL=https://backend.example.com/
BACKEND_API_TIMEOUT=120
```

`BACKEND_API_URL` is the application root, not the `/api` path. A reverse-proxy
prefix is supported (for example, `https://example.com/backend/`). A configured
URL uses actual HTTP requests; it is never derived from browser headers.
The client does not share browser cookies or authorization across users.

配置后端地址后，服务端回调会使用真实 HTTP 请求。未配置时，经 ASGI transport
调用本进程接口。业务 API 使用相同协议，两种部署方式无需修改回调。

Browser-facing Upload, EventSource and SocketIO continue using their native
protocols. In a split deployment, route their existing paths to the backend using
the reverse proxy. If Socket.IO connections and task requests reach different
processes, configure the same `REDIS_URL` on both; targeted task messages use the
Redis manager as well. Redis room summaries retain their existing TTL.

上传、SSE 和 Socket.IO 仍直接使用各自协议。独立部署时应将这些路径代理到后端；
Socket.IO 连接与任务接口位于不同进程时，两侧必须配置相同的 Redis 消息队列。
按钮的 `running` 状态持续到任务接口返回，流式分块仍由浏览器端回调直接渲染。


## PDF generation and reading

The PDF page uses `dash-pdf-components>=0.2.0`: one output component for existing files, generated preview, download, and Base64 export. `PDFReaderAIO` provides Ant Design controls. The complete 75-example renderer inventory is retained under `src/resources/pdf/data`; cached fonts, images, and emoji are served from `src/assets/official`. Named callbacks are in `src/assets/js/pdf-official-examples.js`. Original sources and licenses remain in the companion PDF projects' `examples/` directories.

For local development, install the merged checkout into the docs environment:

```bash
uv pip install --python .venv/bin/python -e ../dash-pdf-components
```

The gallery generates automatically for preview. Separate download and Base64 demonstrations generate on request. The large image-stress and full-book examples take additional memory and time.

The docs MCP endpoint `/_mcp` also exposes `dpc_get_library_info`,
`dpc_list_components`, `dpc_get_component`, `dpc_search_props` and `dpc_get_examples`.
DPC properties come from the installed package metadata and Python bindings,
without adding DPC names to the DAC API catalog. PDF descriptions and nested
options use the same bilingual definitions as the PDF page. The example index
reads the local 75-document inventory; source detail returns only the selected
document, plus required assets. Restart the docs process after updating the
installed DPC package or example corpus to reload the cached catalogs.

PDF API documentation covers the `PDF` output component and all 30 document,
SVG and form primitives. Bilingual component/property descriptions live in
`src/layouts/extensions/pdf/primitives.py` and are shared with MCP; `api.py`
uses installed DPC metadata and Python signatures to build the parameter tables.
`guide.py` supplies the underlying-library overview and runnable usage examples.
The `document.pdf.block-1` and `document.pdf.block-2` gettext translations must
match these generated sections. PDF documentation tests verify property coverage,
translation consistency, example syntax and MCP parity for both locales.
