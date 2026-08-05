from pathlib import Path

import dash_antd_components as dac
from docs.examples.feedback.drawer import DEMOS, DRAWER_JS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_drawer_page_tracks_official_examples_and_dash_state():
    assert [demo.id for demo in DEMOS] == [
        "drawer-basic",
        "drawer-placement",
        "drawer-resizable",
        "drawer-loading",
        "drawer-extra",
        "drawer-current",
        "drawer-form",
        "drawer-profile",
        "drawer-nested",
        "drawer-size",
        "drawer-mask",
        "drawer-closable-placement",
        "drawer-style-class",
        "drawer-dash-state",
    ]


def test_drawer_examples_use_supported_dash_props():
    for demo in DEMOS:
        demo.layout()

    by_id = {demo.id: demo for demo in DEMOS}
    current = by_id["drawer-current"].layout().children[2]
    nested = by_id["drawer-nested"].layout().children[1]
    closable = by_id["drawer-closable-placement"].layout().children[1]

    assert isinstance(current, dac.Drawer)
    assert current.getContainer is False
    assert current.rootStyle == {"position": "absolute"}
    assert isinstance(nested.children[1], dac.Drawer)
    assert nested.push == {"distance": 180}
    assert closable.closable["placement"] == "end"
    assert isinstance(closable.closable["closeIcon"], dac.Icon)


def test_drawer_callbacks_cover_placement_resize_loading_and_state():
    by_id = {demo.id: demo for demo in DEMOS}
    placement_callback = by_id["drawer-placement"].python_callback
    resize_callback = by_id["drawer-resizable"].python_callback
    loading_callback = by_id["drawer-loading"].python_callback
    state_callback = by_id["drawer-dash-state"].python_callback

    assert 'Output("drawer-placement", "placement")' in placement_callback
    assert 'Input("drawer-resizable", "drawerSize")' in resize_callback
    assert 'Input("drawer-resizable", "n_resize_starts")' in resize_callback
    assert 'Input("drawer-loading-control", "checked")' in loading_callback
    assert 'Input("drawer-state", "open")' in state_callback
    assert 'Input("drawer-state", "n_closes")' in state_callback
    assert 'Input("drawer-state", "drawerSize")' in state_callback
    assert 'Input("drawer-state", "n_resize_ends")' in state_callback
    assert 'Input("drawer-state", "n_resizes")' not in state_callback
    assert 'Input("drawer-state", "n_resize_starts")' not in state_callback
    assert by_id["drawer-resizable"].source == "dash"
    assert by_id["drawer-dash-state"].source == "dash"


def test_drawer_semantic_styles_use_theme_tokens():
    assert "dacfuncs.drawer.semanticStyles" in DRAWER_JS
    assert "var(--ant-color-border-secondary)" in DRAWER_JS
    assert "var(--ant-color-fill-quaternary)" in DRAWER_JS
    assert "var(--ant-color-bg-container)" in DRAWER_JS


def test_drawer_function_examples_only_show_referenced_javascript():
    references = set()
    for demo in DEMOS:
        demo_references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        shown = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}
        references.update(demo_references)
        assert shown == demo_references, demo.id

    assert references == {"drawer.semanticStyles"}


def test_drawer_segmented_controls_keep_intrinsic_width():
    by_id = {demo.id: demo for demo in DEMOS}
    controls = [
        by_id["drawer-placement"].layout().children[0],
        by_id["drawer-resizable"].layout().children[0],
        by_id["drawer-size"].layout().children[0],
    ]

    assert all(control.style == {"width": "fit-content"} for control in controls)


def test_drawer_markdown_and_fragment_are_aligned():
    markdown = (ROOT / "docs/feedback/drawer.md").read_text(encoding="utf-8")
    fragment = (ROOT / "src/components/fragments/Drawer.tsx").read_text(encoding="utf-8")

    assert [f"<!-- demo:{demo.id} -->" for demo in DEMOS] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.drawer.block-1 -->" in markdown
    assert "<!-- i18n:document.drawer.block-2 -->" in markdown
    assert "<!-- api:Drawer -->" in markdown
    assert "const resolvedClosable = resolved.closable" in fragment
    assert "renderDashSlot(closeConfig.closeIcon" in fragment
    assert "zIndex={resolved.zIndex ?? 1300}" in fragment
    assert "pendingSizeRef.current = nextSize" in fragment
    on_resize_body = fragment.split("onResize: (nextSize: number) => {", 1)[1].split("onResizeStart", 1)[0]
    assert "setProps" not in on_resize_body
    assert "onResizeStart" in fragment
    assert "onResizeEnd" in fragment
