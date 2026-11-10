"""Schema-driven API reference and request debugger in the shared Dash shell."""

import json
from collections import defaultdict
from typing import Any, Literal

from dash import dcc, html

import dash_antd_components as dac

from ..utils.i18n import catalog_messages, translate
from ..utils.openapi import media_example, resolve_reference, schema_children, schema_type

METHOD_COLORS = {"GET": "blue", "POST": "green", "PUT": "gold", "PATCH": "cyan", "DELETE": "red"}


def label(key: str, locale: str) -> str:
    return translate(f"ui.openapi_{key}", locale)


def ui_messages(locale: str) -> dict[str, str]:
    return {
        key.removeprefix("ui.openapi_"): value for key, value in catalog_messages(locale).items() if key.startswith("ui.openapi_")
    }


def code_view(code: str = "", language: Literal["json", "plain", "bash"] = "json", **props: Any):
    return dac.Highlight(code=code, language=language, copyable=True, wrapLongLines=True, theme="system", **props)


def authorization(locale: str):
    return dac.Modal(
        [
            dac.Title(label("bearer_http", locale), level=5),
            dac.Descriptions(
                items=[
                    {"key": "type", "label": label("auth_type", locale), "children": "http"},
                    {"key": "scheme", "label": label("auth_scheme", locale), "children": "bearer"},
                    {"key": "header", "label": label("auth_header", locale), "children": "Authorization"},
                    {"key": "in", "label": label("auth_location", locale), "children": "header"},
                ],
                column=1,
                size="small",
            ),
            dac.Paragraph(label("bearer_help", locale)),
            dac.Paragraph(dac.Text("Authorization: Bearer <token>", code=True)),
            dac.Form(
                [
                    dac.FormItem(
                        dac.Input(id="openapi-token", value="", type="password", autoComplete="off"),
                        label=label("bearer", locale),
                        htmlFor="openapi-token",
                    ),
                    dac.FormItem(
                        dac.TextAreaInput(id="openapi-headers", value="{}", rows=4, className="font-mono"),
                        label=label("headers", locale),
                        htmlFor="openapi-headers",
                    ),
                ],
                layout="vertical",
                autoComplete="off",
            ),
            dac.Text(label("security_note", locale), type="secondary"),
            html.Div(id="openapi-auth-error", role="alert"),
        ],
        id="openapi-authorization",
        title=label("authorize", locale),
        open=False,
        forceRender=True,
        destroyOnHidden=False,
        footer=dac.Space(
            [
                dac.Button(
                    label("clear_authorization", locale),
                    id="openapi-auth-clear",
                    danger=True,
                    type="primary",
                    icon=dac.Icon(icon="delete-filled"),
                ),
                dac.Button(label("close", locale), id="openapi-auth-close"),
                dac.Button(label("authorize", locale), id="openapi-auth-save", type="primary"),
            ],
            wrap=True,
        ),
    )


