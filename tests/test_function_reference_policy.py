from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).parents[1]
PROPS_ROOT = ROOT / "src" / "props"
EVENT_FUNCTION_REFERENCE = re.compile(
    r"^\s*(?P<event>on[A-Z][A-Za-z0-9_]*)\??:\s*FunctionProps\s*;",
    re.MULTILINE,
)
COMPONENT_DESCRIPTOR = re.compile(
    r"['\"]?namespace['\"]?\s*:\s*['\"]dash_(?:antd|html)_components['\"]",
)


def test_plain_component_events_do_not_expose_function_references():
    references = []
    for path in sorted(PROPS_ROOT.rglob("*.ts")):
        source = path.read_text(encoding="utf-8")
        references.extend(
            (path.relative_to(ROOT).as_posix(), match.group("event")) for match in EVENT_FUNCTION_REFERENCE.finditer(source)
        )

    # Web Share and similar privileged browser APIs must execute in the
    # original trusted click gesture and cannot wait for a Dash round trip.
    assert references == [("src/props/button.ts", "onClick")]


def test_function_reference_protocol_matches_dmc_style():
    props = (PROPS_ROOT / "common.ts").read_text(encoding="utf-8")
    resolver = (ROOT / "src" / "utils" / "funcs.ts").read_text(encoding="utf-8")

    assert "function: string;" in props
    assert "options?: any;" in props
    assert "version?:" not in props
    assert "namespace?:" not in props
    assert "prop.version" not in resolver
    assert "prop.namespace" not in resolver
    assert "registerDashAntdFunction" not in resolver


def test_render_props_are_only_normalized_when_the_component_received_them():
    adapter = (ROOT / "src" / "utils" / "antd.tsx").read_text(encoding="utf-8")

    assert "if (!Object.prototype.hasOwnProperty.call(resolved, key)) return;" in adapter
