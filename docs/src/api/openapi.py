"""Localized projections of the generated schema, using the main Babel catalogs."""

import copy
import hashlib
import json
from collections.abc import Iterator
from typing import Any, Literal

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response

from ..utils.i18n import translate

Locale = Literal["zh-cn", "en-us"]
TEXT_FIELDS = frozenset({"summary", "description", "title"})
DATA_FIELDS = frozenset({"example", "examples", "default", "enum", "const"})


def message_key(path: tuple[str, ...]) -> str:
    return "api_docs." + "/".join(part.replace("~", "~0").replace("/", "~1") for part in path)


def item_path(path: tuple[str, ...], index: int, item: Any) -> tuple[str, ...]:
    if path and path[-1] == "parameters" and isinstance(item, dict) and "name" in item:
        return (*path, item.get("in", "query"), item["name"])
    return (*path, str(index))


def example_slots(examples: dict, path: tuple[str, ...]) -> Iterator[tuple[Any, str | int, str, str]]:
    for name, example in examples.items():
        if isinstance(example, dict):
            for field in TEXT_FIELDS:
                if isinstance(example.get(field), str):
                    yield example, field, message_key((*path, name, field)), example[field]


def tag_slots(tags: list) -> Iterator[tuple[Any, str | int, str, str]]:
    for index, tag in enumerate(tags):
        if isinstance(tag, str):
            yield tags, index, message_key(("tags", tag)), tag
        elif isinstance(tag, dict) and isinstance(tag.get("name"), str):
            name = tag["name"]
            yield tag, "name", message_key(("tags", name)), name
            for field in TEXT_FIELDS:
                if isinstance(tag.get(field), str):
                    yield tag, field, message_key(("tags", name, field)), tag[field]


def metadata_slots(value: Any, path: tuple[str, ...] = ()) -> Iterator[tuple[Any, str | int, str, str]]:
    """Yield mutable locations for metadata only, excluding example payloads."""
    if isinstance(value, dict):
        for key, child in value.items():
            if key in TEXT_FIELDS and isinstance(child, str):
                yield value, key, message_key((*path, key)), child
            elif key == "tags" and isinstance(child, list):
                yield from tag_slots(child)
            elif key == "examples" and isinstance(child, dict):
                yield from example_slots(child, (*path, key))
            elif key not in DATA_FIELDS:
                yield from metadata_slots(child, (*path, key))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from metadata_slots(child, item_path(path, index, child))


def document_messages(value: Any) -> Iterator[tuple[str, str]]:
    for _, _, key, text in metadata_slots(value):
        yield key, text


def localized_document(source: dict, locale: Locale) -> dict:
    document = copy.deepcopy(source)

    for owner, field, key, text in metadata_slots(document):
        owner[field] = translate(key, locale, text)
    document["x-locale"] = locale
    return document


def source_document() -> dict:
    """Generate the same contracts without constructing Dash, for catalog checks."""
    from . import register_api

    app = FastAPI(title="OpenAPI Documentation", version="v0.0.1", docs_url=None, redoc_url=None)
    register_api(app)
    return app.openapi()


def register_openapi(app: FastAPI) -> None:
    app.openapi_url = "/api/openapi.json"

    @app.get("/api/openapi.json", include_in_schema=False)
    async def openapi_document(request: Request, locale: Locale = "zh-cn") -> Response:
        content = localized_document(app.openapi(), locale)
        root_path = request.scope.get("root_path", "").rstrip("/")
        if root_path:
            servers = content.get("servers", [])
            content["servers"] = [{"url": root_path}, *[server for server in servers if server.get("url") != root_path]]
        body = json.dumps(content, ensure_ascii=False, separators=(",", ":")).encode()
        etag = '"' + hashlib.sha256(body).hexdigest() + '"'
        headers = {"ETag": etag, "Content-Language": locale, "Cache-Control": "private, no-cache"}
        if request.headers.get("if-none-match") == etag:
            return Response(status_code=304, headers=headers)
        return JSONResponse(content, headers=headers)