def debugger(locale: str):
    return dac.Drawer(
        [
            html.Div(id="openapi-debug-parameters"),
            dac.Form(
                [
                    dac.FormItem(
                        dac.Select(id="openapi-media", options=[], disabled=True),
                        id="openapi-media-field",
                        label=label("content_type", locale),
                        htmlFor="openapi-media",
                    ),
                    html.Div(
                        [
                            dac.Segmented(
                                id="openapi-body-mode",
                                value="raw",
                                options=[
                                    {"label": label("raw", locale), "value": "raw"},
                                    {"label": label("fields", locale), "value": "fields"},
                                ],
                            ),
                            html.Div(id="openapi-body-fields", hidden=True),
                            dac.TextAreaInput(id="openapi-body", value="", rows=10, className="font-mono"),
                        ],
                        id="openapi-body-field",
                        hidden=True,
                    ),
                    html.Div(
                        [
                            dcc.Upload(
                                dac.Button(label("files", locale), icon=dac.Icon(icon="upload-outlined")),
                                id="openapi-files",
                                multiple=True,
                                max_size=10 * 1024 * 1024,
                            ),
                            html.Span(id="openapi-files-label"),
                        ],
                        id="openapi-upload",
                        hidden=True,
                    ),
                    dac.Space(
                        [
                            dac.Button(
                                label("send", locale),
                                id="openapi-send",
                                type="primary",
                                disabled=True,
                                icon=dac.Icon(icon="caret-right-filled"),
                            ),
                        ],
                        className="openapi-actions",
                    ),
                ],
                layout="vertical",
                autoComplete="off",
            ),
            html.Span(id="openapi-cancel-sink", hidden=True),
            dac.Title(label("response", locale), level=4),
            html.Div(id="openapi-status", role="status", className="openapi-status"),
            html.A(label("download", locale), id="openapi-download", hidden=True, download="response"),
            dac.Tabs(
                items=[
                    {
                        "key": "body",
                        "label": label("body", locale),
                        "forceRender": True,
                        "children": code_view(language="plain", id="openapi-response"),
                    },
                    {
                        "key": "headers",
                        "label": label("response_headers", locale),
                        "forceRender": True,
                        "children": code_view(id="openapi-response-headers"),
                    },
                ]
            ),
        ],
        id="openapi-debugger",
        open=False,
        forceRender=True,
        size="min(780px, 100vw)",
        title=label("debug", locale),
        rootClassName="openapi-debugger",
        destroyOnHidden=False,
    )


def openapi_page(get_relative_path, locale: str):
    return html.Div(
        [
            dcc.Store(id="openapi-url", data=get_relative_path("/api/openapi.json") + f"?locale={locale}"),
            dcc.Store(id="openapi-ui", data=ui_messages(locale)),
            dcc.Store(id="openapi-document"),
            dcc.Store(id="openapi-operation"),
            dcc.Store(id="openapi-template"),
            dcc.Store(id="openapi-auth", storage_type="memory", data={}),
            html.Span(id="openapi-view-sink", hidden=True),
            html.Div(
                [
                    dac.Text(id="openapi-title"),
                    dac.Text(id="openapi-version", type="secondary"),
                    dac.Button(
                        label("authorize", locale),
                        id="openapi-authorize",
                        icon=dac.Icon(icon="unlock-outlined"),
                        className="openapi-authorize",
                    ),
                ],
                className="openapi-heading",
            ),
            dac.Spin(id="openapi-loading", spinning=True),
            html.Div(id="openapi-load-error", role="alert"),
            html.Div(
                [
                    html.Aside(
                        html.Details(
                            [
                                html.Summary(label("documentation", locale)),
                                dac.Input(
                                    id="openapi-search",
                                    placeholder=label("search", locale),
                                    allowClear=True,
                                    debounce=150,
                                    prefix=dac.Icon(icon="search-outlined"),
                                ),
                                dac.Menu(id="openapi-menu", items=[], mode="inline", className="openapi-menu"),
                                dac.Empty(id="openapi-empty", description=label("empty", locale), hidden=True),
                            ],
                            id="openapi-directory-details",
                            open=True,
                        ),
                        className="openapi-directory",
                    ),
                    html.Article(
                        [
                            html.Div(id="openapi-detail"),
                            html.Div(
                                [
                                    html.Div(id="openapi-endpoint"),
                                    dac.Button(
                                        label("debug", locale),
                                        id="openapi-debug",
                                        type="primary",
                                        icon=dac.Icon(icon="caret-right-filled"),
                                        disabled=True,
                                    ),
                                ],
                                className="openapi-endpoint-bar",
                            ),
                            html.Div(id="openapi-parameters"),
                            html.Div(id="openapi-request-schema"),
                            dac.Title(label("responses", locale), level=4),
                            dac.Space(
                                [
                                    dac.Select(id="openapi-response-code", options=[], style={"minWidth": 100}),
                                    dac.Select(id="openapi-response-media", options=[], style={"minWidth": 180}),
                                ],
                                wrap=True,
                            ),
                            html.Div(id="openapi-responses"),
                            dac.Collapse(
                                items=[
                                    {
                                        "key": "models",
                                        "label": label("models", locale),
                                        "forceRender": True,
                                        "children": html.Div(id="openapi-models"),
                                    }
                                ]
                            ),
                        ],
                        className="openapi-reference",
                    ),
                    examples_panel(locale),
                ],
                className="openapi-grid",
            ),
            debugger(locale),
            authorization(locale),
        ],
        id="openapi-explorer",
    )


