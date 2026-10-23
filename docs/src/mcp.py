"""MCP tools for the Dash Antd Components documentation application."""

from __future__ import annotations

import difflib
import json
from functools import lru_cache
from typing import Any, Literal

from dash.mcp import configure_mcp_server, mcp_enabled

import dash_antd_components as dac

from .api.services.chart_retrieval import search_chart_examples
from .config import API_PATH
from .layouts.registry import DEMOS
from .metadata import ANTD_VERSION, PACKAGE_METADATA
from .utils.catalog import CATEGORY_TITLES, PAGES_BY_KEY
from .utils.i18n import category_title, component_api_description, page_title

Locale = Literal["zh-cn", "en-us"]

SUPPORTED_LOCALES: tuple[Locale, ...] = ("zh-cn", "en-us")
MCP_TOOL_NAMES = (
    "dac_get_library_info",
    "dac_list_components",
    "dac_get_component",
    "dac_search_props",
    "dac_get_examples",
    "dac_search_chart_examples",
)


@lru_cache(maxsize=1)
def api_payload() -> dict[str, Any]:
    """Load the generated API catalog once per documentation process."""
    return json.loads(API_PATH.read_text(encoding="utf-8"))


def validate_locale(locale: str) -> Locale:
    for supported in SUPPORTED_LOCALES:
        if locale == supported:
            return supported
    raise ValueError(f"Unsupported locale {locale}; expected one of {list(SUPPORTED_LOCALES)}")


