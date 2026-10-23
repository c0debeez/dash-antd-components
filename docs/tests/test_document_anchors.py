"""Document links target real sections and keep their identity across locales."""

from dash import Dash
from dash.development.base_component import Component
from src.utils.catalog import PAGES_BY_KEY
from src.utils.renderer import (
    DIRECTIVE,
    document_prose_sections,
    is_dash_adaptation_heading,
    load_document,
    localize_markdown,
    normalize_api_headings,
    render_document_page,
)

from .component_helpers import component_props


def descendants(node):
    if isinstance(node, Component):
        yield node
        yield from descendants(node.to_plotly_json()["props"])
    elif isinstance(node, dict):
        for value in node.values():
            yield from descendants(value)
    elif isinstance(node, (list, tuple)):
        for child in node:
            yield from descendants(child)


def test_document_heading_parser_ignores_fenced_examples():
    prose = "Intro\n\n## A `value`\n\n```python\n## Not a heading\n```\n\n### Details\nText\n"
    sections = list(document_prose_sections(prose))
    assert [title for title, _ in sections] == [None, "A value", "Details"]
    assert "".join(content for _, content in sections) == prose


def test_html_api_heading_normalization_preserves_code_and_non_heading_html():
    prose = '<h2 id="api">API</h2>\n\n```html\n<h2 id="api">API</h2>\n```\n\n<div>API</div>\n'
    normalized = normalize_api_headings(prose)
    assert normalized.startswith("<!-- section:api -->\n")
    assert '```html\n<h2 id="api">API</h2>\n```' in normalized
    assert "<div>API</div>" in normalized
    assert normalize_api_headings(normalized) == normalized


def test_adaptation_sections_merge_after_api_without_losing_content_or_old_ids(monkeypatch):
    source = (
        "## Dash 适配说明\n\nBefore API.\n\n## API\n\n<!-- api:Button -->\n\n"
        "## Dash 适配\n\nAfter API.\n\n### More details\n\nNested content.\n"
    )
    monkeypatch.setattr("src.utils.renderer.load_document", lambda key: (None, source))
    page = render_document_page("button", lambda path: path)
    nodes = list(descendants(page))
    anchor = next(component_props(node)["children"] for node in nodes if getattr(node, "id", None) == "document-anchor")
    assert [item["href"] for item in component_props(anchor)["items"]] == [
        "#api",
        "#api-Button",
        "#dash-adaptation",
        "#section-4",
    ]
    adaptation = next(node for node in nodes if getattr(node, "id", None) == "dash-adaptation")
    adaptation_nodes = list(descendants(adaptation))
    assert {"section-1", "section-3", "section-4"} <= {getattr(node, "id", None) for node in adaptation_nodes}
    markdown = "".join(str(getattr(node, "children", "")) for node in adaptation_nodes if node.__class__.__name__ == "Markdown")
    assert all(content in markdown for content in ("Before API.", "After API.", "Nested content."))


def test_empty_adaptation_heading_does_not_create_an_empty_anchor(monkeypatch):
    monkeypatch.setattr("src.utils.renderer.load_document", lambda key: (None, "## API\n\n<!-- api:Button -->\n\n## Dash 适配\n"))
    nodes = list(descendants(render_document_page("button", lambda path: path)))
    anchor = next(component_props(node)["children"] for node in nodes if getattr(node, "id", None) == "document-anchor")
    assert [item["href"] for item in component_props(anchor)["items"]] == ["#api", "#api-Button"]
    assert not any(getattr(node, "id", None) == "dash-adaptation" for node in nodes)


def test_all_document_anchors_target_sections_and_survive_locale_switch():
    Dash(__name__)
    for key in PAGES_BY_KEY:
        locale_links = []
        for locale in ("zh-cn", "en-us"):
            page = render_document_page(key, lambda path: path, locale)
            nodes = list(descendants(page))
            anchor = next(component_props(node)["children"] for node in nodes if getattr(node, "id", None) == "document-anchor")
            ids = [component_props(node)["id"] for node in nodes if isinstance(getattr(node, "id", None), str)]
            links = [item["href"] for item in component_props(anchor)["items"]]
            items = component_props(anchor)["items"]
            _, source = load_document(key)
            markdown = localize_markdown(source, locale)
            expected_components = [
                name.strip()
                for directive in DIRECTIVE.finditer(markdown)
                if directive.group(1) == "api"
                for name in directive.group(2).split(",")
            ]
            component_links = [href for href in links if href.startswith("#api-")]
            if expected_components:
                assert links.count("#api") == 1, (key, locale)
                assert component_links == [f"#api-{name}" for name in expected_components], (key, locale)
                assert links.index("#api") < links.index(component_links[0]), (key, locale)
            adaptation_titles = [title for title, _ in document_prose_sections(markdown) if is_dash_adaptation_heading(title)]
            if adaptation_titles:
                assert links.count("#dash-adaptation") == 1, (key, locale)
                assert all(links.index(href) < links.index("#dash-adaptation") for href in component_links), (key, locale)
                assert len([item for item in items if is_dash_adaptation_heading(item["title"])]) == 1, (key, locale)
                assert next(item["title"] for item in items if item["href"] == "#dash-adaptation") == (
                    "Dash adaptation" if locale == "en-us" else "Dash 适配"
                )
            else:
                assert "#dash-adaptation" not in links, (key, locale)
            assert len(links) == len(set(links)), (key, locale)
            assert all(ids.count(href[1:]) == 1 for href in links), (key, locale)
            assert component_props(anchor)["targetContainer"] == "#content-scroll"
            assert component_props(anchor)["targetOffset"] == 96
            locale_links.append(links)
        assert locale_links[0] == locale_links[1], key
