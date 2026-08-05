from pathlib import Path

from dash import Dash, html

import dash_antd_components as dac
from docs.examples.data_display.avatar import DEMOS

ROOT = Path(__file__).resolve().parents[1]


def test_avatar_markdown_tracks_official_examples_and_dash_state():
    markdown = (ROOT / "docs/data-display/avatar.md").read_text(encoding="utf-8")
    expected_ids = [
        "avatar-basic",
        "avatar-type",
        "avatar-dynamic",
        "avatar-fallback",
        "avatar-badge",
        "avatar-group",
        "avatar-responsive",
        "avatar-dash-state",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.avatar.block-1 -->" in markdown
    assert "<!-- i18n:document.avatar.block-2 -->" in markdown
    assert "<!-- api:Avatar,AvatarGroup -->" in markdown


def test_avatar_examples_preserve_official_behavior():
    by_id = {demo.id: demo for demo in DEMOS}

    for demo in DEMOS:
        demo.layout()

    assert by_id["avatar-group"].title == "AvatarGroup"
    assert "size=64" in by_id["avatar-basic"].python_source
    assert 'shape="square"' in by_id["avatar-basic"].python_source
    assert "draggable=False" in by_id["avatar-type"].python_source
    assert "gap=GAP_LIST[0]" in by_id["avatar-dynamic"].python_source
    assert "max=max_config" in by_id["avatar-group"].python_source
    assert '"popover": {"trigger": "click"}' in by_id["avatar-group"].python_source
    assert '"xxl": 100' in by_id["avatar-responsive"].python_source


def test_avatar_dash_callbacks_report_clicks_errors_and_dynamic_state():
    by_id = {demo.id: demo for demo in DEMOS}
    dynamic_callback = by_id["avatar-dynamic"].python_callback
    state_callback = by_id["avatar-dash-state"].python_callback

    assert 'Output("avatar-dynamic", "children")' in dynamic_callback
    assert 'Output("avatar-dynamic", "gap")' in dynamic_callback
    assert "ctx.triggered_id" in dynamic_callback
    assert 'Input("avatar-state", "n_clicks")' in state_callback
    assert 'Input("avatar-state", "n_errors")' in state_callback


def test_avatar_fragment_keeps_fallback_and_reports_image_errors():
    source = (ROOT / "src/components/fragments/Avatar.tsx").read_text(encoding="utf-8")
    group_source = (ROOT / "src/components/fragments/AvatarGroup.tsx").read_text(encoding="utf-8")

    assert "n_clicks: (n_clicks || 0) + 1" in source
    assert "n_errors: (n_errors || 0) + 1" in source
    assert "return true;" in source
    assert "resolveAntdProps(props" in group_source


def test_avatar_generated_api_accepts_boolean_draggable_and_responsive_sizes():
    avatar_source = (ROOT / "dash_antd_components/Avatar.py").read_text(encoding="utf-8")
    group_source = (ROOT / "dash_antd_components/AvatarGroup.py").read_text(encoding="utf-8")
    proptypes_source = (ROOT / "dash_antd_components/proptypes.js").read_text(encoding="utf-8")

    assert 'typing.Union[bool, Literal["true"], Literal["false"]]' in avatar_source
    assert "typing.Dict[str, NumberType]" in avatar_source
    assert "typing.Dict[str, NumberType]" in group_source
    assert proptypes_source.count("size:pt.oneOfType([pt.number") >= 2
    assert proptypes_source.count("xxl:pt.number") >= 2


def test_avatar_responsive_size_renders_without_browser_errors(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        dac.Avatar(
            id="avatar-responsive-test",
            size={"xs": 24, "sm": 32, "md": 40, "lg": 64, "xl": 80, "xxl": 100},
            icon=dac.Icon(icon="AntDesignOutlined"),
        )
    )

    dash_duo.start_server(app)
    dash_duo.wait_for_element(".ant-avatar", timeout=30)
    assert dash_duo.get_logs() == []
