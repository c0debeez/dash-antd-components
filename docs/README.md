# Dash Antd Components documentation

This directory contains the Dash/FastAPI documentation app and is the Vercel
project root. Python dependencies are declared in `pyproject.toml` and resolved
in the repository's shared `uv.lock`. Docs-only JavaScript tooling lives in
`package.json` and uses the shared root `pnpm-lock.yaml`.

Local workspace commands use the editable component source through the root
`pyproject.toml` source override. The standalone docs manifest instead declares
the published `dash-ant-design==0.1.1` and `dash-splash-plugin==0.1.0` releases.
Do not put `workspace = true` or sibling paths in `docs/pyproject.toml`: a Vercel
deployment from this directory has neither the parent workspace nor its sources.

`[tool.vercel] entrypoint = "app:app"` explicitly selects the exported ASGI
application. Its initialization is guarded to avoid constructing an app in the
development reload supervisor, so Vercel's static top-level variable scan cannot
discover it automatically. Keep this explicit entrypoint: exporting only the
inner FastAPI instance would bypass Socket.IO and the WebSocket access logger.

Dash uses `serve_locally=False` when Vercel sets `VERCEL=1`, including preview
deployments. Local runs keep `serve_locally=True`, independently of debug mode.
Vercel also disables development JS bundles to prevent Dash from forcing local resources.
Components with an `external_url` use their CDN resources on Vercel; assets
without an external URL, including the docs CSS/JavaScript, stay on the app.
The component's matching npm release and all lazy chunks must be available on
the CDN before deploying a new package version.

## Search and indexing

Public documentation has stable `/zh-cn/` and `/en-us/` URLs, including
`/en-us/components/button`. Existing unprefixed URLs still work and point to
their localized canonical. A language URL overrides saved browser preferences;
the language switch updates the URL without replacing the Dash application.

`DocumentationDash.interpolate_index` adds only search metadata to the HTML
head and preserves Dash's standard application entry point. It does not render
a separate static document before the interactive UI. The normal splash and
Dash layout provide a single loading experience. Document content and examples
require JavaScript; crawlers must render the application to index its body.

Each public document has its own title, description, canonical, language
alternates, Open Graph metadata, and WebSite/WebPage/BreadcrumbList JSON-LD.
Client-side navigation updates the head too. Standalone examples, development
API documentation and missing pages are `noindex`; missing paths remain HTTP
404. Unknown query parameters are never included in canonical URLs.

The page registry automatically drives `/robots.txt` and `/sitemap.xml`.
The sitemap includes only public language-specific documents, not example,
API, callback or asset endpoints. It does not invent modification timestamps.

Configure these public settings in the deployment environment:

| Variable | Default | Purpose |
| --- | --- | --- |
| `SITE_URL` | `https://www.dash-antd-components.com` | Trusted canonical origin, without a path, credentials, query or fragment. |
| `SITE_INDEXABLE` | `true` | Set `false` for staging sites that must not be indexed. |
| `GOOGLE_SITE_VERIFICATION` | unset | Optional Search Console HTML verification token, not an API credential. |

Vercel `preview` and `development` deployments always emit `noindex` and
disallow crawling, regardless of `SITE_INDEXABLE`. Production defaults to
indexable documents with canonicals on `SITE_URL`, including when accessed
through a Vercel alias. Canonicals never use an untrusted request Host header.

After deployment, verify the domain in Google Search Console, submit
`https://www.dash-antd-components.com/sitemap.xml`, and inspect the homepage
and representative component URLs using URL Inspection. Search Console setup
and Google indexing/ranking cannot be completed or guaranteed by this code.

## Runtime requirements

| Project | Python | Dash | React |
| --- | --- | --- | --- |
| Published component package | >=3.10 | >=3.0.0 | 18.3.1 build baseline |
| Documentation development and tests | >=3.13 | 4.5.0 (pinned) | 18.3.1 by default |

The component package supports Dash 3 and later. The docs app pins a newer
tested release for its FastAPI, hooks and MCP integration; that development
requirement does not raise the published component's minimum Dash version.

React/ReactDOM come from Dash, not a second component-bundled runtime. Importing
`dash_antd_components` does not change the application's React version.
No `REACT_VERSION` environment variable is needed for `python app.py`; remove
any previous React 19 override to use the default React 18.3.1 runtime.
Browser tests also default to React 18.3.1. React 19 is optional when supplied
by the installed Dash release, not an installation requirement.

