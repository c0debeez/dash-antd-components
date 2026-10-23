"""Document links target real sections and keep their identity across locales."""

from dash import Dash
from dash.development.base_component import Component
from src.utils.catalog import PAGES_BY_KEY
from src.utils.renderer import document_prose_sections, render_document_page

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
            assert len(links) == len(set(links)), (key, locale)
            assert all(ids.count(href[1:]) == 1 for href in links), (key, locale)
            assert component_props(anchor)["targetContainer"] == "#content-scroll"
            assert component_props(anchor)["targetOffset"] == 96
            locale_links.append(links)
        assert locale_links[0] == locale_links[1], key
