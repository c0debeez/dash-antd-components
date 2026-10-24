"""API inventory, real response types and complete localized schema projections."""

import copy

from fastapi.testclient import TestClient
from src.api.openapi import document_messages, localized_document, source_document
from src.api.services.examples import simulated_llm_events
from src.layouts.openapi import body_example, field_control, reference_schema
from src.utils.i18n import catalog_messages
from src.utils.openapi import media_example, operations

from src import create_app


def test_every_metadata_string_has_bilingual_catalog_entries():
    source = source_document()
    messages = dict(document_messages(source))
    for locale in ("zh-cn", "en-us"):
        catalog = catalog_messages(locale)
        assert not (messages.keys() - catalog.keys())
        assert all(catalog[key] for key in messages)
    assert "/api/chart/examples" not in source["paths"]


def test_localization_does_not_change_identifiers_values_or_shared_cache():
    source = source_document()
    original = copy.deepcopy(source)
    chinese = localized_document(source, "zh-cn")
    english = localized_document(source, "en-us")
    assert source == original
    assert chinese["info"]["title"] == "API 文档"
    assert english["info"]["title"] == "OpenAPI Documentation"
    assert chinese["paths"].keys() == english["paths"].keys()
    for path, methods in source["paths"].items():
        for method, operation in methods.items():
            assert chinese["paths"][path][method]["operationId"] == operation["operationId"]
    source_schemas = source["components"]["schemas"]
    zh_schemas = chinese["components"]["schemas"]
    for name, schema in source_schemas.items():
        assert zh_schemas[name]["properties"].keys() == schema["properties"].keys()
        for field, definition in schema["properties"].items():
            for key in ("enum", "default", "example", "examples"):
                assert zh_schemas[name]["properties"][field].get(key) == definition.get(key)


def test_parameter_translation_keys_do_not_depend_on_order_and_examples_keep_payloads():
    source = {
        "paths": {
            "/test": {
                "get": {
                    "parameters": [
                        {"name": "q", "in": "query", "description": "Query"},
                        {"name": "id", "in": "path", "description": "Identifier"},
                    ],
                    "responses": {
                        "200": {
                            "content": {
                                "application/json": {
                                    "examples": {
                                        "sample": {
                                            "summary": "Sample response",
                                            "value": {"title": "Business title", "description": "Untouched"},
                                        }
                                    }
                                }
                            }
                        }
                    },
                }
            }
        }
    }
    messages = dict(document_messages(source))
    source["paths"]["/test"]["get"]["parameters"].reverse()
    assert dict(document_messages(source)) == messages
    assert not any("Business title" == value for value in messages.values())
    assert any(value == "Sample response" for value in messages.values())
    assert (
        localized_document(source, "zh-cn")["paths"]["/test"]["get"]["responses"] == source["paths"]["/test"]["get"]["responses"]
    )


def test_localized_schema_http_cache_and_validation():
    app = create_app({"TESTING": True})
    with TestClient(app) as client:
        zh = client.get("/api/openapi.json", params={"locale": "zh-cn"})
        en = client.get("/api/openapi.json", params={"locale": "en-us"})
        assert zh.status_code == en.status_code == 200
        assert zh.headers["content-language"] == "zh-cn"
        assert zh.headers["etag"] != en.headers["etag"]
        assert client.get("/api/openapi.json?locale=zh-cn", headers={"if-none-match": zh.headers["etag"]}).status_code == 304
        assert client.get("/api/openapi.json?locale=invalid").status_code == 422
        assert app.openapi()["info"]["title"] == "OpenAPI Documentation"


def test_schema_mount_prefix_is_projected_without_mutating_the_cache():
    app = create_app({"TESTING": True})
    original = copy.deepcopy(app.openapi())
    with TestClient(app, root_path="/reference") as client:
        response = client.get("/api/openapi.json")
        assert response.status_code == 200
        assert response.json()["servers"][0] == {"url": "/reference"}
    assert app.openapi() == original


def test_upload_download_and_event_stream_contracts_match_real_responses():
    app = create_app({"TESTING": True})
    schema = app.openapi()
    stream_paths = {
        "/api/event-source-get": "get",
        "/api/event-source-post": "post",
        "/api/chart/generate": "post",
        "/infographic-llm-sse": "post",
        "/markdown-sse": "get",
        "/markdown-syntax-sse": "get",
    }
    for path, method in stream_paths.items():
        assert set(schema["paths"][path][method]["responses"]["200"]["content"]) == {"text/event-stream"}
        assert schema["paths"][path][method]["responses"]["200"]["headers"]["Cache-Control"]["required"] is True
    upload_schema = schema["paths"]["/api/upload"]["post"]["requestBody"]["content"]["multipart/form-data"]["schema"]
    assert "file" in upload_schema["required"]
    assert upload_schema["properties"]["file"]["items"]["contentMediaType"] == "application/octet-stream"
    with TestClient(app) as client:
        upload = client.post("/api/upload", files=[("file", ("a.txt", b"hello", "text/plain"))])
        assert upload.status_code == 200
        assert upload.json()["files"][0] == {"name": "a.txt", "size": 5, "contentType": "text/plain"}
        assert client.post("/api/upload").status_code == 400
        download = client.get("/api/button-download")
        assert download.headers["content-type"].startswith("text/plain")
        assert "attachment" in download.headers["content-disposition"]
        stream = client.get("/markdown-syntax-sse?demo=mixed&locale=en-us")
        assert stream.headers["content-type"].startswith("text/event-stream")
        assert "data:" in stream.text


def test_prerecorded_generation_request_examples_are_valid_business_inputs():
    app = create_app({"TESTING": True})
    document = app.openapi()
    with TestClient(app) as client:
        for path in ("/api/chart/generate", "/infographic-llm-sse"):
            operation = next(item for item in operations(document) if item["path"] == path)
            body = body_example(operation, "application/json", document)
            response = client.post(path, content=body, headers={"content-type": "application/json"})
            assert response.status_code == 200
            assert "data:" in response.text
            assert "event: llm-error" not in response.text


def test_simulated_events_use_valid_multiline_sse_framing():
    events = list(simulated_llm_events("test"))
    for event in events:
        assert all(line.startswith(("id:", "data:")) for line in event.splitlines() if line)
    payload = "".join(
        "\n".join(line.removeprefix("data: ") for line in event.splitlines() if line.startswith("data:")) for event in events
    )
    assert "\n\n" in payload
    assert "Server-Sent Events" in payload


def test_schema_controls_and_explicit_response_examples():
    schema = {"type": "string", "description": "Schema description"}
    assert reference_schema({"schema": schema, "example": "sample"}) == {**schema, "example": "sample"}
    assert schema == {"type": "string", "description": "Schema description"}
    for schema, value, component in (
        ({"type": "boolean", "enum": [False, True]}, False, "Switch"),
        ({"type": "integer"}, 0, "InputNumber"),
        ({"type": "string", "enum": ["a", "b"]}, "a", "Select"),
        ({"type": "string"}, "", "Input"),
    ):
        widget = field_control(schema, value, {"type": "test", "index": 0}).to_plotly_json()
        assert widget["type"] == component
        assert widget["props"]["value"] == value
    document = source_document()
    content = document["paths"]["/api/upload"]["post"]["responses"]["200"]["content"]["application/json"]
    example, generated = media_example(content, document, mode="response")
    assert not generated
    assert example["success"] is True