def examples_panel(locale: str):
    return html.Aside(
        [
            dac.Segmented(
                id="openapi-example-view",
                value="request",
                options=[
                    {"label": label("request_example", locale), "value": "request"},
                    {"label": label("response_example", locale), "value": "response"},
                ],
                className="openapi-example-view",
            ),
            html.Div(
                [
                    dac.Title(label("request_example", locale), level=5),
                    dac.Segmented(
                        id="openapi-example-language",
                        value="shell",
                        options=[
                            {"label": "cURL", "value": "shell"},
                            {"label": "JavaScript", "value": "javascript"},
                            {"label": "Python", "value": "python"},
                        ],
                    ),
                    code_view(language="bash", id="openapi-request-example"),
                ],
                id="openapi-request-panel",
            ),
            html.Div(
                [
                    dac.Title(label("response_example", locale), level=5),
                    dac.Text(label("generated", locale), id="openapi-generated", type="secondary"),
                    code_view(id="openapi-response-example"),
                ],
                id="openapi-response-panel",
            ),
        ],
        className="openapi-examples",
    )


def directory_items(operations: list[dict], query: str) -> list[dict]:
    groups: dict[str, list] = defaultdict(list)
    for operation in operations:
        searchable = " ".join([operation["key"], operation.get("summary", ""), *operation["tags"]]).lower()
        if query.lower().strip() not in searchable:
            continue
        groups[operation["tags"][0]].append(
            {
                "key": operation["key"],
                "title": operation["path"],
                "label": html.Div(
                    [
                        html.Span(operation.get("summary") or operation["path"], className="openapi-menu-title"),
                        dac.Tag(operation["method"], color=METHOD_COLORS.get(operation["method"], "default")),
                    ],
                    className="openapi-menu-label",
                ),
            }
        )
    return [{"type": "group", "label": tag, "key": f"tag:{tag}", "children": items} for tag, items in groups.items()]


def operation_detail(operation: dict, document: dict, locale: str):
    return html.Div(
        [
            dac.Text(" / ".join(operation["tags"]), type="secondary"),
            dac.Title(operation.get("summary") or operation["path"], level=2),
            dac.Paragraph(operation.get("description", ""), className="openapi-description"),
            dac.Tag(label("deprecated", locale), color="warning") if operation.get("deprecated") else None,
            dac.Collapse(
                items=[
                    {
                        "key": "security",
                        "label": label("security", locale),
                        "children": [
                            dac.Paragraph(label("security_note", locale), className="openapi-description"),
                            code_view(json.dumps(operation["security"], indent=2, ensure_ascii=False)),
                        ],
                    }
                ]
            )
            if operation.get("security")
            else None,
        ]
    )


