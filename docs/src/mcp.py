"""MCP tools for the Dash Antd Components documentation application."""

from __future__ import annotations

import difflib
import inspect
import json
from functools import lru_cache
from importlib.resources import files
from typing import Any, Literal

import dash_antd_components as dac
import dash_pdf_components as dpc
from dash.mcp import configure_mcp_server, mcp_enabled
from .api.services.chart_retrieval import search_chart_examples
from .config import API_PATH
from .layouts.extensions.pdf.api import OPTIONS, PARAMETERS
from .layouts.extensions.pdf.gallery import MANIFEST
from .layouts.extensions.pdf.gallery import ROOT as PDF_EXAMPLES_ROOT
from .layouts.extensions.pdf.primitives import COMPONENTS as PDF_PRIMITIVES
from .layouts.extensions.pdf.primitives import PROPERTIES as PDF_PRIMITIVE_PROPS
from .layouts.extensions.pdf.source import gallery_source
from .layouts.registry import DEMOS
from .metadata import ANTD_VERSION, PACKAGE_METADATA
from .utils.catalog import CATEGORY_TITLES, PAGES_BY_KEY
from .utils.docgen import annotation_text, metadata_python_type
from .utils.i18n import category_title, component_api_description, page_title

type Locale = Literal["zh-cn", "en-us"]

SUPPORTED_LOCALES: tuple[Locale, ...] = ("zh-cn", "en-us")
MCP_TOOL_NAMES = (
    "dac_get_library_info",
    "dac_list_components",
    "dac_get_component",
    "dac_search_props",
    "dac_get_examples",
    "dac_search_chart_examples",
    "dpc_get_library_info",
    "dpc_list_components",
    "dpc_get_component",
    "dpc_search_props",
    "dpc_get_examples",
)


@lru_cache(maxsize=1)
def api_payload() -> dict[str, Any]:
    """Load the generated API catalog once per documentation process."""
    return json.loads(API_PATH.read_text(encoding="utf-8"))


def validate_locale(locale: str) -> str:
    if locale not in SUPPORTED_LOCALES:
        raise ValueError(f"Unsupported locale {locale}; expected one of {list(SUPPORTED_LOCALES)}")
    return locale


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
        "companion_libraries": [get_pdf_library_info()],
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
) -> dict[str, Any]:
    """Return authoritative localized documentation for a DAC component or one of its public properties."""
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

    return {
        "library_version": dac.__version__,
        "name": component,
        **localized_page_data(definition, selected_locale),
        "props": props,
    }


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

    selected_components = {
        component: get_component_definition(component)} if component is not None else component_catalog()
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


@lru_cache(maxsize=1)
def pdf_components() -> dict[str, dict[str, Any]]:
    """Use the installed DPC metadata and bindings, independently of the DAC catalog."""
    metadata = json.loads(files(dpc).joinpath("metadata.json").read_text(encoding="utf-8"))
    definitions = {item["displayName"]: item for item in metadata.values()}
    if set(definitions) != set(dpc.__all__):
        raise RuntimeError("DPC metadata does not match its exported components")
    components = {}
    for name in dpc.__all__:
        parameters = inspect.signature(getattr(dpc, name).__init__).parameters
        props = []
        for property_name, prop in definitions[name]["props"].items():
            if property_name == "setProps":
                continue
            parameter = parameters.get(
                property_name,
                inspect.Parameter(
                    "wildcard",
                    inspect.Parameter.KEYWORD_ONLY,
                    default=None,
                    annotation=Any,
                ),
            )
            props.append(
                {
                    "property": property_name,
                    "description": prop.get("description", ""),
                    "python_type": (
                        annotation_text(parameter.annotation) if property_name in parameters else metadata_python_type(
                            prop)
                    ),
                    "react_type": prop.get("type", {}).get("raw") or prop.get("type", {}).get("name", "any"),
                    "required": bool(prop.get("required")),
                    "constructor_default": "required"
                    if parameter.default is inspect.Parameter.empty
                    else repr(parameter.default),
                    "effective_default": prop.get("defaultValue", {}).get("value"),
                }
            )
        components[name] = {
            "name": name,
            "description": definitions[name].get("description", ""),
            "props": props,
        }
    return components


def pdf_component(name: str) -> dict[str, Any]:
    name = name.removeprefix("dpc.")
    definition = pdf_components().get(name)
    if definition is None:
        suggestions = difflib.get_close_matches(name, list(pdf_components()), n=8, cutoff=0.35)
        raise ValueError(f"Unknown DPC component {name!r}. Possible matches: {suggestions}.")
    return definition