Install from the repository root, then run docs tasks from this directory:

```bash
uv sync --python 3.13 --package dash-ant-design-docs
pnpm install
cd docs
uv run --group dev poe build
uv run --group dev poe check
uv run --group dev --group test poe typecheck
DEV_TOOLS=true uv run --group dev poe serve
```

For browser tests, pytest, and full type checking (including tests and build
scripts), install the docs development and test groups with
`uv sync --python 3.13 --package dash-ant-design-docs --group dev --group test`.

Change documentation dependencies in this directory's `pyproject.toml` and
run `uv lock` at the repository root.

### Dash 4.5 callback transport

The native streaming example uses an async generator with a declared `Output`:
each `yield` updates the browser over `websocket=True`. The stop button is read
through `ctx.websocket`; disconnecting also ends the stream. The separate
EventSource GET/POST examples intentionally remain SSE examples, not wrappers
around Dash callbacks. MCP session and JSON-RPC validation remain enabled.

WebSocket examples require a host/proxy that forwards WebSocket connections.
For an HTTP streaming callback, omit `websocket=True` and configure Dash shared
storage before starting the app. For local experiments use
`DASH_SHARED_STORAGE=local`; for multiple workers or replicas use a shared Redis
store such as `DASH_SHARED_STORAGE=redis://localhost:6379/0` and the same strong
`DASH_SECRET_KEY` on every worker. Never commit these deployment credentials.
`REDIS_URL`, used by the docs Socket.IO examples, does not automatically configure
Dash's native shared storage. In-memory storage is not a multi-worker solution.
The native demo's explicit stop control uses WebSocket context and must be
adapted when copying it to the HTTP transport.

Preserve `application/x-ndjson` and `text/event-stream` as uncompressed,
unbuffered responses at reverse proxies. JSON layout, dependency and callback
responses still use gzip. Large complex-form callback requests opt into Dash's
`compress_payload=True` above 5,000 bytes; this is request compression, separate
from response gzip. Other callbacks retain Dash's default request transport.
Ordinary user-list edits use `Patch` to append/delete rows without resending
existing field values. Optimistic drag-sort commits retain their existing path.
Deleting a preceding row can still remount shifted rows in Dash's renderer;
`Patch` preserves their current values but does not guarantee DOM identity or focus.

Development reload watches this directory, excluding `tests/`, `scripts/` and
`public/`, so editing tests does not restart active examples. Changes to `app.py`
and application Python modules still reload. Dash initializes on first request
using its upstream initialization lock; no eager private setup call is needed.

`dash-splash-plugin` is installed from PyPI; no sibling checkout or copy under
`packages/` is needed. Do not add a nested `uv.lock` or virtual environment.
Pyright uses the root `.venv`.
Tailwind and Pyright belong to this directory's `package.json`; TypeScript
remains in the component package. Do not add a nested pnpm lockfile.

Both published packages include their prebuilt browser assets. Production
installs them from PyPI and does not need Node, a component source checkout or
the upstream animation repositories. Update the release pins deliberately after
publishing compatible releases, then regenerate the repository lockfile.

The startup animation is configured before Dash is created in
`src/extensions/init_dash.py`, using a qualified loader name:

```python
setup(
    loader="antd:spin",
    background=DOCS_LIGHT_THEME.get("token", {})["colorBgLayout"],
    dark_background=DOCS_DARK_THEME.get("token", {})["colorBgLayout"],
)
```

This preserves the four-dot animation and matches the docs light/dark background.
To change animations, use qualified kebab-case names such as `loader="spinners:bar"`
or `loader="flicker:mail"`; omit the trailing `-loader` suffix.

The app lives in `src/`, demos in `src/layouts/`, callbacks in `src/callbacks/`,
and documentation prose in `src/resources/markdown/`. Run
`uv run --group dev poe translate-update` after changing translatable text, then rebuild
and check docs. Generated API metadata comes from the installed component package.

## OpenAPI Explorer