def field_control(schema: dict, value: Any, identity: dict, disabled: bool = False):
    if schema.get("anyOf") or schema.get("oneOf"):
        schema = next((item for item in schema.get("anyOf", schema.get("oneOf", [])) if item.get("type") != "null"), schema)
    kind = schema.get("type")
    if isinstance(kind, list):
        kind = next((item for item in kind if item != "null"), "string")
    if kind == "boolean":
        return dac.Switch(id=identity, value=bool(value), disabled=disabled)
    if schema.get("enum"):
        return dac.Select(
            id=identity,
            value=value if value != "" else None,
            options=[{"label": str(v), "value": v} for v in schema["enum"]],
            allowClear=True,
            disabled=disabled,
        )
    if kind in {"integer", "number"}:
        return dac.InputNumber(
            id=identity,
            value=value if value != "" else None,
            min=schema.get("minimum"),
            max=schema.get("maximum"),
            precision=0 if kind == "integer" else None,
            disabled=disabled,
            style={"width": "100%"},
        )
    if not isinstance(value, str):
        value = json.dumps(value, ensure_ascii=False)
    if kind in {"object", "array"}:
        return dac.TextAreaInput(id=identity, value=value, rows=3, disabled=disabled, className="font-mono")
    return dac.Input(
        id=identity,
        value=value,
        disabled=disabled,
        autoComplete="off",
        maxLength=schema.get("maxLength"),
        type="password" if schema.get("format") == "password" else "text",
    )


def parameter_fields(operation: dict, locale: str):
    fields = []
    for index, parameter in enumerate(operation["parameters"]):
        schema = parameter.get("schema", {})
        value = parameter.get("example", schema.get("default", ""))
        identity = {"type": "openapi-param", "index": index}
        fields.append(
            dac.FormItem(
                field_control(schema, value, identity, parameter.get("in") == "cookie"),
                label=f"{parameter.get('name')} ({parameter.get('in')})",
                required=parameter.get("required", False),
                htmlFor=json.dumps(identity, sort_keys=True, separators=(",", ":")),
                extra=parameter.get("description", "") or (label("cookie", locale) if parameter.get("in") == "cookie" else None),
            )
        )
    return (
        dac.Form(fields, layout="vertical", autoComplete="off")
        if fields
        else dac.Text(label("no_parameters", locale), type="secondary")
    )


def field_reference(
    name: str, raw: dict, required: bool | None, document: dict, locale: str, depth: int = 0, mode: str = "request"
):
    schema = schema_children(raw, document)
    flags = [key for key in ("readOnly", "writeOnly", "deprecated") if schema.get(key)]
    metadata = []
    for key in (
        "default",
        "example",
        "enum",
        "const",
        "minimum",
        "maximum",
        "minLength",
        "maxLength",
        "pattern",
        "minItems",
        "maxItems",
    ):
        if key in schema:
            title = label(
                {
                    "const": "constant",
                    "minLength": "min_length",
                    "maxLength": "max_length",
                    "minItems": "min_items",
                    "maxItems": "max_items",
                }.get(key, key),
                locale,
            )
            metadata.append(
                html.Div(
                    [dac.Text(f"{title}: ", type="secondary"), dac.Text(json.dumps(schema[key], ensure_ascii=False), code=True)]
                )
            )
    children = []
    if depth < 5:
        for child, definition in schema.get("properties", {}).items():
            resolved = resolve_reference(definition, document)
            if resolved.get("readOnly" if mode == "request" else "writeOnly"):
                continue
            children.append(
                field_reference(child, definition, child in schema.get("required", []), document, locale, depth + 1, mode)
            )
        if schema.get("items"):
            children.append(field_reference("items", schema["items"], False, document, locale, depth + 1, mode))
        for union in ("oneOf", "anyOf"):
            for index, definition in enumerate(schema.get(union, [])):
                children.append(field_reference(f"{union} {index + 1}", definition, False, document, locale, depth + 1, mode))
    return html.Div(
        [
            html.Div(
                [
                    dac.Text(name, code=True),
                    dac.Text(schema_type(raw), type="secondary"),
                    dac.Tag(label("required" if required else "optional", locale), color="warning" if required else "default")
                    if required is not None
                    else None,
                    *[
                        dac.Tag(label({"readOnly": "read_only", "writeOnly": "write_only"}.get(flag, flag), locale))
                        for flag in flags
                    ],
                ],
                className="openapi-field-heading",
            ),
            dac.Paragraph(schema.get("description", ""), className="openapi-description"),
            *metadata,
            html.Details(
                [html.Summary(label("example", locale)), code_view(json.dumps(schema["examples"], indent=2, ensure_ascii=False))]
            )
            if schema.get("examples")
            else None,
            html.Details([html.Summary(schema.get("title") or label("fields", locale)), *children], open=depth == 0)
            if children
            else None,
        ],
        className="openapi-field",
    )


