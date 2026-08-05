from pathlib import Path

from docs.examples.general.button import DEMOS as BUTTON_DEMOS
from docs.examples.general.typography import DEMOS as TYPOGRAPHY_DEMOS

ROOT = Path(__file__).parents[1]


def _demo(demos, demo_id):
    return next(demo for demo in demos if demo.id == demo_id)


def test_button_loading_uses_n_clicks_match_callback_and_running():
    demo = _demo(BUTTON_DEMOS, "button-loading")
    source = demo.python_source

    assert demo.javascript_source == ""
    assert 'Input({"type": "button-loading-trigger", "index": MATCH}, "n_clicks")' in source
    assert 'Output({"type": "button-loading-trigger", "index": MATCH}, "loading")' in source
    assert "running=[" in source
    assert "time.sleep(3)" in source
    assert "onClick" not in source
    assert "showLoading" not in source


def test_button_native_share_uses_a_trusted_browser_click_function():
    demo = _demo(BUTTON_DEMOS, "button-native-share")
    props = demo.layout().to_plotly_json()["props"]

    assert demo.source == "dash"
    assert demo.layout_for("zh-cn").children == "分享当前页面"
    assert demo.layout_for("en-us").children == "Share current page"
    assert '"分享当前页面"' in demo.python_source_for("zh-cn")
    assert '"Share current page"' in demo.python_source_for("en-us")
    assert props["onClick"] == {
        "function": "button.shareCurrentPage",
        "options": {
            "title": "Dash Ant Design",
            "text": "Dash components powered by Ant Design",
            "copyPrompt": "Copy this link:",
        },
    }
    assert "navigator.share(shareData)" in demo.javascript_source
    assert "navigator.clipboard.writeText(shareData.url)" in demo.javascript_source
    assert "Input(" not in demo.python_source
    assert "n_clicks" not in demo.python_source


def test_typography_examples_consume_dash_event_state():
    editable = _demo(TYPOGRAPHY_DEMOS, "typography-editable")
    controlled = _demo(TYPOGRAPHY_DEMOS, "typography-ellipsis-controlled")
    copyable = _demo(TYPOGRAPHY_DEMOS, "typography-copyable")

    assert 'Input("typography-editable-basic", "editableText")' in editable.python_source
    assert "onChange" not in editable.python_source
    assert "typography.updateText" not in editable.javascript_source

    assert 'Input("typography-controlled-paragraph", "ellipsisExpanded")' in controlled.python_source
    assert 'Output("typography-controlled-paragraph", "ellipsisExpanded")' in controlled.python_source
    assert "onExpand" not in controlled.python_source
    assert "typography.syncExpanded" not in controlled.javascript_source

    assert "typography.requestCopyText" in copyable.javascript_source


def test_typography_wrappers_publish_json_safe_dash_state():
    props = (ROOT / "src/props/typography.ts").read_text()
    utils = (ROOT / "src/utils/antd.tsx").read_text()

    assert "editableText?: string;" in props
    assert "ellipsisExpanded?: boolean;" in props
    assert "onChange?: TypographyFunctionProps;" not in props
    assert "onExpand?: TypographyFunctionProps;" not in props
    assert '"editableText"' in utils
    assert '"ellipsisExpanded"' in utils

    for component in ("Paragraph", "Text", "Title"):
        source = (ROOT / f"src/components/fragments/{component}.tsx").read_text()
        assert "setProps?.({ editableText: value });" in source
        assert "text: editableText" in source

    for component in ("Paragraph", "Title"):
        source = (ROOT / f"src/components/fragments/{component}.tsx").read_text()
        assert "setProps?.({ ellipsisExpanded: info.expanded });" in source
        assert "expanded: ellipsisExpanded" in source