With `DEV_TOOLS=true`, `/docs` is a native Dash/dash-antd-components explorer that automatically fetches
`/api/openapi.json?locale=zh-cn|en-us`. It shares the application's ConfigProvider, appearance
controls, fonts, locale and navigation. No Swagger UI or additional CDN is used.
`DEV_TOOLS=false` (the default) removes the API documentation header button,
navigation route, explorer callbacks and `/api/openapi.json` endpoint. Direct
requests to `/docs` or the schema return 404; business API routes remain available.
The local launcher respects this setting and only enables reload when it is true.
Set `DEV_TOOLS=false` in `.env.local` for a non-debug local run, or override it with
`DEV_TOOLS=true python app.py` for development. Vercel explicitly sets
`DEV_TOOLS=false` in `vercel.json`; `.env.local` remains excluded from deployment
so local credentials are never bundled.
The header includes an icon-only API documentation button at the right end of its tools. The desktop reference uses an
endpoint directory, grouped parameter/schema documentation and a request/response
example column. On phones the directory collapses and examples use a view selector.
Endpoints can be searched by method, path, tag or localized summary. Nested
objects, composition, required/read-only/write-only fields, defaults, constraints
and local references are rendered from the live specification with bounded recursion.

The Debug action opens a Drawer with schema-generated input/select/number/switch
controls, raw JSON and field editing modes, and file upload. Response status and
Content-Type selectors in the reference select both the schema and its example.
Explicit examples take priority; synthesized examples are marked as generated.
cURL, JavaScript and Python (`requests`) examples use the same serializer as the browser
debugger, with placeholders rather than user-entered credentials.

The reference uses a full-width documentation layout without the main component
sidebar, while retaining the shared header, theme and language controls. The page
header's Authorize dialog applies a Bearer token and custom headers to all debugger
requests until cleared or the page is unmounted/refreshed. Saving is explicit;
cancelled edits do not change authorization. Authorization is memory-only and is
never sent to Python callbacks or included in generated request examples.

Requests run directly in the browser with same-origin cookies, path/query/header
parameters, custom headers and an optional Bearer token. JSON, text, URL-encoded
forms and multipart bodies are supported; uploads use the first declared binary
field (or `files` when unspecified). Credentials and edited bodies are not inputs
to Python callbacks and are not persisted. SSE/text responses update incrementally;
closing the debugger cancels its request; requests time out after 60 seconds. Previews stop at 2 MiB,
with downloads available for complete responses only. Switching endpoints or
leaving the explorer cancels active requests and revokes temporary download URLs.

This is not a full OpenAPI conformance client: external schema references and
`servers` overrides are not followed, redirects are refused, OAuth2 login flows
are not implemented, and Cookie headers remain browser-managed. Supply existing
access tokens or API-key headers manually. Parameter values for arrays/objects
use JSON; unsupported parameter serialization styles produce an error. The
server still performs schema validation and its error responses remain visible.

API metadata and UI messages use the main `docs` Babel domain. Add or change a
route/Pydantic model, run `python -m src.utils.translation update`, fill new Chinese
translations and review fuzzy entries, then run `compile` and `check`. Metadata
keys are derived from paths, parameter identities and schema field names, not a
separate manually maintained UI definition. English source changes mark the
corresponding Chinese translations fuzzy. Example payloads, enum values, field
names, operation IDs and actual response bodies are never translated.
The localized endpoint copies FastAPI's cached canonical schema and supplies
per-locale ETags; it never mutates the shared cache.

See [API inventory](API_AUDIT.md) for the retained endpoints and the removed
unused retrieval facade. Regression gates include `test_openapi_contracts.py`,
`test_openapi_documentation.py`, `test_openapi_documentation_browser.py`,
`test_openapi_reference_browser.py`, and `node --test tests/openapi_runtime.test.cjs`.

## Logging

Application, Dash callback, Socket.IO and standard-library server logs use Loguru.
The terminal uses Uvicorn-style prefixes such as `INFO:     message`, with
severity-colored level names on interactive terminals and no timestamps or
diagnostic field suffixes. Redirected output contains no ANSI color codes. `python app.py` keeps
Uvicorn from installing a second logging configuration. Dash's default handler
is disabled and its standard logger forwards to Loguru rather than a separate
terminal sink; the standard logging interface is preserved for Dash internals.

