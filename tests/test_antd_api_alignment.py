import ast
import json
import re
from pathlib import Path

import dash_antd_components as dac
from docs.src.documents.catalog import PAGES
from docs.src.layouts.registry import DEMOS
from docs.src.metadata import PERSISTED_PROPS_BY_COMPONENT

ROOT = Path(__file__).parents[1]


def metadata_by_name():
    metadata = json.loads((ROOT / "dash_antd_components" / "metadata.json").read_text(encoding="utf-8"))
    return {component["displayName"]: component for component in metadata.values()}


def test_documented_persistence_defaults_match_runtime_configuration():
    source = (ROOT / "src" / "index.ts").read_text(encoding="utf-8")
    declarations = re.findall(
        r"setPersistence\(\s*([A-Za-z_$][\w$]*)\s*,\s*(\[[^;]*?\])\s*\);",
        source,
        flags=re.DOTALL,
    )
    runtime_defaults = {component: tuple(ast.literal_eval(props)) for component, props in declarations}

    assert runtime_defaults == PERSISTED_PROPS_BY_COMPONENT


def shape_fields(component, prop):
    prop_type = component["props"][prop]["type"]
    if prop_type["name"] == "shape":
        return set(prop_type["value"])
    return {field for member in prop_type.get("value", []) if member.get("name") == "shape" for field in member["value"]}


def test_public_dash_api_uses_component_specific_event_props():
    function_props = {
        # These are browser-side predicates/attribute factories, not Dash event outputs.
        "TableColumn": {"onCell", "onFilter", "onHeaderCell"},
    }
    components_with_event = set()
    for name, component in metadata_by_name().items():
        props = set(component["props"])
        assert {prop for prop in props if re.fullmatch(r"on[A-Z].*", prop)} == function_props.get(name, set()), name
        if "event" in props:
            components_with_event.add(name)

    # EventSource.event is the SSE protocol event name, not a generic Dash event envelope.
    assert components_with_event == {"EventSource"}


def test_every_export_has_a_documented_page_and_every_page_has_examples():
    documented = {component for page in PAGES for component in page.components}

    assert documented == set(dac.__all__)
    pages_with_examples = {demo.page for demo in DEMOS.values()}
    assert {page.key for page in PAGES} <= pages_with_examples


def test_antd_6_6_additions_are_present_in_generated_metadata():
    components = metadata_by_name()

    assert "showProgress" in components["BackTop"]["props"]
    assert "count" in components["BorderBeam"]["props"]
    assert "popupRender" in components["Mentions"]["props"]
    assert "sizeChanger" in shape_fields(components["Pagination"], "components")
    assert "popupRender" in shape_fields(components["Tabs"], "more")
    assert "forceRender" in shape_fields(components["Table"], "expandable")
    assert "wheel" in shape_fields(components["Image"], "preview")


def test_serializable_table_column_and_tree_node_apis_are_exposed():
    components = metadata_by_name()

    assert {
        "align",
        "colSpan",
        "dataIndex",
        "defaultFilteredValue",
        "defaultSortOrder",
        "ellipsis",
        "filterDropdown",
        "filterDropdownProps",
        "filterIcon",
        "filterMode",
        "filterMultiple",
        "filterOnClose",
        "filterResetToDefaultFilteredValue",
        "filterSearch",
        "filtered",
        "filteredValue",
        "filters",
        "fixed",
        "hidden",
        "minWidth",
        "onCell",
        "onFilter",
        "onHeaderCell",
        "render",
        "responsive",
        "rowScope",
        "shouldCellUpdate",
        "showSorterTooltip",
        "sortDirections",
        "sortIcon",
        "sortOrder",
        "sorter",
        "title",
        "width",
    } <= set(components["TableColumn"]["props"])
    assert "disableCheckbox" in components["TreeNode"]["props"]


def test_react_instances_and_imperative_refs_are_not_dash_props():
    components = metadata_by_name()

    assert "form" not in components["Form"]["props"]
    assert {"nativeElement", "scrollTo"}.isdisjoint(components["Table"]["props"])


def test_popconfirm_uses_callback_specific_counters_instead_of_event():
    props = set(metadata_by_name()["Popconfirm"]["props"])

    assert "event" not in props
    assert {"n_cancel", "n_confirm", "n_popup_clicks"} <= props


def test_component_sources_do_not_publish_noop_dash_updates():
    sources = (ROOT / "src" / "components").rglob("*.tsx")
    offenders = [str(path.relative_to(ROOT)) for path in sources if "setProps({})" in path.read_text(encoding="utf-8")]

    assert offenders == []


def test_table_special_columns_use_dash_serializable_markers():
    source = (ROOT / "src" / "components" / "fragments" / "Table.tsx").read_text(encoding="utf-8")

    assert 'next.type === "expand"' in source
    assert "AntdTable.EXPAND_COLUMN" in source
    assert 'next.type === "selection"' in source
    assert "AntdTable.SELECTION_COLUMN" in source