def pdf_props(name: str, locale: Locale) -> list[dict[str, Any]]:
    props = []
    for prop in pdf_component(name)["props"]:
        row = dict(prop)
        if name == "PDF" and row["property"] in PARAMETERS:
            description = PARAMETERS[row["property"]]
            row["description"] = description[0 if locale == "zh-cn" else 1]
            row["effective_default"] = description[2 if locale == "zh-cn" else 3]
        if name != "PDF":
            row["description"] = PDF_PRIMITIVE_PROPS[row["property"]][0 if locale == "zh-cn" else 1]
        if name == "PDF" and row["property"] == "options":
            row["nested_props"] = [
                {
                    "property": key,
                    "description": value[0 if locale == "zh-cn" else 1],
                    "effective_default": value[2 if locale == "zh-cn" else 3],
                }
                for key, value in OPTIONS.items()
            ]
        props.append(row)
    return props


@mcp_enabled(name="dpc_get_library_info", expose_docstring=True)
def get_pdf_library_info() -> dict[str, Any]:
    """Discover dash-pdf-components (dpc), its installed version, public components, examples, and documentation tools."""
    return {
        "library": "dash-pdf-components",
        "namespace": "dash_pdf_components",
        "python_alias": "dpc",
        "library_version": dpc.__version__,
        "component_count": len(pdf_components()),
        "generation_example_count": len(MANIFEST),
        "example_count": len(MANIFEST) + sum(is_pdf_demo(demo.page) for demo in DEMOS.values()),
        "docs_path": "/components/pdf",
        "supported_locales": list(SUPPORTED_LOCALES),
        "tools": [name for name in MCP_TOOL_NAMES if name.startswith("dpc_")],
    }


def pdf_description(name: str, locale: Locale) -> str:
    if name == "PDF":
        return (
            "统一生成、展示、下载 PDF 或输出文档数据"
            if locale == "zh-cn"
            else "Generate, display, download PDFs or expose generated document data"
        )
    return PDF_PRIMITIVES[name][0 if locale == "zh-cn" else 1]


def is_pdf_demo(page: str) -> bool:
    """Return whether a demo belongs to the PDF documentation page family."""
    return page == "pdf" or page.startswith("pdf-")


@mcp_enabled(name="dpc_list_components", expose_docstring=True)
def list_pdf_components(query: str | None = None, locale: Locale = "zh-cn", limit: int = 50) -> list[dict[str, Any]]:
    """List DPC PDF output and document primitives (Document, Page, Text, SVG, forms); separate from same-name DAC components."""
    validate_locale(locale)
    selected_limit = validate_limit(limit, maximum=100)
    keyword = (query or "").strip().casefold()
    return [
        {
            "name": name,
            "qualified_name": f"dpc.{name}",
            "library": "dash-pdf-components",
            "description": pdf_description(name, locale),
            "docs_path": "/components/pdf",
            "role": "output" if name == "PDF" else "document",
        }
        for name, definition in sorted(pdf_components().items())
        if not keyword or keyword in (name + " " + definition["description"]).casefold()
    ][:selected_limit]


@mcp_enabled(name="dpc_get_component", expose_docstring=True)
def get_pdf_component(component: str, prop: str | None = None, locale: Locale = "zh-cn") -> dict[str, Any]:
    """Return DPC property descriptions, Python/React types, defaults and PDF nested options; accepts PDF or dpc.PDF."""
    selected_locale = validate_locale(locale)
    definition = pdf_component(component)
    name = definition["name"]
    props = pdf_props(name, selected_locale)
    if prop is not None:
        props = [row for row in props if row["property"] == prop]
        if not props:
            names = [row["property"] for row in definition["props"]]
            suggestions = difflib.get_close_matches(prop, names, n=8, cutoff=0.35)
            raise ValueError(f"{name} has no public property named {prop!r}. Possible matches: {suggestions}.")
    return {
        "library": "dash-pdf-components",
        "library_version": dpc.__version__,
        "name": name,
        "qualified_name": f"dpc.{name}",
        "description": pdf_description(name, selected_locale),
        "docs_path": "/components/pdf",
        "props": props,
    }


@mcp_enabled(name="dpc_search_props", expose_docstring=True)
def search_pdf_props(query: str, component: str | None = None, locale: Locale = "zh-cn", limit: int = 30) -> list[
    dict[str, Any]]:
    """Search DPC property names, descriptions and Python/React types, optionally scoped to PDF or a document primitive."""
    selected_locale = validate_locale(locale)
    selected_limit = validate_limit(limit, maximum=50)
    keyword = query.strip().casefold()
    if not keyword:
        raise ValueError("query must not be empty")
    names = [pdf_component(component)["name"]] if component is not None else sorted(pdf_components())
    matches = []
    for name in names:
        for row in pdf_props(name, selected_locale):
            original = next(item for item in pdf_component(name)["props"] if item["property"] == row["property"])
            if keyword not in json.dumps([row, original], ensure_ascii=False).casefold():
                continue
            property_name = row["property"].casefold()
            score = 0 if property_name == keyword else 1 if property_name.startswith(keyword) else 2
            matches.append((score, name, row["property"], {"component": name, **row}))
    return [row for _, _, _, row in sorted(matches, key=lambda item: item[:3])[:selected_limit]]