| Environment variable | Default | Purpose |
| --- | --- | --- |
| `LOG_LEVEL` | `INFO` | Uppercase Loguru severity, such as `DEBUG` or `WARNING` |
| `LOG_DIR` | Unset | Enable JSONL file logs in this writable directory; relative paths use `docs/` |
| `LOG_SPLIT_FILES` | `false` | Write mutually exclusive access, application and error JSONL files |
| `LOG_ROTATION_MB` | `100` | Rotate each worker's JSONL file at this size |
| `LOG_RETENTION_DAYS` | `14` | Retain that worker's rotated files for this many days |
| `ACCESS_LOG` | `true` | Enable HTTP completion summaries |
| `ACCESS_LOG_SLOW_MS` | `1000` | Fallback slow-request threshold, in milliseconds |
| `ACCESS_LOG_PAGE_SLOW_MS` | `2000` | Threshold for page GETs and the Dash page-render callback |
| `ACCESS_LOG_CALLBACK_SLOW_MS` | `500` | Threshold for ordinary Dash callbacks |
| `ACCESS_LOG_API_SLOW_MS` | `10000` | Threshold for API requests and stream response headers |
| `ACCESS_LOG_METADATA_SUMMARY_SECONDS` | `60` | Interval for request-driven callback metadata issue summaries |

Settings use uppercase field names without an application-specific prefix, in
both the process environment and `.env.local` (for example `LOG_LEVEL`,
`ACCESS_LOG` and `DEV_TOOLS`). Former prefixed aliases are no longer read;
existing deployment settings must be renamed.

For production file collection, configure `LOG_DIR=logs` or an absolute
mounted path such as `/var/log/dash-docs`. Each process writes `docs-<pid>.jsonl`
to avoid concurrent workers rotating the same file. On ordinary local/server
processes both sinks are queued while the app runs. Vercel (`VERCEL=1`) and AWS
Lambda (`AWS_LAMBDA_FUNCTION_NAME`) use synchronous sinks: Loguru's multiprocessing
queue requires POSIX semaphores, which those runtimes may not provide. Logging
must not make the application's cold import fail. Shutdown drains and replaces the application's queue-backed sinks
with synchronous sinks before Uvicorn replays exit signals, releasing process
resources while preserving final server messages. Each JSON line includes the timestamp, level,
source, process, exception and bound request metadata under `record`.
Collect the directory with your log agent and arrange cleanup of files from
retired worker PIDs through the deployment's retention policy. Files are created
with mode `0640` subject to the process umask. Logging tests write files only to temporary directories.
Leave the directory unset on read-only/serverless deployments; Vercel can still
collect terminal output, while `/tmp` file logs are ephemeral. `LOG_FORMAT`
is no longer used: terminal logs are readable text and file logs are always JSON.

Set `LOG_SPLIT_FILES=true` to instead write `docs-access-<pid>.jsonl`,
`docs-app-<pid>.jsonl` and `docs-error-<pid>.jsonl`. ERROR/CRITICAL records go only
to the error file; other HTTP records go to access, and remaining events go to app.
Rotation and retention settings apply independently to each file. Collection
systems can then apply different storage policies without duplicate records.

HTTP requests receive a generated `X-Request-ID`; logs in that request carry the
same ID, including Dash callbacks. Summaries contain the method, route template,
status, duration and completion state. SSE and Dash NDJSON are not buffered; their duration covers
the whole stream and does not trigger slow-request warnings for its lifetime.
Streams emit an `OPEN` record after response headers are sent and a `CLOSE`
summary when they finish or fail, sharing one request ID. Both use the standard
HTTP access format on the console. At INFO level, successful streams emit only
the response-header access line; their final metrics remain in JSON. Failed or
incomplete streams still emit an ERROR/WARNING completion line. DEBUG/TRACE
includes both phases on the console. `first_response_ms`
measures response-header latency, not time to the first generated event or token.
When Starlette's plain `Route` or static-file `Mount` omits `scope["route"]`,
logging resolves the registered template using the request's original routing scope.
This keeps `/api/openapi.json` and mounted assets identifiable instead of reporting
`<unmatched>` for successful requests, without exposing dynamic API parameter values.
`<unmatched>` remains the fallback when no registered route matches.
Slow thresholds distinguish page rendering, normal callbacks and API work; JSONL
completion records include `slow_kind` and the applied `slow_threshold_ms`.
The terminal uses Uvicorn-style level prefixes and ordinary HTTP access lines.
Timestamps, request IDs, timing and callback diagnostics remain in JSONL rather
than expanding every terminal line:

```text
INFO:     Application startup complete.
INFO:     127.0.0.1:53124 - "GET /components/form HTTP/1.1" 200 OK
INFO:     127.0.0.1:53124 - "GET /components/button HTTP/1.1" 200 OK
INFO:     127.0.0.1:53124 - "POST /api/upload HTTP/1.1" 200 OK
ERROR:    Dash callback failed: app.routing.render_route on /components/form
INFO:     Application shutdown complete.
```

