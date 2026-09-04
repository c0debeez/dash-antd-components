from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).parents[1]
PROPS_ROOT = ROOT / "src" / "props"
EVENT_FUNCTION_REFERENCE = re.compile(
    r"^\s*(?P<event>on[A-Z][A-Za-z0-9_]*)\??:\s*FunctionProps\s*;",
    re.MULTILINE,
)
ONCLICK_FUNCTION_REFERENCE = re.compile(r"\bonClick\??\s*:\s*[^;]*\bFunctionProps\b")
COMPONENT_DESCRIPTOR = re.compile(
    r"['\"]?namespace['\"]?\s*:\s*['\"]dash_(?:antd|html)_components['\"]",
)


def test_plain_component_events_do_not_expose_function_references():
    references = []
    for path in sorted(PROPS_ROOT.rglob("*.ts")):
        if path.parent.name == "shared":
            continue
        source = path.read_text(encoding="utf-8")
        references.extend(
            (path.relative_to(ROOT).as_posix(), match.group("event")) for match in EVENT_FUNCTION_REFERENCE.finditer(source)
        )

    assert references == []


def test_onclick_function_references_are_not_exposed_at_any_nesting_level():
    matches = []
    for path in sorted(PROPS_ROOT.rglob("*.ts")):
        source = path.read_text(encoding="utf-8")
        if ONCLICK_FUNCTION_REFERENCE.search(source):
            matches.append(path.relative_to(ROOT).as_posix())

    assert matches == []


def test_function_reference_protocol_matches_dmc_style():
    props = (PROPS_ROOT / "shared" / "common.ts").read_text(encoding="utf-8")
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