@lru_cache(maxsize=1)
def pdf_example_index() -> list[dict[str, Any]]:
    examples = []

    def nodes(value):
        if isinstance(value, list):
            return set().union(*(nodes(item) for item in value))
        if isinstance(value, dict):
            own = {value["type"]} if value.get("namespace") in {"dash_pdf_components",
                                                                "dash_pdf_renderer_components"} else set()
            return own.union(*(nodes(item) for item in value.values()))
        return set()

    for item in MANIFEST:
        data = json.loads((PDF_EXAMPLES_ROOT / f"data/{item['id']}.json").read_text())
        examples.append(
            {
                "id": item["id"],
                "title": item["name"],
                "description": item.get("description", ""),
                "group": item["group"],
                "components": sorted(nodes(data) | {"PDF"}),
                "docs_path": "/components/pdf#pdf-generation",
                "_search": json.dumps([item, data], ensure_ascii=False).casefold(),
            }
        )
    return examples


@mcp_enabled(name="dpc_get_examples", expose_docstring=True)
def get_pdf_examples(
        component: str = "PDF",
        example_id: str | None = None,
        query: str | None = None,
        locale: Locale = "zh-cn",
        limit: int = 20,
) -> dict[str, Any]:
    """Search 75 DPC generation examples and PDF docs demos.

    An example ID returns its standalone Python code and required browser assets.
    """
    selected_locale = validate_locale(locale)
    selected_limit = validate_limit(limit, maximum=100)
    name = pdf_component(component)["name"]
    examples = [item for item in pdf_example_index() if name in item["components"]]
    if name == "PDF":
        examples += [
            {
                "id": demo.id,
                "title": demo.title_for(selected_locale),
                "description": demo.description_for(selected_locale),
                "group": "Docs",
                "components": ["PDF"],
                "docs_path": f"/components/pdf#{demo.id}",
                "_search": f"{demo.id} {demo.title_for(selected_locale)} {demo.description_for(selected_locale)}".casefold(),
            }
            for demo in DEMOS.values()
            if is_pdf_demo(demo.page)
        ]
    if example_id is not None:
        selected = [item for item in examples if item["id"] == example_id]
        if not selected:
            raise ValueError(
                f"Unknown example {example_id!r} for dpc.{name}. Available examples: {[item['id'] for item in examples]}."
            )
    else:
        keyword = (query or "").strip().casefold()
        selected = [item for item in examples if not keyword or keyword in item["_search"]]
        if keyword:
            def rank(item):
                title = item["title"].casefold()
                identifier = item["id"].casefold()
                score = (
                    0
                    if title == keyword or identifier == keyword
                    else 1
                    if identifier.endswith("-" + keyword)
                    else 2
                    if keyword in title
                    else 3
                    if keyword in item["description"].casefold()
                    else 4
                )
                return score, identifier

            selected.sort(key=rank)
    count = len(selected)
    rendered = []
    for item in selected[:selected_limit]:
        row = {key: value for key, value in item.items() if not key.startswith("_")}
        if example_id is not None:
            demo = DEMOS.get(item["id"])
            row["python_source"] = (
                demo.python_source_for(selected_locale) if demo else gallery_source(selected_locale, item["id"])
            )
            row["javascript_source"] = demo.javascript_source_for(selected_locale) if demo else ""
            row["required_assets"] = (
                []
                if demo
                else [
                    {
                        "path": "assets/official/",
                        "description": "Preserved local images, fonts and emoji assets",
                    },
                    {
                        "path": "assets/js/pdf-official-examples.js",
                        "docs_path": "/assets/js/pdf-official-examples.js",
                        "description": "Named browser callbacks used by preserved examples",
                    },
                ]
            )
        rendered.append(row)
    return {
        "library": "dash-pdf-components",
        "library_version": dpc.__version__,
        "component": name,
        "matching_count": count,
        "examples": rendered,
    }


def configure_docs_mcp() -> None:
    """Expose only the documentation MCP tools from the docs application."""
    configure_mcp_server(
        include_layout=False,
        include_callbacks=False,
        include_clientside_callbacks=False,
        include_pages=False,
        expose_callback_docstrings=False,
    )
