# Dash Antd Components documentation

This directory contains the Dash/FastAPI documentation app and is the Vercel
project root. Python dependencies are declared in `pyproject.toml` and resolved
in the repository's shared `uv.lock`. Docs-only JavaScript tooling lives in
`package.json` and uses the shared root `pnpm-lock.yaml`.

Install from the repository root, then run docs tasks from this directory:

```bash
uv sync --python 3.13 --package dash-ant-design-docs
pnpm install
cd docs
uv run --group dev poe build
uv run --group dev poe check
uv run --group dev --group test poe typecheck
uv run --group dev poe serve
```

For browser tests, pytest, and full type checking (including tests and build
scripts), install the docs development and test groups with
`uv sync --python 3.13 --package dash-ant-design-docs --group dev --group test`.

Change documentation dependencies in this directory's `pyproject.toml` and
run `uv lock` at the repository root. The component package and vendored
`packages/dash-splash-plugin` are editable workspace dependencies. Do not add
a nested `uv.lock` or virtual environment. Pyright uses the root `.venv`.
Tailwind and Pyright belong to this directory's `package.json`; TypeScript
remains in the component package. Do not add a nested pnpm lockfile.

The app lives in `src/`, demos in `src/layouts/`, callbacks in `src/callbacks/`,
and documentation prose in `src/resources/markdown/`. Run
`uv run --group dev poe translate-update` after changing translatable text, then rebuild
and check docs. Generated API metadata comes from the installed component package.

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
to avoid concurrent workers rotating the same file. Both sinks are queued while
the app runs. Shutdown drains and replaces the application's queue-backed sinks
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
summary when they finish or fail, sharing one request ID. `first_response_ms`
measures response-header latency, not time to the first generated event or token.
Slow thresholds distinguish page rendering, normal callbacks and API work; JSONL
completion records include `slow_kind` and the applied `slow_threshold_ms`.
The terminal uses Uvicorn-style level prefixes and ordinary HTTP access lines.
Timestamps, request IDs, timing and callback diagnostics remain in JSONL rather
than expanding every terminal line:

```text
INFO:     Application startup complete.
INFO:     127.0.0.1:53124 - "GET /components/form HTTP/1.1" 200 OK
INFO:     Navigate to /components/button
INFO:     127.0.0.1:53124 - "POST /api/upload HTTP/1.1" 200 OK
ERROR:    Dash callback failed: app.routing.render_route on /components/form
INFO:     Application shutdown complete.
```

Dash SPA navigation is a POST callback, not a new HTTP GET for the page. A
successful page-render callback emits `Navigate to ...` only when its browser's
rendered page state differs from the destination. Locale-only renders and repeated
renders of the same page do not emit another navigation event. There is no shared
last-page cache by IP or user, so independent tabs do not suppress each other's
navigation. The normal HTTP address remains separate from virtual page context.
Client addresses come from ASGI scope, after the server's configured trusted-proxy
handling; this logger never interprets X-Forwarded-For directly.
Only registered documentation and example paths are accepted. Declared
`location.pathname` or `route.data` callback values take precedence over a
same-origin Referer, so navigation records show the new page rather than the
previous page. Query strings, hashes, arbitrary URLs and unrecognized route keys
are omitted. JSONL includes `page_path` and `page_source`; unavailable page context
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
Successful static assets, reload polling, bootstrap layout/dependency requests,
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
stdout. Socket.IO's own transport is outside the FastAPI HTTP middleware; its
standard logs are still forwarded to Loguru.
Owned terminal/JSONL sinks additionally redact common credential assignments,
Bearer/Basic credentials, URL userinfo and recognizable API keys, including
structured extra fields and exception chains. This is best-effort defense, not
a guarantee for arbitrary secret formats. Never deliberately log credentials,
raw prompts or complete user payloads. Third-party sinks added independently
must implement their own redaction policy.

Chart and Infographic LLM demos replay checked-in results from
`src/resources/llm/`; deployed requests never contact OpenAI and do not need an
API key. Their "view example code" panels still show live integration examples.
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
`docs/pyproject.toml` and the shared root `uv.lock`; both the component and
the bundled startup plugin are workspace dependencies. Enable Vercel's
inclusion of source files outside the Root Directory so it can read the
workspace root and `packages/dash-splash-plugin`.

Vercel's configured build step publishes the checked-in assets to `public/assets`
for CDN delivery and excludes the large original PDF gallery assets from the
Python function. Dash layout, dependency, and callback JSON support gzip;
downloads, uploads, SSE, and Socket.IO bypass it. The Select demo constructs its
100,000 options clientside instead of including them in the initial page response.

The standard Python function bundle limit is **500 MB uncompressed**; request
and response payloads are limited to **4.5 MB**. Hobby with Fluid compute allows
up to **300 seconds**, as configured in `vercel.json`. Check actual packaged size
with `vercel build`; compression does not bypass payload limits. No Node build
is required on Vercel because generated docs assets are checked in.
