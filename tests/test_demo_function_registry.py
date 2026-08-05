from __future__ import annotations

from collections.abc import Mapping, Sequence

from dash.development.base_component import Component

from docs.catalog import PAGES
from docs.docgen import (
    BUNDLE_PATH,
    DEMO_FUNCTION_CATEGORIES,
    _render_demo_function_bundle,
)
from docs.examples import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT


def _component_props(component: Component):
    return component.to_plotly_json().get("props", {})


def _walk_components(component, parent=None):
    if not isinstance(component, Component):
        return
    yield component, parent
    children = _component_props(component).get("children", [])
    if not isinstance(children, (list, tuple)):
        children = [children]
    for child in children:
        yield from _walk_components(child, component)


def _walk_values(value, path=()):
    if isinstance(value, Component):
        yield from _walk_values(
            value.to_plotly_json().get("props", {}),
            (*path, value._type),
        )
        return
    if isinstance(value, Mapping):
        for key, child in value.items():
            child_path = (*path, str(key))
            yield child_path, child
            yield from _walk_values(child, child_path)
        return
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        for index, child in enumerate(value):
            yield from _walk_values(child, (*path, str(index)))


def test_demo_function_registry_is_current():
    bundle = BUNDLE_PATH.read_text(encoding="utf-8")
    assert bundle == _render_demo_function_bundle(bundle)


def test_demo_function_registry_covers_requested_documentation_groups():
    page_categories = {page.key: page.category for page in PAGES}
    references = {
        match.group("reference")
        for demo in DEMOS.values()
        if page_categories.get(demo.page) in DEMO_FUNCTION_CATEGORIES
        for match in FUNCTION_REFERENCE.finditer(demo.python_source)
    }
    definitions = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(BUNDLE_PATH.read_text(encoding="utf-8"))}

    assert references <= definitions


def test_public_demo_events_use_dash_state_instead_of_function_references():
    function_events = []

    for demo_id, demo in DEMOS.items():
        for path, value in _walk_values(demo.layout()):
            prop_name = path[-1]
            if (
                prop_name.startswith("on")
                and len(prop_name) > 2
                and prop_name[2].isupper()
                and isinstance(value, Mapping)
                and isinstance(value.get("function"), str)
            ):
                function_events.append((demo_id, ".".join(path), value["function"]))

    assert function_events == [
        (
            "button-native-share",
            "Button.onClick",
            "button.shareCurrentPage",
        ),
        (
            "table-filter-sorter",
            "Table.columns.2.onFilter",
            "table.filterAddress",
        ),
        (
            "table-tree-filter",
            "Table.columns.0.onFilter",
            "table.filterName",
        ),
        (
            "table-filter-search",
            "Table.columns.0.onFilter",
            "table.filterName",
        ),
        (
            "table-controlled-filter-sorter",
            "Flex.children.1.Table.columns.2.onFilter",
            "table.filterAddress",
        ),
        (
            "table-merged-cells",
            "Table.columns.0.onCell",
            "table.mergeNameCell",
        ),
        (
            "table-merged-cells",
            "Table.columns.2.onCell",
            "table.mergeAddressCell",
        ),
        (
            "table-dash-state",
            "Flex.children.0.Table.columns.2.onFilter",
            "table.filterAddress",
        ),
    ]


def test_public_demo_async_loading_uses_dash_state_instead_of_function_references():
    function_loaders = []

    for demo_id, demo in DEMOS.items():
        for path, value in _walk_values(demo.layout()):
            if path[-1] == "loadData" and isinstance(value, Mapping) and isinstance(value.get("function"), str):
                function_loaders.append((demo_id, ".".join(path), value["function"]))

    assert function_loaders == []


def test_vertical_demo_controls_keep_content_width():
    page_categories = {page.key: page.category for page in PAGES}
    stretched = []

    for demo_id, demo in DEMOS.items():
        if page_categories.get(demo.page) not in DEMO_FUNCTION_CATEGORIES:
            continue
        for component, parent in _walk_components(demo.layout()):
            if parent is None or parent._type != "Flex":
                continue

            parent_props = _component_props(parent)
            vertical = (
                parent_props.get("vertical") is True
                or parent_props.get("orientation") == "vertical"
                or parent_props.get("direction") == "vertical"
            )
            if not vertical or parent_props.get("align") not in {None, "normal", "stretch"}:
                continue

            props = _component_props(component)
            style = props.get("style") if isinstance(props.get("style"), dict) else {}
            is_segmented = component._type == "Segmented" and props.get("block") is not True
            is_control_radio = (
                component._type == "RadioGroup"
                and props.get("optionType") == "button"
                and props.get("id") is not None
                and demo.page != "radio"
            )
            if (is_segmented or is_control_radio) and style.get("width") != "fit-content":
                stretched.append((demo_id, component._type, props.get("id")))

    assert stretched == []
