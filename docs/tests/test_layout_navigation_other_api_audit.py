from pathlib import Path

ROOT = Path(__file__).parents[1]
COMPONENT_ROOT = ROOT.parent / "dash-antd-components"


def source(path: str) -> str:
    base = ROOT if path.startswith("src/resources/") else COMPONENT_ROOT
    return (base / path).read_text(encoding="utf-8")


def test_deprecated_antd_6_aliases_are_not_public_dash_props():
    layout_props = source("src/props/layout/index.ts")
    navigation_props = source("src/props/navigation/index.ts")

    assert 'layout?: AntdSplitterProps["layout"]' not in layout_props
    assert 'collapsibleIcon?: AntdSplitterProps["collapsibleIcon"]' not in layout_props
    assert 'direction?: AntdSpaceProps["direction"]' not in layout_props
    assert 'split?: AntdSpaceProps["split"]' not in layout_props
    assert 'tabPosition?: "top" | "right" | "bottom" | "left"' not in navigation_props
    assert "destroyInactiveTabPane?: boolean" not in navigation_props
    assert "progressDot?: boolean | FunctionProps" not in navigation_props


def test_new_antd_6_6_props_have_runtime_adapters_and_examples():
    antd_props = source("src/props/shared/antd.ts")
    navigation_props = source("src/props/navigation/index.ts")
    pagination = source("src/components/fragments/Pagination.tsx")
    tabs = source("src/components/fragments/Tabs.tsx")

    assert "count?: number" in antd_props
    assert "listy?: any" in antd_props
    assert "components?: PaginationComponents" in navigation_props
    assert "popupRender?: FunctionProps" in navigation_props
    assert "components={resolvedComponents}" in pagination
    assert "resolveProp(components, functionContext)" in pagination
    assert "resolveProp(more, functionContext)" in tabs
    assert "<!-- demo:border-beam-count -->" in source("src/resources/markdown/other/border-beam.md")
    assert "<!-- demo:pagination-custom-size-changer -->" in source("src/resources/markdown/navigation/pagination.md")
    assert "<!-- demo:tabs-overflow-popup -->" in source("src/resources/markdown/navigation/tabs.md")


def test_dom_container_callbacks_use_dash_friendly_selectors():
    anchor_props = source("src/props/navigation/Anchor.ts")
    dropdown_props = source("src/props/navigation/Dropdown.ts")
    menu_props = source("src/props/navigation/Menu.ts")
    anchor = source("src/components/fragments/Anchor.tsx")
    dropdown = source("src/components/fragments/Dropdown.tsx")
    menu = source("src/components/fragments/Menu.tsx")

    assert "targetContainer?: string" in anchor_props
    assert "popupContainer?: string" in dropdown_props
    assert "popupContainer?: string" in menu_props
    assert "document.querySelector(targetContainer)" in anchor
    assert "document.querySelector(popupContainer)" in dropdown
    assert "document.querySelector(popupContainer)" in menu


def test_semantic_dom_types_match_antd_6_6_slots():
    layout_props = source("src/props/layout/index.ts")
    anchor_props = source("src/props/navigation/Anchor.ts")
    menu_props = source("src/props/navigation/Menu.ts")

    assert 'type AnchorSemanticDOM = "root" | "item" | "itemTitle" | "indicator"' in anchor_props
    assert "dragger?: string | { default?: string; active?: string }" in layout_props
    assert "dragger?: { default?: DashStyle; active?: DashStyle }" in layout_props
    assert "popup?: string | { root?: string }" in menu_props
    assert "subMenu?: {" in menu_props
