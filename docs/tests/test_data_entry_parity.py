import re
from pathlib import Path

from dash._utils import to_json
from src.layouts.registry import DEMOS
from src.layouts.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

MARKDOWN = Path(__file__).parents[1] / "src/resources/markdown/data-entry"
NEW_DEMOS = {
    "date-picker": (
        "date-picker-custom-cells",
        "date-picker-custom-panel",
        "date-picker-external-panel",
        "date-picker-buddhist-era",
        "date-picker-prefix-suffix",
    ),
    "form": ("form-validate-only", "form-parent-fields", "form-manual-validation"),
    "input-number": ("input-number-allow-clear",),
    "transfer": ("transfer-table", "transfer-tree"),
    "upload": ("upload-photo-wall", "upload-manual", "upload-transform", "upload-oss", "upload-crop-list"),
}


def test_parity_demos_mount_and_have_extractable_source():
    mounted = set()
    for page, required in NEW_DEMOS.items():
        cards = re.findall(r"<!-- demo:([^ ]+) -->", (MARKDOWN / f"{page}.md").read_text())
        assert len(cards) == len(set(cards))
        assert tuple(card for card in cards if card in required) == required
        mounted.update(cards)

    changed_interactions = {
        "cascader-panel",
        "color-picker-panel-render",
        "input-tooltip",
        "mentions-async",
        "rate-copywriting",
        "select-users",
        "select-custom-popup",
        "slider-event",
    }
    for demo_id in mounted | changed_interactions:
        demo = DEMOS[demo_id]
        assert to_json(demo.layout())
        assert "layout =" in demo.python_source
        compile(demo.python_source, demo_id, "exec")
        refs = {match["reference"] for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        defined = {match["reference"] for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}
        assert {name for name in refs if name.startswith("dataEntry")} <= defined


def test_select_and_mentions_display_the_debounced_callback():
    for demo_id in ("select-users", "mentions-async"):
        source = DEMOS[demo_id].python_source
        assert "app.clientside_callback(" in source
        assert "loading" in source and "generation" in source and "clearTimeout" in source