Dash SPA navigation uses a POST callback, not a new HTTP GET for the page.
The application deliberately represents it as a **logical GET** in the terminal:
200 for successful rendering, 404 for a missing page and 500 for a render failure.
JSONL marks these records `logical_request=true`, and records `transport_method`,
`transport_target` and `transport_status` separately. Real HTTP completion records
have `logical_request=false`. A logical 500 may accompany an actual POST 200
when Dash's error handler handles the exception.
Successful navigation is recorded only when the browser's rendered page state
differs from the destination. Locale-only renders and repeated
renders of the same page do not emit another navigation event. There is no shared
last-page cache by IP or user, so independent tabs do not suppress each other's
navigation. A document-local initial-path marker suppresses the duplicate logical
line on initial load when it agrees with the document's HTTP status: 200 for a
registered page or 404 for a missing one. JSONL retains the logical result with
`console_duplicate=true`; render failures are still visible.
Missing document GET requests receive a real HTTP 404 while retaining the
Dash HTML shell, so the browser can render its error page and navigate away.
Only the Dash catch-all HTML response is reclassified: explicit API, asset and
internal routes keep their own statuses. HTML HEAD responses use the same
validation when supported by the backend; existing non-200 responses are untouched.
`/components` remains a valid legacy
entry point for hash-based links. Missing-page records retain the requested pathname,
with query strings and hashes removed, recognized credentials redacted and unsafe
characters URL-escaped. `<not-found>` is only a fallback when an old client sends
no pathname. If no client address is available, the
address is shown as `-`. The HTTP version on logical rows is inherited from the
callback transport; these rows are an application convention, not wire requests.
Client addresses come from ASGI scope, after the server's configured trusted-proxy
handling; this logger never interprets X-Forwarded-For directly.
Registered documentation and example paths are resolved from their route keys;
missing-page routes carry their requested pathname explicitly. Declared
`location.pathname` or `route.data` callback values take precedence over a
same-origin Referer, so navigation records show the new page rather than the
previous page. Query strings, hashes, absolute URLs and unrecognized route keys
are omitted. Unknown document GET paths remain visible, while dynamic business
API parameters still use route templates. JSONL includes `page_path` and `page_source`; unavailable page context
is not inferred from another user's latest request or global server state.

`initial` means the browser sent no triggering properties; `no-update` denotes
an HTTP 204 reply, not a callback failure. Handled Dash callback errors are marked
ERROR even when the error handler returns an HTTP 200 response. Their traceback
and completion record share the request ID in JSONL. Dash `on_error` owns the
callback traceback; completion summaries never add a second traceback. Other
application logs inside a request keep its ID in JSONL too. JSONL records retain
the full ID, route, response byte count, source module/function/line, completion
flags and a structured `dash_callback` record. Multi-output callbacks retain
their registered Python function name, output count, output key and labels. Pattern inputs
are matched using Dash's dependency matching (including partial patterns), then
grouped by the registered pattern, not by concrete IDs. `x32` counts triggering
properties, not requests, callbacks or user clicks. Unmatched IDs are counted
under `<unrecognized>` without logging their contents. Clientside callbacks do not make HTTP requests and cannot
appear in these server logs. Durations cover server-side HTTP handling, not
browser rendering, queue time or a background job's whole lifetime.

Normal requests omit the redundant completion flag. Registered documentation
pages show their public paths, while dynamic API paths keep their route templates.
Successful static assets, reload and Dash DevTools polling, bootstrap layout/dependency requests,
and all normal Dash callbacks are hidden only from the INFO console;
JSONL files still collect them at INFO. Use `LOG_LEVEL=DEBUG` to show them in
the terminal too, in the same HTTP format. Slow, incomplete and failed requests remain visible at
WARNING or ERROR unless the configured minimum level filters them out. The reload supervisor configures logging but
does not construct a Dash app, avoiding duplicate MCP registration messages.
Uvicorn access logs are disabled to avoid duplicates. Unhandled
exceptions propagate to the ASGI server for traceback logging, while handled
callback and Redis errors are logged where they are handled.
Source module/function/line are retained in JSONL and exception tracebacks, not
appended to plain terminal messages. Successful requests with unavailable
callback metadata are quiet in the INFO terminal, but remain in JSONL. Counts by
reason are summarized every configured interval when requests arrive, and pending
counts are flushed during graceful application shutdown. This is per worker,
not a cross-worker metric or a timer that runs while the application is idle.

