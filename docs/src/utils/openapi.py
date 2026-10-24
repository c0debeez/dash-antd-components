"""JSON-safe OpenAPI inspection for the native Dash API explorer."""

from typing import Any, Literal

METHODS = frozenset({"get", "post", "put", "patch", "delete", "head", "options", "trace"})


def resolve_reference(value: Any, document: dict, seen: frozenset[str] = frozenset()) -> dict:
    """Resolve local JSON pointers without traversing cycles or fetching remote URLs."""
    if not isinstance(value, dict):
        return {}
    reference = value.get("$ref")
    if not isinstance(reference, str) or reference in seen or not reference.startswith("#/"):
        return value
    target: Any = document
    for part in reference[2:].split("/"):
        if not isinstance(target, dict):
            return value
        target = target.get(part.replace("~1", "/").replace("~0", "~"))
    if not isinstance(target, dict):
        return value
    return {**resolve_reference(target, document, seen | {reference}), **{k: v for k, v in value.items() if k != "$ref"}}


def schema_example(schema: Any, document: dict, depth: int = 0, mode: Literal["request", "response"] = "request") -> Any:
    """Build bounded, editable request examples, including composed/nullable schemas."""
    schema = resolve_reference(schema, document)
    if depth > 6:
        return None
    for name in ("example", "default", "const"):
        if name in schema:
            return schema[name]
    if schema.get("examples"):
        return schema["examples"][0]
    if schema.get("enum"):
        return schema["enum"][0]
    return composed_example(schema, document, depth, mode)


def composed_example(schema: dict, document: dict, depth: int, mode: Literal["request", "response"]) -> Any:
    """Compose structured examples while keeping cyclic schemas bounded."""
    for name in ("oneOf", "anyOf"):
        if schema.get(name):
            return schema_example(next((s for s in schema[name] if s.get("type") != "null"), {}), document, depth + 1, mode)
    if schema.get("allOf"):
        combined = {}
        for item in schema["allOf"]:
            example = schema_example(item, document, depth + 1, mode)
            if isinstance(example, dict):
                combined.update(example)
        return combined
    kind = schema.get("type")
    if isinstance(kind, list):
        kind = next((item for item in kind if item != "null"), "null")
    if kind == "object" or "properties" in schema:
        return {
            name: schema_example(value, document, depth + 1, mode)
            for name, value in schema.get("properties", {}).items()
            if not resolve_reference(value, document).get("readOnly" if mode == "request" else "writeOnly")
        }
    if kind == "array":
        return [schema_example(schema.get("items", {}), document, depth + 1, mode)]
    return {"integer": schema.get("minimum", 0), "number": schema.get("minimum", 0), "boolean": False, "null": None}.get(
        str(kind), ""
    )


def schema_type(schema: dict) -> str:
    if "$ref" in schema:
        return schema["$ref"].rsplit("/", 1)[-1]
    for union in ("oneOf", "anyOf", "allOf"):
        if schema.get(union):
            return f" {union} ".join(schema_type(item) for item in schema[union])
    kind = schema.get("type", "object" if "properties" in schema else "any")
    if isinstance(kind, list):
        return " | ".join(kind)
    if kind == "array":
        return f"array<{schema_type(schema.get('items', {}))}>"
    if schema.get("contentMediaType"):
        return f"{kind} ({schema['contentMediaType']})"
    return f"{kind} ({schema['format']})" if schema.get("format") else kind


def schema_children(schema: dict, document: dict, depth: int = 0) -> dict:
    """Resolve object composition while leaving recursive field expansion to the UI."""
    schema = resolve_reference(schema, document)
    properties = dict(schema.get("properties", {}))
    required = list(schema.get("required", []))
    if depth > 5:
        return {**schema, "properties": properties, "required": required}
    for item in schema.get("allOf", []):
        resolved = schema_children(item, document, depth + 1)
        properties.update(resolved.get("properties", {}))
        required.extend(resolved.get("required", []))
    return {**schema, "properties": properties, "required": required}


def media_example(content: dict, document: dict, mode: Literal["request", "response"] = "request") -> tuple[Any, bool]:
    if "example" in content:
        return content["example"], False
    if content.get("examples"):
        example = resolve_reference(next(iter(content["examples"].values())), document)
        if "value" in example:
            return example["value"], False
    schema = resolve_reference(content.get("schema", {}), document)
    if "example" in schema:
        return schema["example"], False
    if schema.get("examples"):
        return schema["examples"][0], False
    return schema_example(content.get("schema", {}), document, mode=mode), True


def operations(document: dict) -> list[dict]:
    """Merge path/operation parameters and retain security and request contracts."""
    result = []
    for path, raw_item in document.get("paths", {}).items():
        item = resolve_reference(raw_item, document)
        for method, operation in item.items():
            if method not in METHODS or not isinstance(operation, dict):
                continue
            parameters = {}
            for raw in [*item.get("parameters", []), *operation.get("parameters", [])]:
                parameter = resolve_reference(raw, document)
                parameter = {**parameter, "schema": resolve_reference(parameter.get("schema", {}), document)}
                parameters[(parameter.get("in"), parameter.get("name"))] = parameter
            body = resolve_reference(operation.get("requestBody", {}), document)
            body = {
                **body,
                "content": {
                    media: {**content, "schema": resolve_reference(content.get("schema", {}), document)}
                    for media, content in body.get("content", {}).items()
                },
            }
            result.append(
                {
                    **operation,
                    "key": f"{method.upper()} {path}",
                    "method": method.upper(),
                    "path": path,
                    "tags": operation.get("tags") or ["API"],
                    "parameters": list(parameters.values()),
                    "requestBody": body,
                    "responses": {k: resolve_reference(v, document) for k, v in operation.get("responses", {}).items()},
                    "security": operation.get("security", document.get("security", [])),
                }
            )
    return result