def validate_limit(value: int, *, maximum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("limit must be an integer")
    if value < 1 or value > maximum:
        raise ValueError(f"limit must be between 1 and {maximum}")
    return value


def component_catalog() -> dict[str, dict[str, Any]]:
    return api_payload()["components"]


def component_suggestions(component: str) -> list[str]:
    names = list(component_catalog())
    normalized = component.casefold()
    contains = [name for name in names if normalized in name.casefold() or name.casefold() in normalized]
    close = difflib.get_close_matches(component, names, n=8, cutoff=0.35)
    return list(dict.fromkeys([*contains, *close]))[:8]


def get_component_definition(component: str) -> dict[str, Any]:
    definition = component_catalog().get(component)
    if definition is None:
        suggestions = component_suggestions(component)
        suffix = f" Possible matches: {suggestions}." if suggestions else ""
        raise ValueError(f"Unknown DAC component {component!r}.{suffix}")
    return definition


def localized_page_data(definition: dict[str, Any], locale: Locale) -> dict[str, str]:
    page_key = definition["page"]
    page = PAGES_BY_KEY[page_key]
    return {
        "page": page_key,
        "category": page.category,
        "category_title": category_title(page.category, locale, CATEGORY_TITLES),
        "description": page_title(page, locale),
        "docs_path": f"/components/{page_key}",
    }


def localized_prop(component: str, prop: dict[str, Any], locale: Locale) -> dict[str, Any]:
    return {
        **prop,
        "description": component_api_description(
            component,
            prop["property"],
            prop.get("description", ""),
            locale,
        ),
    }


@mcp_enabled(name="dac_get_library_info", expose_docstring=True)
def get_library_info() -> dict[str, Any]:
    """Return the DAC, Ant Design, catalog, locale, and MCP tool versions available on this documentation server."""
    payload = api_payload()
    return {
        "library": PACKAGE_METADATA["name"],
        "library_version": dac.__version__,
        "antd_version": ANTD_VERSION,
        "catalog_schema_version": payload["schema_version"],
        "metadata_sha256": payload["metadata_sha256"],
        "component_count": len(payload["components"]),
        "example_count": len(DEMOS),
        "supported_locales": list(SUPPORTED_LOCALES),
        "default_locale": "zh-cn",
        "mcp_path": "/_mcp",
        "tools": list(MCP_TOOL_NAMES),
    }


@mcp_enabled(name="dac_list_components", expose_docstring=True)
def list_components(
    query: str | None = None,
    category: str | None = None,
    locale: Locale = "zh-cn",
    limit: int = 50,
) -> list[dict[str, str]]:
    """List valid DAC components, optionally filtered by name, localized description, page, or category."""
    selected_locale = validate_locale(locale)
    selected_limit = validate_limit(limit, maximum=100)
    if category is not None and category not in CATEGORY_TITLES:
        raise ValueError(f"Unknown category {category!r}; expected one of {list(CATEGORY_TITLES)}")

    keyword = (query or "").strip().casefold()
    results: list[dict[str, str]] = []
    for name, definition in sorted(component_catalog().items()):
        page_data = localized_page_data(definition, selected_locale)
        if category is not None and page_data["category"] != category:
            continue
        searchable = " ".join(
            (
                name,
                definition.get("description", ""),
                page_data["description"],
                page_data["page"],
                page_data["category"],
            )
        ).casefold()
        if keyword and keyword not in searchable:
            continue
        results.append({"name": name, **page_data})
        if len(results) == selected_limit:
            break
    return results


@mcp_enabled(name="dac_get_component", expose_docstring=True)
def get_component(
    component: str,
    prop: str | None = None,
    locale: Locale = "zh-cn",
    include_deprecated: bool = False,
    include_documentation: bool = False,
) -> dict[str, Any]:
    """Return localized public properties for a DAC component, optionally filtered to one property.

    Set include_documentation=True to include the page's localized Markdown prose
    in documentation, without internal demo/API directives. Use dac_get_examples
    for executable example source. Documentation is omitted by default.
    """
    selected_locale = validate_locale(locale)
    definition = get_component_definition(component)
    props = [
        localized_prop(component, item, selected_locale)
        for item in definition.get("props", [])
        if include_deprecated or not item.get("deprecated", False)
    ]
    if prop is not None:
        props = [item for item in props if item["property"] == prop]
        if not props:
            names = [item["property"] for item in definition.get("props", [])]
            suggestions = difflib.get_close_matches(prop, names, n=8, cutoff=0.35)
            suffix = f" Possible matches: {suggestions}." if suggestions else ""
            raise ValueError(f"{component} has no public property named {prop!r}.{suffix}")

    result = {
        "library_version": dac.__version__,
        "name": component,
        **localized_page_data(definition, selected_locale),
        "props": props,
    }
    if include_documentation:
        from .utils.renderer import DIRECTIVE, load_document, localize_markdown

        _, markdown = load_document(definition["page"])
        result["documentation"] = DIRECTIVE.sub("", localize_markdown(markdown, selected_locale)).strip()
    return result


@mcp_enabled(name="dac_search_props", expose_docstring=True)
def search_props(
    query: str,
    component: str | None = None,
    locale: Locale = "zh-cn",
    include_deprecated: bool = False,
    limit: int = 30,
) -> list[dict[str, Any]]:
    """Search DAC property names, localized descriptions, Python/React types, and global configuration keys."""
    selected_locale = validate_locale(locale)
    selected_limit = validate_limit(limit, maximum=50)
    keyword = query.strip().casefold()
    if not keyword:
        raise ValueError("query must not be empty")

    selected_components = (
        {component: get_component_definition(component)} if component is not None else component_catalog()
    )
    matches: list[tuple[int, str, str, dict[str, Any]]] = []
    for component_name, definition in selected_components.items():
        for item in definition.get("props", []):
            if item.get("deprecated", False) and not include_deprecated:
                continue
            localized = localized_prop(component_name, item, selected_locale)
            property_name = str(localized["property"])
            fields = (
                property_name,
                str(item.get("description", "")),
                str(localized.get("description", "")),
                str(item.get("python_type", "")),
                str(item.get("react_type", "")),
                str(item.get("global_config", "")),
            )
            searchable = " ".join(fields).casefold()
            if keyword not in searchable:
                continue
            property_normalized = property_name.casefold()
            score = 0 if property_normalized == keyword else 1 if property_normalized.startswith(keyword) else 2
            matches.append((score, component_name, property_name, localized))

    matches.sort(key=lambda i: (i[0], i[1], i[2]))
    return [{"component": component_name, **item} for _, component_name, _, item in matches[:selected_limit]]


@mcp_enabled(name="dac_get_examples", expose_docstring=True)
def get_examples(
    component: str,
    example_id: str | None = None,
    locale: Locale = "zh-cn",
    limit: int = 20,
) -> dict[str, Any]:
    """List localized examples for a DAC component, or return the Python and JavaScript source for one example ID."""
    selected_locale = validate_locale(locale)
    selected_limit = validate_limit(limit, maximum=50)
    definition = get_component_definition(component)
    page = definition["page"]
    examples = sorted((demo for demo in DEMOS.values() if demo.page == page), key=lambda demo: demo.id)

    if example_id is not None:
        demo = DEMOS.get(example_id)
        if demo is None or demo.page != page:
            candidates = [item.id for item in examples]
            raise ValueError(f"Unknown example {example_id!r} for {component}. Available examples: {candidates[:50]}.")
        selected = [demo]
    else:
        selected = examples[:selected_limit]

    rendered = []
    for demo in selected:
        item: dict[str, Any] = {
            "id": demo.id,
            "title": demo.title_for(selected_locale),
            "description": demo.description_for(selected_locale),
            "source": demo.source,
            "has_javascript": bool(demo.javascript.strip()),
            "docs_path": f"/components/{page}#{demo.id}",
        }
        if example_id is not None:
            item["python_source"] = demo.python_source_for(selected_locale)
            item["javascript_source"] = demo.javascript_source_for(selected_locale)
        rendered.append(item)

    return {
        "library_version": dac.__version__,
        "component": component,
        "page": page,
        "examples": rendered,
    }


@mcp_enabled(name="dac_search_chart_examples", expose_docstring=True)
def search_chart_options(query: str, limit: int = 5) -> list[dict[str, Any]]:
    """Search bundled JSON-safe dac.Chart options by natural-language chart intent and data requirements."""
    selected_limit = validate_limit(limit, maximum=20)
    normalized_query = query.strip()
    if not normalized_query:
        raise ValueError("query must not be empty")
    return search_chart_examples(normalized_query, selected_limit)


def configure_docs_mcp() -> None:
    """Expose only the documentation MCP tools from the docs application."""
    configure_mcp_server(
        include_layout=False,
        include_callbacks=False,
        include_clientside_callbacks=False,
        include_pages=False,
        expose_callback_docstrings=False,
    )