Request bodies, query strings, headers and cookies are not included in access
logs. Callback identifiers and allowlisted virtual page context are inspected while the
application reads its request stream normally, with a 64 KiB capture limit
(also enforced after gzip decompression). Streaming downlink/cancel requests are
identified separately without logging connection IDs.
Unknown callback IDs are omitted, concrete pattern-match IDs are redacted, and
input/State values are never dumped; the only retained routing values are
canonical paths verified against the registered page list. Invalid or oversized metadata cannot prevent
the application from receiving the original body. Static resources, MCP requests
and response streams are not buffered. Exception local-variable diagnostics are disabled, and HTTPX/OpenAI debug
logging is suppressed. Do not log credentials, raw prompts or user payloads in
messages or exception text. Use `from loguru import logger`, brace placeholders
and `logger.bind(...)` for safe structured metadata. CLI JSON output remains on
stdout. The outer ASGI wrapper traces Socket.IO and native Dash WebSockets with
the same client/address/path access format:

```text
INFO:     127.0.0.1:53556 - "WebSocket /socket.io/ HTTP/1.1" 101 Switching Protocols
```

Handshake rejections retain their HTTP status (for example 403). Redundant Uvicorn
`[accepted]` and anonymous `connection open/closed` messages are suppressed;
protocol errors and tracebacks remain enabled. Normal close records, close codes
and connection lifetimes are retained in JSONL access logs and shown in the
terminal with `LOG_LEVEL=DEBUG`. Abnormal closes remain visible at WARNING/ERROR,
using `CLOSED (code=...)` rather than presenting a WebSocket close code as an HTTP
status. Connection lifetime is not subject to HTTP slow-request thresholds.
`ACCESS_LOG=false` disables both HTTP and WebSocket access records. WebSocket
access records omit query strings, headers, close reasons and message payloads.
Owned terminal/JSONL sinks additionally redact common credential assignments,
Bearer/Basic credentials, URL userinfo and recognizable API keys, including
structured extra fields and exception chains. This is best-effort defense, not
a guarantee for arbitrary secret formats. Never deliberately log credentials,
raw prompts or complete user payloads. Third-party sinks added independently
must implement their own redaction policy.

Chart scenarios and the prerecorded Infographic example read checked-in results
from `src/resources/llm/` through regular Dash callbacks. They do not expose
generation APIs, open EventSource connections, contact OpenAI or require an API
key. Their code panels show self-contained component configurations.
To refresh the prerecorded responses locally, configure `OPENAI_API_KEY`,
`OPENAI_MODEL`, and optionally `OPENAI_BASE_URL`, then run
`PYTHONPATH=docs uv run --package dash-ant-design-docs python docs/scripts/generate_llm_fixtures.py`
from the repository root. Regenerate after changing a demo prompt.

Format example modules with `uv run --group dev poe format-examples`. The source viewer
also formats assembled Python examples with Ruff, collecting module-level imports
at the top and separating functions with two blank lines. Local imports remain
in place to preserve deferred imports and avoid circular dependencies. Formatting
is cached per source and runs after localization, including dynamically selected
examples; Ruff therefore belongs to the docs dependencies.
Some serverless bundles retain the Python package but omit its executable.
If Ruff is missing, cannot run, or exceeds the five-second limit per formatting
step, the viewer still returns the assembled source. Annotation cleanup and
header import collection remain available without Ruff; optional formatting
failures are logged instead of failing the code-viewer callback.

The Table dynamic-settings example keeps row data JSON-only and renders its
static actions through a named browser function. Its `shouldCellUpdate` predicates
compare the corresponding field so checkbox selection does not rerender unchanged
cells. The Table adapter keeps normalized columns stable across selection changes;
named functions still receive the current component props.

The default `font-sans` and ConfigProvider `fontFamily` share the locally bundled
`AlibabaSans` font (Alibaba PuHuiTi 3.0, including Chinese glyphs). `font-mono`
and `fontFamilyCode` use system monospace fonts for code, with the same Chinese
font fallback. Highlight, Markdown code blocks, and the example source viewer
share the token-based syntax palette; default dark token colors target a
minimum 4.5:1 contrast against the code background. Named Highlight themes
retain their original palettes.

Sheet resolves CSS-variable font families in its own container before measuring
Canvas text. When web fonts finish loading, it clears cached text measurements
and recalculates the layout so content-sized headers and values remain readable.

