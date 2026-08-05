from __future__ import annotations

import re
from pathlib import Path

from dash.development.base_component import Component

from docs.examples.feedback.skeleton import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_PATH = ROOT / "docs" / "feedback" / "skeleton.md"
FRAGMENT_PATHS = [
    ROOT / "src" / "components" / "fragments" / f"{name}.tsx"
    for name in ("Skeleton", "SkeletonAvatar", "SkeletonButton", "SkeletonImage", "SkeletonInput", "SkeletonNode")
]

EXPECTED_DEMO_IDS = [
    "skeleton-basic",
    "skeleton-complex",
    "skeleton-active",
    "skeleton-element",
    "skeleton-children",
    "skeleton-list",
    "skeleton-style-class",
]
FUNCTION_DEFINITION = re.compile(
    r"dacfuncs\.(?P<reference>[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)+)"
    r"\s*=\s*(?:async\s+)?function\b"
)


def test_skeleton_page_preserves_official_examples_and_api_sections():
    markdown = MARKDOWN_PATH.read_text(encoding="utf-8")

    assert [demo.id for demo in DEMOS] == EXPECTED_DEMO_IDS
    assert [f"<!-- demo:{demo_id} -->" for demo_id in EXPECTED_DEMO_IDS] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- empty-demo -->" not in markdown
    assert "<!-- i18n:document.skeleton.block-1 -->" in markdown
    assert "<!-- i18n:document.skeleton.block-2 -->" in markdown
    assert "<!-- api:Skeleton,SkeletonAvatar,SkeletonButton,SkeletonImage,SkeletonInput,SkeletonNode -->" in markdown


def test_skeleton_examples_construct_and_use_auto_placement():
    assert all(isinstance(demo.layout(), Component) for demo in DEMOS)
    assert all(not demo.wide for demo in DEMOS)


def test_skeleton_interactive_examples_keep_verified_dash_behavior():
    by_id = {demo.id: demo for demo in DEMOS}

    assert by_id["skeleton-element"].source == "dash"
    assert 'Input("skeleton-element-active", "checked")' in by_id["skeleton-element"].python_callback
    assert 'Input("skeleton-element-size", "value")' in by_id["skeleton-element"].python_callback
    assert by_id["skeleton-children"].source == "dash"
    assert 'Output("skeleton-children-content", "loading")' in by_id["skeleton-children"].python_callback
    assert by_id["skeleton-list"].source == "dash"
    assert 'style={"width": "fit-content"}' in by_id["skeleton-list"].python_source
    assert 'Output({"type": "skeleton-list-item", "index": ALL}, "loading")' in by_id["skeleton-list"].python_callback


def test_skeleton_function_sources_are_complete_and_focused():
    references_by_demo = {}
    for demo in DEMOS:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        definitions = {match.group("reference") for match in FUNCTION_DEFINITION.finditer(demo.javascript_source)}
        references_by_demo[demo.id] = references
        assert definitions == references

    assert references_by_demo["skeleton-style-class"] == {"skeleton.semanticStyles"}
    assert all(not references for demo_id, references in references_by_demo.items() if demo_id != "skeleton-style-class")


def test_skeleton_segmented_controls_keep_intrinsic_width():
    source = next(item for item in DEMOS if item.id == "skeleton-element").python_source

    assert source.count('optionType="button"') == 3
    assert source.count('style={"width": "fit-content"}') == 3


def test_skeleton_fragments_resolve_dash_props():
    for path in FRAGMENT_PATHS:
        source = path.read_text(encoding="utf-8")
        assert "resolveAntdProps(" in source
        assert "getLoadingState(" in source
