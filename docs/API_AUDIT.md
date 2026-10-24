# Documentation API Inventory

The reference page is generated from FastAPI's OpenAPI schema, not this inventory.
Internal Dash, MCP and Socket.IO transport routes are not business REST endpoints.

| Operation | Consumer | Decision |
| --- | --- | --- |
| GET `/api/button-download` | Button download demo | Retain |
| POST `/api/upload` | Upload and ImgCrop demos | Retain; document multipart files and errors |
| GET `/api/event-source-get` | EventSource demo | Retain; document SSE |
| POST `/api/event-source-post` | EventSource demo | Retain; document SSE |
| POST `/api/chart/generate` | Chart prerecorded-generation demo | Retain; document SSE and valid prompt examples |
| POST `/infographic-llm-sse` | Infographic prerecorded-generation demo | Retain; document SSE and valid prompt examples |
| GET `/markdown-sse` | Markdown streaming demo | Retain; document SSE |
| GET `/markdown-syntax-sse` | Markdown syntax-streaming demos | Retain; document SSE |
| POST `/api/socketio/tasks` | Typed backend client and Socket.IO callbacks | Retain |
| POST `/api/socketio/tasks/cancel` | Typed backend client and Socket.IO callbacks | Retain |
| GET `/api/chart/examples` | No executing site or MCP consumer found; tests only | Remove HTTP facade |

Chart example retrieval remains an internal service used by generation. Removing
the unused HTTP facade does not remove its index, retrieval service or tests.
No published external compatibility contract for that facade was found in this
repository. External consumers cannot be established from repository inspection.

Uploads return metadata without persisting files. Chart and Infographic generation
serve prerecorded demonstrations, not a general-purpose live model service.
SSE response content types and proxy-buffering headers are represented in OpenAPI.
Endpoint summaries, descriptions, schema labels and reference UI text use the main
Babel catalogs; identifiers, enum values and example payloads remain unchanged.
