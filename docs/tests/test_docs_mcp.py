import json
from typing import assert_type

import pytest
from fastapi.testclient import TestClient
from src.layouts.registry import DEMOS
from src.mcp import (
    MCP_TOOL_NAMES,
    Locale,
    get_component,
    get_examples,
    get_library_info,
    list_components,
    search_chart_options,
    search_props,
    validate_locale,
)

import dash_antd_components as dac
from src import create_app


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_locale_validation_returns_narrowed_locale(locale: str):
    validated = assert_type(validate_locale(locale), Locale)
    assert validated == locale


def _post_mcp(client, request_id, method, params=None, session_id=None):
    headers = {"Content-Type": "application/json"}
    if session_id:
        headers["Mcp-Session-Id"] = session_id
    response = client.post(
        "/_mcp",
        json={
            "jsonrpc": "2.0",
            "id": request_id,
            "method": method,
            "params": params or {},
        },
        headers=headers,
    )
    assert response.status_code == 200
    return response, response.json()


def test_library_info_matches_generated_catalog_and_examples():
    info = get_library_info()

    assert info["library"] == "dash-ant-design"
    assert info["library_version"] == dac.__version__
    assert info["component_count"] == len(dac.__all__)
    assert info["example_count"] == len(DEMOS)
    assert info["supported_locales"] == ["zh-cn", "en-us"]
    assert info["tools"] == list(MCP_TOOL_NAMES)


def test_component_tools_filter_and_localize_results():
    matches = list_components(query="Button", category="general", locale="en-us", limit=10)
    assert any(item["name"] == "Button" for item in matches)
    assert all(item["category"] == "general" for item in matches)

    chinese = get_component("Button", prop="type", locale="zh-cn")
    english = get_component("Button", prop="type", locale="en-us")

    assert chinese["description"] == "Button 按钮"
    assert english["description"] == "Button"
    assert chinese["props"][0]["property"] == "type"
    assert chinese["props"][0]["description"] != english["props"][0]["description"]
    assert "documentation" not in chinese
    assert "documentation" not in english


@pytest.mark.parametrize(
    ("locale", "expected"),
    [("zh-cn", "服务端必须提供事件 ID 和历史回放"), ("en-us", "The server must provide IDs and historical replay")],
)
def test_component_documentation_is_optional_localized_markdown(locale, expected):
    details = get_component("EventSource", prop="lastEventId", locale=locale, include_documentation=True)

    assert expected in details["documentation"]
    assert "`retryUnsafeMethods=True`" in details["documentation"]
    assert "`messageThrottle=100`" in details["documentation"]
    assert details["props"][0]["property"] == "lastEventId"
    assert len(details["props"]) == 1
    for directive in ("<!-- i18n:", "<!-- demo:", "<!-- api:", "<!-- section:", "<!-- empty-demo", "category: extensions"):
        assert directive not in details["documentation"]
    assert json.loads(json.dumps(details)) == details


def test_default_component_lookup_does_not_load_documentation(monkeypatch):
    def unexpected_read(_key):
        pytest.fail("Default component lookup must not read Markdown")

    monkeypatch.setattr("src.utils.renderer.load_document", unexpected_read)
    assert "documentation" not in get_component("EventSource")
    assert "documentation" not in get_component("EventSource", include_documentation=False)


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_all_components_resolve_documentation_without_internal_directives(locale):
    for component in dac.__all__:
        details = get_component(component, locale=locale, include_documentation=True)
        assert isinstance(details["documentation"], str)
        for directive in ("<!-- i18n:", "<!-- demo:", "<!-- api:", "<!-- section:", "<!-- empty-demo"):
            assert directive not in details["documentation"], component


def test_prop_search_prefers_exact_property_names_and_can_scope_component():
    results = search_props("loading", component="Button", locale="en-us", limit=10)

    assert results[0]["component"] == "Button"
    assert results[0]["property"] == "loading"
    assert all(item["component"] == "Button" for item in results)


def test_component_details_do_not_restore_removed_props():
    current_names = {item["property"] for item in get_component("Divider")["props"]}
    all_names = {item["property"] for item in get_component("Divider", include_deprecated=True)["props"]}

    assert "type" not in current_names
    assert "type" not in all_names
    assert {"orientation", "vertical"} <= current_names