The Vercel project root is this `docs/` directory. Vercel installs from
`docs/pyproject.toml` using the pinned PyPI component and startup-plugin releases;
it may generate a deployment-specific lockfile without the parent workspace.
No sibling checkout or inclusion of files outside the Root Directory is needed
for Python dependencies. Devtools Plus is fetched directly from Git. Keep the
shared root `uv.lock` for local workspace development; do not check in a second
lockfile under `docs/`.

Seeing a single `/fastapi` function in Vercel is expected: the Python application
dispatches its routes internally. A successful build does not prove a cold
function import succeeds. For `FUNCTION_INVOCATION_FAILED`, inspect runtime logs
with `npx vercel logs --deployment <deployment-url>` without filtering only
`level:error`: Python startup tracebacks can be labeled `info` by the platform.
On Hobby, keep the default recent runtime-log window rather than requesting
older logs outside the plan's retention.

Devtools Plus is installed by uv from the public fork
[`c0debeez/dash-devtools-plus`](https://github.com/c0debeez/dash-devtools-plus/tree/fix/host-theme),
pinned to commit `6677d519c865e2018a3e5de88cc03afe8b46a489` in
`[tool.uv.sources]`. It is based on upstream `v0.1.4`, with its original MIT
license and source revision preserved. Its controls, native toolbar skins,
monitoring charts and traceback frames follow the host light/dark theme without
resetting the selected skin. Built assets are included in the Git commit, so
installation needs neither npm nor a vendored package directory.

The standalone source clone is `/home/ubuntu/projects/dash-devtools-plus`:

```bash
cd /home/ubuntu/projects/dash-devtools-plus
git switch fix/host-theme
npm ci
npm run test:frontend
npm run build
```

After editing, commit and push the rebuilt assets, update the pinned `rev` in
this directory's `pyproject.toml`, then run `uv lock` and `uv sync` from the
application repository. Local source edits are not imported automatically by
the docs app. This dependency remains docs-only; it is not part of the component
library's published runtime requirements.

Vercel's configured build step publishes the checked-in assets to `public/assets`
for CDN delivery and excludes development sources from the
Python function. Dash layout, dependency, and callback JSON support gzip;
downloads, uploads, SSE, native NDJSON streams, and Socket.IO bypass it. The Select demo constructs its
100,000 options clientside instead of including them in the initial page response.

The standard Python function bundle limit is **500 MB uncompressed**; request
and response payloads are limited to **4.5 MB**. Hobby with Fluid compute allows
up to **300 seconds**, as configured in `vercel.json`. Check actual packaged size
with `vercel build`; compression does not bypass payload limits. No Node build
is required on Vercel because generated docs assets are checked in.

### Domain verification files

Place provider-issued TXT verification files directly in `docs/public/`, keeping
their original filename and bytes. For example, `public/WW_verify_example.txt`
is available at `/WW_verify_example.txt`, without a locale or Dash route prefix.
This supports enterprise WeChat and other services that verify a root TXT file.
Only use filenames containing ASCII letters, digits, underscores, dots and
hyphens, starting with a letter or digit. Do not use reserved names such as
`robots.txt`, hidden files, symlinks or subdirectories for this feature.

Local FastAPI registers exact GET/HEAD routes before Dash's fallback; restart
the app after adding or removing files. Responses preserve the file bytes and
use `text/plain`. Missing files do not return a successful Dash HTML page.
Vercel serves `public/` files directly as static resources, independently of
the local FastAPI handler. Everything placed there is intended to be public;
never put secrets or environment files in this directory.

Root TXT files in `public/` are ignored by Git but explicitly included by
`docs/.vercelignore` for local CLI deployments. From `docs/`, deploy with
`npx vercel --prod` after placing the file. A Git-based deployment or a fresh
checkout does not contain these ignored files: supply them securely in the
build environment, or redeploy from the local directory. Keep the local files
for subsequent CLI deployments; omitting them removes them from the next
deployment. `.env` and `.env.*` remain excluded from CLI uploads.

Check the exact target domain with `curl -i https://<domain>/<verification>.txt`:
expect 200, the original content and no login page or redirect. Vercel deployment
protection and domain-level redirects must also allow the provider's anonymous
request. See [Vercel static files](https://vercel.com/docs/frameworks/backend/fastapi)
and [.vercelignore](https://vercel.com/docs/deployments/vercel-ignore).
