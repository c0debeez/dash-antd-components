import re
from pathlib import Path

from docs.examples.feedback.notification import DEMOS

ROOT = Path(__file__).resolve().parents[1]
FUNCTION_REF_RE = re.compile(r'"function":\s*"([\w.]+)"')
FUNCTION_DEF_RE = re.compile(r"dacfuncs\.((?:\w+\.)+\w+)\s*=")


def test_notification_function_sources_match_each_demo_exactly():
    for demo in DEMOS:
        references = set(FUNCTION_REF_RE.findall(demo.python_source))
        definitions = set(FUNCTION_DEF_RE.findall(demo.javascript_source))
        assert definitions == references, demo.id


def test_notification_has_no_stretched_segmented_control():
    source = (ROOT / "docs" / "examples" / "feedback" / "notification.py").read_text(encoding="utf-8")
    assert "dac.Segmented(" not in source


def test_notification_markdown_tracks_official_examples_and_dash_state():
    markdown = (ROOT / "docs" / "feedback" / "notification.md").read_text(encoding="utf-8")
    expected_ids = [
        "notification-basic",
        "notification-duration",
        "notification-icon-actions",
        "notification-placement",
        "notification-update",
        "notification-stack",
        "notification-progress",
        "notification-semantic-style",
        "notification-destroy",
        "notification-dash-state",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.notification.block-1 -->" in markdown
    assert "<!-- i18n:document.notification.block-2 -->" in markdown
    assert "<!-- api:Notification -->" in markdown


def test_notification_examples_cover_current_official_features():
    by_id = {demo.id: demo for demo in DEMOS}

    assert all("closable=True" in demo.python_source for demo in DEMOS)

    basic_source = by_id["notification-basic"].python_source
    placement_source = by_id["notification-placement"].python_source
    progress_source = by_id["notification-progress"].python_source
    update_source = by_id["notification-update"].python_source

    for kind in ("success", "info", "warning", "error"):
        assert f'("{kind}",' in basic_source
    for placement in ("top", "topLeft", "topRight", "bottom", "bottomLeft", "bottomRight"):
        assert f'"{placement}"' in placement_source
    assert "showProgress=True" in progress_source
    assert "pauseOnHover=True" in progress_source
    assert "pauseOnHover=False" in progress_source
    assert '"progressBg": "linear-gradient(90deg, #52c41a, #1677ff)"' in progress_source
    assert 'notificationKey="notification-update-key"' in update_source


def test_notification_dash_callbacks_and_function_sources_are_focused():
    by_id = {demo.id: demo for demo in DEMOS}

    assert 'Input("notification-state-notice", "n_clicks")' in by_id["notification-dash-state"].python_callback
    assert 'Input("notification-state-notice", "n_closes")' in by_id["notification-dash-state"].python_callback
    assert '"destroy"' in by_id["notification-destroy"].python_callback
    javascript = by_id["notification-semantic-style"].javascript_source
    assert "dacfuncs.notification.semanticClassNames" in javascript
    assert "dacfuncs.notification.semanticStyles" in javascript


def test_notification_fragment_uses_explicit_trigger_and_local_context():
    source = (ROOT / "src" / "components" / "fragments" / "Notification.tsx").read_text(encoding="utf-8")

    assert "lastNotificationCount" in source
    assert "n_notifications <= lastNotificationCount.current" in source
    assert 'else if (operation !== "open")' in source
    assert "localApi.open" in source
    assert "localApi.destroy" in source
    assert "AntdAppContext" not in source
    assert "closable: resolvedClosable ?? true" in source