def reference_schema(field: dict) -> dict:
    return {
        **field.get("schema", {}),
        **{key: field[key] for key in ("description", "example", "deprecated") if key in field},
    }


def parameter_reference(operation: dict, document: dict, locale: str):
    sections = []
    for location in ("path", "query", "header", "cookie"):
        fields = [parameter for parameter in operation["parameters"] if parameter.get("in") == location]
        if fields:
            sections.append(
                html.Section(
                    [
                        dac.Title(label(f"{location}_parameters", locale), level=5),
                        *[
                            field_reference(
                                field["name"],
                                reference_schema(field),
                                field.get("required", False),
                                document,
                                locale,
                            )
                            for field in fields
                        ],
                    ],
                    className="openapi-parameter-group",
                )
            )
    return [dac.Title(label("parameters", locale), level=4), *sections] if sections else []


def request_contract(operation: dict, document: dict, locale: str):
    content = operation.get("requestBody", {}).get("content", {})
    if not content:
        return []
    return [
        dac.Title(label("body_schema", locale), level=4),
        dac.Tabs(
            items=[
                {
                    "key": media,
                    "label": media,
                    "children": field_reference(
                        label("body", locale),
                        value.get("schema", {}),
                        operation["requestBody"].get("required", False),
                        document,
                        locale,
                    ),
                }
                for media, value in content.items()
            ]
        ),
    ]


def response_contract(operation: dict, document: dict, locale: str, code: str, media: str):
    response = operation.get("responses", {}).get(code, {})
    content = response.get("content", {}).get(media, {})
    return [
        dac.Paragraph(response.get("description", ""), className="openapi-description"),
        field_reference(label("body", locale), content.get("schema", {}), None, document, locale, mode="response")
        if content
        else None,
        *[
            field_reference(
                name,
                reference_schema(header),
                header.get("required", False),
                document,
                locale,
                mode="response",
            )
            for name, header in response.get("headers", {}).items()
        ],
    ]


def model_contract(document: dict, locale: str):
    return dac.Collapse(
        items=[
            {
                "key": name,
                "label": schema.get("title", name),
                "children": field_reference(name, schema, None, document, locale, mode="response"),
            }
            for name, schema in document.get("components", {}).get("schemas", {}).items()
        ]
    )


def body_example(operation: dict, media: str, document: dict) -> str:
    content = operation.get("requestBody", {}).get("content", {}).get(media, {})
    if not content:
        return ""
    example, _ = media_example(content, document)
    return example if isinstance(example, str) and "json" not in media else json.dumps(example, indent=2, ensure_ascii=False)


def body_fields(operation: dict, media: str, document: dict):
    content = operation.get("requestBody", {}).get("content", {}).get(media, {})
    schema = schema_children(content.get("schema", {}), document)
    sample, _ = media_example(content, document)
    sample = sample if isinstance(sample, dict) else {}
    fields = []
    definitions = []
    for name, definition in schema.get("properties", {}).items():
        definition = resolve_reference(definition, document)
        if (
            definition.get("readOnly")
            or definition.get("format") == "binary"
            or definition.get("contentMediaType")
            or definition.get("items", {}).get("contentMediaType")
            or definition.get("items", {}).get("format") == "binary"
        ):
            continue
        definitions.append({"name": name, "schema": definition})
        fields.append(
            dac.FormItem(
                field_control(definition, sample.get(name, ""), {"type": "openapi-body-param", "index": len(definitions) - 1}),
                label=name,
                required=name in schema.get("required", []),
                extra=definition.get("description"),
            )
        )
    return fields, definitions
