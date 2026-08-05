import json
import re
from pathlib import Path

from dash.development.base_component import Component

from docs.app import _index_string, create_app
from docs.examples.extensions.event_source import DEMOS as EVENT_SOURCE_DEMOS
from docs.examples.extensions.fragment import DEMOS as FRAGMENT_DEMOS
from docs.examples.extensions.prism import DEMOS as PRISM_DEMOS
from docs.examples.extensions.top_progress import DEMOS as TOP_PROGRESS_DEMOS
from docs.i18n import component_api_description

ROOT = Path(__file__).resolve().parents[1]


def test_extension_pages_have_executable_demos_and_api_markers():
    groups = {
        "event-source": EVENT_SOURCE_DEMOS,
        "fragment": FRAGMENT_DEMOS,
        "prism": PRISM_DEMOS,
        "top-progress": TOP_PROGRESS_DEMOS,
    }
    for page, demos in groups.items():
        markdown = (ROOT / f"docs/extensions/{page}.md").read_text(encoding="utf-8")
        assert "<!-- empty-demo -->" not in markdown
        assert f"<!-- api:{''.join(part.title() for part in page.split('-'))} -->" in markdown
        assert all(f"<!-- demo:{demo.id} -->" in markdown for demo in demos)
        assert all(isinstance(demo.layout(), Component) for demo in demos)


def test_event_source_examples_cover_get_and_post_streams():
    by_id = {demo.id: demo for demo in EVENT_SOURCE_DEMOS}
    assert 'method="POST"' in by_id["event-source-post"].python_source
    assert 'headers={"X-Example": "event-source"}' in by_id["event-source-post"].python_source
    assert 'body={"message": "Dash POST SSE"}' in by_id["event-source-post"].python_source
    assert '@app.server.get("/api/examples/event-source-get")' in by_id["event-source-get"].python_callback
    assert '@app.server.post("/api/examples/event-source-post")' in by_id["event-source-post"].python_callback
    source = (ROOT / "docs/examples/extensions/event_source.py").read_text(encoding="utf-8")
    assert 'Output(f"{prefix}-output", "code")' in source
    assert 'Output(f"{prefix}-output", "children")' not in source


def test_event_source_stream_route_does_not_shadow_the_standalone_demo_page():
    client = create_app().server.test_client()

    page = client.get("/examples/event-source-get")
    stream = client.get("/api/examples/event-source-get")

    assert page.status_code == 200
    assert page.content_type.startswith("text/html")
    assert stream.status_code == 200
    assert stream.content_type.startswith("text/event-stream")
    assert b"data: GET message 1" in stream.data

    post_stream = client.post(
        "/api/examples/event-source-post",
        json={"message": "POST message"},
        headers={"X-Example": "event-source"},
    )
    assert post_stream.status_code == 200
    assert post_stream.content_type.startswith("text/event-stream")
    assert b"data: POST message 1" in post_stream.data


def test_initial_route_content_is_hidden_until_the_route_is_ready():
    index = _index_string()

    assert "window.location.pathname.includes('/examples/')" in index
    assert ':root #usage-content[data-route-ready="false"]{visibility:hidden}' in index
    assert ':root.usage-standalone #usage-content[data-route-ready="false"]' not in index


def test_provider_and_extension_api_descriptions_are_localized():
    api = json.loads((ROOT / "docs/_generated/api.json").read_text(encoding="utf-8"))["components"]
    component_names = (
        "StyleProvider",
        "HappyProvider",
        "EventSource",
        "Fragment",
        "Prism",
        "TopProgress",
        "DragDropProvider",
        "Draggable",
        "Droppable",
        "Sortable",
        "DragOverlay",
        "ImgCrop",
        "Markdown",
        "CountUp",
        "CountDown",
        "Chart",
    )

    untranslated = {}
    for component_name in component_names:
        missing = [
            prop["property"]
            for prop in api[component_name]["props"]
            if not re.search(
                r"[\u3400-\u9fff]",
                component_api_description(
                    component_name,
                    prop["property"],
                    prop["description"],
                    "zh-cn",
                ),
            )
        ]
        if missing:
            untranslated[component_name] = missing

    assert untranslated == {}


def test_fragment_prism_and_top_progress_show_dash_state_usage():
    assert 'Input("fragment-token", "token")' in FRAGMENT_DEMOS[1].python_callback
    assert 'Output("prism-options-code", "theme")' in PRISM_DEMOS[1].python_callback
    assert all(demo.source == "dash" for demo in TOP_PROGRESS_DEMOS)
    assert 'Output("top-progress-basic-target", "spinning")' in TOP_PROGRESS_DEMOS[0].python_callback


def test_prism_system_theme_tracks_the_active_document_theme():
    source = (ROOT / "src" / "components" / "fragments" / "Prism.tsx").read_text(encoding="utf-8")

    assert "root.dataset.usageTheme ?? root.dataset.theme" in source
    assert 'root.classList.contains("dark")' in source
    assert "observer.observe(document.documentElement" in source
    assert 'attributeFilter: ["class", "style", "data-theme", "data-usage-theme"]' in source
