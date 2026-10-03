import json

import dash_antd_components as dac
import pytest
from fastapi.testclient import TestClient

from src import create_app
from src.layouts.registry import DEMOS
from src.mcp import (
    MCP_TOOL_NAMES,
    get_component,
    get_examples,
    get_library_info,
    list_components,
    search_chart_options,
    search_props,
)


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
    matches = list_components(
        query="Button", category="general", locale="en-us", limit=10
    )
    assert any(item["name"] == "Button" for item in matches)
    assert all(item["category"] == "general" for item in matches)

    chinese = get_component("Button", prop="type", locale="zh-cn")
    english = get_component("Button", prop="type", locale="en-us")

    assert chinese["description"] == "Button 按钮"
    assert english["description"] == "Button"
    assert chinese["props"][0]["property"] == "type"
    assert chinese["props"][0]["description"] != english["props"][0]["description"]


def test_prop_search_prefers_exact_property_names_and_can_scope_component():
    results = search_props("loading", component="Button", locale="en-us", limit=10)

    assert results[0]["component"] == "Button"
    assert results[0]["property"] == "loading"
    assert all(item["component"] == "Button" for item in results)


def test_component_details_hide_deprecated_props_unless_requested():
    current_names = {item["property"] for item in get_component("Divider")["props"]}
    all_names = {
        item["property"]
        for item in get_component("Divider", include_deprecated=True)["props"]
    }

    assert "type" not in current_names
    assert "type" in all_names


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


def test_dpc_catalog_matches_installed_components_and_keeps_namespaces_separate():
    import dash_pdf_components as dpc

    from src.mcp import (
        get_pdf_component,
        get_pdf_library_info,
        list_pdf_components,
        search_pdf_props,
    )

    info = get_pdf_library_info()
    assert info["library_version"] == dpc.__version__
    assert info["component_count"] == 31
    assert info["generation_example_count"] == 75
    assert {item["name"] for item in list_pdf_components()} == set(dpc.__all__)
    assert get_library_info()["companion_libraries"][0] == info
    assert (
        get_pdf_component("dpc.PDF", prop="document")["props"][0]["property"]
        == "document"
    )
    assert (
        get_pdf_component("PDF", prop="mode")["props"][0]["effective_default"]
        == "viewer"
    )
    assert (
        get_pdf_component("Text", prop="renderTemplate")["qualified_name"] == "dpc.Text"
    )
    assert get_pdf_component("PDF", prop="aria-*")["props"][0]["property"] == "aria-*"
    assert get_component("Text")["name"] == "Text"
    options = get_pdf_component("PDF", prop="options")["props"][0]["nested_props"]
    assert "httpHeaders" in {row["property"] for row in options}
    results = search_pdf_props("生成", component="PDF")
    assert any(row["property"] == "n_generate" for row in results)
    assert (
        search_pdf_props("renderTemplate", component="Text")[0]["property"]
        == "renderTemplate"
    )
    chinese = get_pdf_component("PDF", prop="document", locale="zh-cn")
    english = get_pdf_component("PDF", prop="document", locale="en-us")
    assert chinese["props"][0]["description"] != english["props"][0]["description"]


def test_dpc_examples_search_all_preserved_documents_and_return_selected_source():
    from src.mcp import get_pdf_examples

    inventory = get_pdf_examples(limit=100)
    assert inventory["matching_count"] == 79
    assert len(inventory["examples"]) == 79
    assert "python_source" not in inventory["examples"][0]
    assert any(
        item["id"] == "playground-svg"
        for item in get_pdf_examples(query="svg")["examples"]
    )
    svg = get_pdf_examples("Svg", example_id="playground-svg")["examples"][0]
    assert "dpc.Svg(" in svg["python_source"]
    assert "playground-svg.pdf" in svg["python_source"]
    assert "class PDFReaderAIO" not in svg["python_source"]
    compile(svg["python_source"], "svg.py", "exec")
    assert svg["required_assets"]
    text = get_pdf_examples(example_id="playground-text")["examples"][0]
    assert text["python_source"] != svg["python_source"]
    docs = get_pdf_examples(example_id="pdf-reader")["examples"][0]
    assert "def pdf_reader(" in docs["python_source"]
    assert "class PDFReaderAIO" not in docs["python_source"]


@pytest.mark.parametrize(
    ("tool", "arguments", "expected"),
    [
        ("dpc_get_library_info", {}, "library"),
        ("dpc_list_components", {"query": "PDF"}, None),
        ("dpc_get_component", {"component": "PDF", "prop": "fonts"}, "props"),
        ("dpc_search_props", {"query": "renderTemplate", "component": "Text"}, None),
        ("dpc_get_examples", {"example_id": "playground-svg"}, "examples"),
    ],
)
def test_dpc_tools_work_through_mcp_protocol(tool, arguments, expected):
    client = TestClient(create_app())
    _, response = _post_mcp(
        client, 1, "tools/call", {"name": tool, "arguments": arguments}
    )
    assert response["result"]["isError"] is False
    result = response["result"]["structuredContent"]["result"]
    assert result
    if expected is not None:
        assert expected in result


def test_dpc_tools_reject_wrong_components_properties_and_limits():
    from src.mcp import get_pdf_component, get_pdf_examples, search_pdf_props

    with pytest.raises(ValueError, match="Possible matches"):
        get_pdf_component("PDFViewer")
    with pytest.raises(ValueError, match="Possible matches"):
        get_pdf_component("PDF", prop="missing")
    with pytest.raises(ValueError, match="Available examples"):
        get_pdf_examples("Svg", example_id="playground-text")
    with pytest.raises(ValueError, match="query must not be empty"):
        search_pdf_props("")
    with pytest.raises(ValueError, match="limit"):
        get_pdf_examples(limit=101)
