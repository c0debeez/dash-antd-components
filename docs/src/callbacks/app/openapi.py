"""Reference metadata stays server-driven; edited requests stay in the browser."""

import json

from dash import ALL, ClientsideFunction, Input, Output, State

import dash_antd_components as dac

from ...layouts.openapi import (
    METHOD_COLORS,
    body_example,
    body_fields,
    directory_items,
    label,
    model_contract,
    operation_detail,
    parameter_fields,
    parameter_reference,
    request_contract,
    response_contract,
)
from ...utils.openapi import media_example, operations, schema_example


def register_callbacks(app) -> None:
    app.clientside_callback(
        ClientsideFunction(namespace="openapi", function_name="authorize"),
        Output("openapi-auth", "data"),
        Input("openapi-authorize", "n_clicks"),
        Input("openapi-auth-save", "n_clicks"),
        Input("openapi-auth-clear", "n_clicks"),
        Input("openapi-auth-close", "n_clicks"),
        Input("openapi-authorization", "n_cancel"),
        State("openapi-token", "value"),
        State("openapi-headers", "value"),
        State("openapi-auth", "data"),
        State("openapi-ui", "data"),
        prevent_initial_call=True,
    )
    app.clientside_callback(
        ClientsideFunction(namespace="openapi", function_name="exampleView"),
        Output("openapi-view-sink", "children"),
        Input("openapi-example-view", "value"),
    )
    app.clientside_callback(
        ClientsideFunction(namespace="openapi", function_name="load"),
        Output("openapi-document", "data"),
        Output("openapi-load-error", "children"),
        Input("openapi-url", "data"),
        State("openapi-ui", "data"),
    )

    @app.callback(
        Output("openapi-menu", "items"),
        Output("openapi-menu", "activeKey"),
        Output("openapi-empty", "hidden"),
        Output("openapi-title", "children"),
        Output("openapi-version", "children"),
        Output("openapi-models", "children"),
        Input("openapi-document", "data"),
        Input("openapi-search", "value"),
        State("openapi-menu", "activeKey"),
        State("locale", "data"),
    )
    def update_directory(document, query, selected, locale):
        document = document or {}
        items = directory_items(operations(document), query or "")
        keys = [item["key"] for group in items for item in group["children"]]
        info = document.get("info", {})
        return (
            items,
            selected if selected in keys else next(iter(keys), ""),
            bool(keys),
            info.get("title", ""),
            info.get("version", ""),
            model_contract(document, locale),
        )

    @app.callback(
        Output("openapi-operation", "data"),
        Output("openapi-detail", "children"),
        Output("openapi-endpoint", "children"),
        Output("openapi-parameters", "children"),
        Output("openapi-debug-parameters", "children"),
        Output("openapi-request-schema", "children"),
        Output("openapi-menu", "selectedKeys"),
        Output("openapi-media", "options"),
        Output("openapi-media", "value"),
        Output("openapi-media", "disabled"),
        Output("openapi-debug", "disabled"),
        Output("openapi-response-code", "options"),
        Output("openapi-response-code", "value"),
        Input("openapi-menu", "activeKey"),
        Input("openapi-document", "data"),
        State("locale", "data"),
    )
    def select_operation(selected, document, locale):
        document = document or {}
        operation = next((op for op in operations(document) if op["key"] == selected), None)
        if not operation:
            return None, [], [], [], [], [], [], [], None, True, True, [], None
        media = list(operation.get("requestBody", {}).get("content", {}))
        operation["securitySchemes"] = document.get("components", {}).get("securitySchemes", {})
        codes = list(operation.get("responses", {}))
        endpoint = dac.Space(
            [
                dac.Tag(operation["method"], color=METHOD_COLORS.get(operation["method"], "default")),
                dac.Text(operation["path"], code=True),
            ],
            wrap=True,
        )
        return (
            operation,
            operation_detail(operation, document, locale),
            endpoint,
            parameter_reference(operation, document, locale),
            parameter_fields(operation, locale),
            request_contract(operation, document, locale),
            [selected],
            [{"label": item, "value": item} for item in media],
            "application/json" if "application/json" in media else next(iter(media), None),
            not bool(media),
            False,
            [{"label": code, "value": code} for code in codes],
            next(iter(codes), None),
        )

    @app.callback(
        Output("openapi-response-media", "options"),
        Output("openapi-response-media", "value"),
        Input("openapi-operation", "data"),
        Input("openapi-response-code", "value"),
    )
    def response_media(operation, code):
        content = (operation or {}).get("responses", {}).get(code, {}).get("content", {})
        return [{"label": media, "value": media} for media in content], next(iter(content), None)

    @app.callback(
        Output("openapi-responses", "children"),
        Output("openapi-response-example", "code"),
        Output("openapi-response-example", "language"),
        Output("openapi-generated", "hidden"),
        Input("openapi-operation", "data"),
        Input("openapi-response-code", "value"),
        Input("openapi-response-media", "value"),
        State("openapi-document", "data"),
        State("locale", "data"),
    )
    def response_document(operation, code, media, document, locale):
        if not operation:
            return [], "", "plain", True
        content = operation.get("responses", {}).get(code, {}).get("content", {}).get(media, {})
        sample, generated = media_example(content, document, mode="response")
        if media == "text/event-stream" and not sample:
            sample = "data: {}\n\n"
        text = (
            sample
            if isinstance(sample, str) and "json" not in (media or "")
            else json.dumps(sample, indent=2, ensure_ascii=False)
        )
        return (
            response_contract(operation, document, locale, code, media),
            text if content else "",
            "json" if "json" in (media or "") else "plain",
            not generated or not bool(content),
        )

    @app.callback(
        Output("openapi-template", "data"),
        Output("openapi-body-fields", "children"),
        Output("openapi-body-field", "hidden"),
        Output("openapi-media-field", "hidden"),
        Output("openapi-upload", "hidden"),
        Output("openapi-body-mode", "options"),
        Output("openapi-body-mode", "value"),
        Input("openapi-operation", "data"),
        Input("openapi-media", "value"),
        State("openapi-document", "data"),
        State("locale", "data"),
    )
    def update_body(operation, media, document, locale):
        operation, document = operation or {}, document or {}
        fields, definitions = body_fields(operation, media, document)
        template = {
            "key": operation.get("key"),
            "body": body_example(operation, media or "", document),
            "fields": definitions,
            "media": media,
            "parameters": [
                parameter.get(
                    "example", parameter.get("schema", {}).get("default", schema_example(parameter.get("schema", {}), document))
                )
                for parameter in operation.get("parameters", [])
            ],
        }
        return (
            template,
            fields,
            not bool(media),
            not bool(media),
            media != "multipart/form-data",
            [
                {"label": label("raw", locale), "value": "raw"},
                {"label": label("fields", locale), "value": "fields", "disabled": not bool(fields)},
            ],
            "raw",
        )

    app.clientside_callback(
        ClientsideFunction(namespace="openapi", function_name="syncBody"),
        Output("openapi-body", "value"),
        Input("openapi-template", "data"),
        Input("openapi-body-mode", "value"),
        Input({"type": "openapi-body-param", "index": ALL}, "value"),
        State("openapi-body", "value"),
    )
    app.clientside_callback(
        "function(mode) {return [mode === 'fields', mode !== 'fields'];}",
        Output("openapi-body", "hidden"),
        Output("openapi-body-fields", "hidden"),
        Input("openapi-body-mode", "value"),
    )
    app.clientside_callback(
        """function(clicks, operation) {
            const t=dash_clientside.callback_context.triggered||[];
            return Boolean(operation && clicks && t.some(x=>x.prop_id==='openapi-debug.n_clicks'));
        }""",
        Output("openapi-debugger", "open"),
        Input("openapi-debug", "n_clicks"),
        Input("openapi-operation", "data"),
    )
    app.clientside_callback(
        ClientsideFunction(namespace="openapi", function_name="examples"),
        Output("openapi-request-example", "code"),
        Output("openapi-request-example", "language"),
        Input("openapi-operation", "data"),
        Input("openapi-template", "data"),
        Input("openapi-example-language", "value"),
        State("openapi-url", "data"),
        State("openapi-ui", "data"),
    )
    app.clientside_callback(
        ClientsideFunction(namespace="openapi", function_name="executeAuthorized"),
        Output("openapi-status", "children"),
        Output("openapi-response", "code"),
        Output("openapi-response-headers", "code"),
        Output("openapi-download", "href"),
        Output("openapi-download", "hidden"),
        Input("openapi-send", "n_clicks"),
        Input("openapi-operation", "data"),
        State({"type": "openapi-param", "index": ALL}, "value"),
        State("openapi-media", "value"),
        State("openapi-body", "value"),
        State("openapi-auth", "data"),
        State("openapi-files", "contents"),
        State("openapi-files", "filename"),
        State("openapi-url", "data"),
        State("openapi-ui", "data"),
    )
    app.clientside_callback(
        ClientsideFunction(namespace="openapi", function_name="cancel"),
        Output("openapi-cancel-sink", "children"),
        Input("openapi-cancel", "n_clicks"),
        Input("openapi-debugger", "n_close"),
        prevent_initial_call=True,
    )
    app.clientside_callback(
        "function(names) {return (names || []).join(', ');}",
        Output("openapi-files-label", "children"),
        Input("openapi-files", "filename"),
    )
