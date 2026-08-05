from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

EXAMPLE_ROOT = Path(__file__).parents[1] / "docs" / "examples"
SCOPED_GROUPS = ("data_entry", "data_display", "other", "extensions")

# These handlers live inside Ant Design renderer callbacks. They must call the
# imperative API supplied by Ant Design immediately and cannot make a Dash
# round trip first.
RENDERER_EVENT_COUNTS = {
    "data_display/calendar.py": Counter({"onChange": 3}),
    "data_display/qr_code.py": Counter({"onClick": 1}),
    # Table onFilter is a synchronous predicate, not a user event callback.
    "data_display/table.py": Counter({"onFilter": 1}),
}

EVENT_PROPERTY = re.compile(r"""(?<![\w$])(?P<quote>["']?)(?P<name>on[A-Z]\w*)(?P=quote)\s*:""")
FUNCTION_REFERENCE_EVENT = re.compile(
    r"""\bon[A-Z]\w*\s*=\s*\{\s*["']function["']\s*:""",
    re.MULTILINE,
)
MAPPING_FUNCTION_REFERENCE_EVENT = re.compile(
    r"""["'](?P<name>on[A-Z]\w*)["']\s*:\s*\{\s*["']function["']\s*:""",
    re.MULTILINE,
)


def _scoped_sources():
    for group in SCOPED_GROUPS:
        for path in sorted((EXAMPLE_ROOT / group).rglob("*.py")):
            yield path.relative_to(EXAMPLE_ROOT).as_posix(), path.read_text(encoding="utf-8")


def test_public_component_events_do_not_use_function_references():
    direct_event_references = []
    mapped_event_references = []

    for relative_path, source in _scoped_sources():
        direct_event_references.extend((relative_path, match.group(0)) for match in FUNCTION_REFERENCE_EVENT.finditer(source))
        mapped_event_references.extend(
            (relative_path, match.group("name"))
            for match in MAPPING_FUNCTION_REFERENCE_EVENT.finditer(source)
            if match.group("name") != "onFilter"
        )

    assert direct_event_references == []
    assert mapped_event_references == []


def test_async_data_loading_uses_dash_callbacks_instead_of_function_references():
    violations = []

    for relative_path, source in _scoped_sources():
        if re.search(r"loadData\s*=\s*\{\s*[\"']function[\"']\s*:", source):
            violations.append(relative_path)

    assert violations == []


def test_inline_renderer_events_are_explicitly_audited():
    observed = {}

    for relative_path, source in _scoped_sources():
        events = Counter(match.group("name") for match in EVENT_PROPERTY.finditer(source))
        if events:
            observed[relative_path] = events

    assert observed == RENDERER_EVENT_COUNTS


def test_renderer_event_exceptions_call_antd_internal_apis():
    sources = dict(_scoped_sources())

    form = sources["data_entry/form.py"]
    assert 'Input("form-passenger-add", "n_clicks")' in form
    assert 'Input({"type": "form-passenger-remove", "index": ALL}, "n_clicks")' in form

    calendar = sources["data_display/calendar.py"]
    assert "header.onTypeChange(event.target.value)" in calendar
    assert calendar.count("header.onChange(") == 2

    qr_code = sources["data_display/qr_code.py"]
    assert "onClick: info.onRefresh" in qr_code
    assert 'Input("qr-code-state", "n_refreshes")' in qr_code

    table = sources["data_display/table.py"]
    assert '"onFilter": {"function": "table.filterAddress"}' in table


def test_scoped_examples_use_dash_event_state_callbacks():
    sources = dict(_scoped_sources())

    expected_dash_inputs = {
        "data_entry": ("n_clicks", "n_changes", "n_selects", "n_searches"),
        "data_display": (
            "n_clicks",
            "n_changes",
            "n_selects",
            "n_expands",
            "n_refreshes",
        ),
        "other": ("n_clicks", "n_changes"),
        "extensions": ("n_clicks",),
    }

    for group, event_props in expected_dash_inputs.items():
        group_source = "\n".join(source for relative_path, source in sources.items() if relative_path.startswith(f"{group}/"))
        for event_prop in event_props:
            assert re.search(
                rf"""\bInput\([^)]*["']{event_prop}["']""",
                group_source,
                re.DOTALL,
            ), f"{group} examples do not consume {event_prop} through a Dash callback"