def test_component_details_hide_deprecated_props_unless_requested(monkeypatch):
    from src import mcp

    definition = mcp.get_component_definition("Divider")
    monkeypatch.setattr(
        mcp,
        "get_component_definition",
        lambda _: {
            **definition,
            "props": [{**prop, "deprecated": prop["property"] == "vertical"} for prop in definition["props"]],
        },
    )
    current_names = {item["property"] for item in get_component("Divider")["props"]}
    all_names = {item["property"] for item in get_component("Divider", include_deprecated=True)["props"]}
    assert "vertical" not in current_names
    assert "vertical" in all_names


def test_examples_support_listing_and_localized_source_detail():
    summaries = get_examples("Button", locale="zh-cn", limit=2)
    assert len(summaries["examples"]) == 2
    assert "python_source" not in summaries["examples"][0]

    chinese = get_examples("Button", example_id="button", locale="zh-cn")["examples"][0]
    english = get_examples("Button", example_id="button", locale="en-us")["examples"][0]

    assert chinese["title"] == "语法糖"
    assert english["title"] == "Type presets"
    assert "dac.Button" in chinese["python_source"]
    assert chinese["docs_path"] == "/components/button#button"


def test_chart_options_tool_returns_local_json_safe_examples():
    results = search_chart_options("展示访问到付费的桑基图", limit=2)

    assert results[0]["options"]["type"] == "sankey"
    assert results[0]["retrieveQueries"]


@pytest.mark.parametrize(
    ("call", "message"),
    [
        (lambda: get_component("Buton"), "Possible matches"),
        (lambda: get_component("Button", prop="typ"), "Possible matches"),
        (lambda: get_examples("Button", example_id="missing"), "Available examples"),
        (lambda: list_components(locale="fr-fr"), "Unsupported locale"),
        (lambda: validate_locale("fr-fr"), "Unsupported locale"),
        (lambda: search_props("", limit=10), "query must not be empty"),
        (lambda: search_chart_options(""), "query must not be empty"),
        (lambda: search_props("value", limit=51), "limit must be between 1 and 50"),
    ],
)
def test_tools_reject_invalid_inputs(call, message):
    with pytest.raises(ValueError, match=message):
        call()


def test_docs_mcp_protocol_exposes_documentation_tools_and_calls_them():
    app = create_app()
    client = TestClient(app)

    initialize_response, initialize = _post_mcp(
        client,
        1,
        "initialize",
        {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "pytest", "version": "1"},
        },
    )
    assert initialize["result"]["serverInfo"]["name"] == "Plotly Dash"
    session_id = initialize_response.headers["Mcp-Session-Id"]

    _, listed = _post_mcp(client, 2, "tools/list", session_id=session_id)
    tools = listed["result"]["tools"]
    assert [tool["name"] for tool in tools] == list(MCP_TOOL_NAMES)
    component_tool = next(tool for tool in tools if tool["name"] == "dac_get_component")
    assert component_tool["inputSchema"]["required"] == ["component"]
    assert component_tool["inputSchema"]["properties"]["locale"]["enum"] == [
        "zh-cn",
        "en-us",
    ]
    assert component_tool["inputSchema"]["properties"]["include_documentation"]["type"] == "boolean"

    _, called = _post_mcp(
        client,
        3,
        "tools/call",
        {
            "name": "dac_get_component",
            "arguments": {"component": "Button", "prop": "type", "locale": "en-us"},
        },
        session_id,
    )
    result = called["result"]["structuredContent"]["result"]
    assert called["result"]["isError"] is False
    assert result["name"] == "Button"
    assert result["props"][0]["property"] == "type"
    assert json.loads(called["result"]["content"][0]["text"])["name"] == "Button"
    assert "documentation" not in result

    for request_id, locale, expected in (
        (4, "zh-cn", "服务端必须提供事件 ID 和历史回放"),
        (5, "en-us", "The server must provide IDs and historical replay"),
    ):
        _, called = _post_mcp(
            client,
            request_id,
            "tools/call",
            {
                "name": "dac_get_component",
                "arguments": {"component": "EventSource", "locale": locale, "include_documentation": True},
            },
            session_id,
        )
        assert called["result"]["isError"] is False
        result = called["result"]["structuredContent"]["result"]
        assert expected in result["documentation"]
        assert json.loads(called["result"]["content"][0]["text"])["documentation"] == result["documentation"]


def test_docs_mcp_protocol_reports_tool_errors():
    app = create_app()
    client = TestClient(app)

    _, response = _post_mcp(
        client,
        1,
        "tools/call",
        {"name": "dac_get_component", "arguments": {"component": "Buton"}},
    )

    assert response["result"]["isError"] is True
    assert "Possible matches" in response["result"]["content"][0]["text"]
