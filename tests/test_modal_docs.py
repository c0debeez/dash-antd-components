from pathlib import Path

from docs.examples.feedback.modal import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_modal_markdown_tracks_official_examples_and_dash_state():
    markdown = (ROOT / "docs" / "feedback" / "modal.md").read_text(encoding="utf-8")
    expected_ids = [
        "modal-basic",
        "modal-custom-footer",
        "modal-loading",
        "modal-button-props",
        "modal-width",
        "modal-confirm",
        "modal-async-close",
        "modal-mask",
        "modal-semantic-style",
        "modal-dash-state",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.modal.block-1 -->" in markdown
    assert "<!-- i18n:document.modal.block-2 -->" in markdown
    assert "<!-- api:Modal,ModalConfirm -->" in markdown


def test_modal_examples_cover_official_behavior():
    by_id = {demo.id: demo for demo in DEMOS}

    assert "footer=dac.Space(" in by_id["modal-custom-footer"].python_source
    assert "loading=True" in by_id["modal-loading"].python_source
    assert 'okButtonProps={"danger": True}' in by_id["modal-button-props"].python_source
    assert "width=1000" in by_id["modal-width"].python_source
    assert 'width="70%"' in by_id["modal-width"].python_source
    assert '"blur": True' in by_id["modal-mask"].python_source
    assert "mask=False" in by_id["modal-mask"].python_source


def test_modal_callbacks_and_semantic_functions_are_focused():
    by_id = {demo.id: demo for demo in DEMOS}

    confirm_callback = by_id["modal-confirm"].python_callback
    async_callback = by_id["modal-async-close"].python_callback
    state_callback = by_id["modal-dash-state"].python_callback
    javascript = by_id["modal-semantic-style"].javascript_source

    for modal_type in ("confirm", "info", "success", "warning", "error"):
        assert f'"{modal_type}"' in confirm_callback
    assert 'running=[(Output("modal-async", "confirmLoading"), True, False)]' in async_callback
    assert 'Input("modal-state", "n_after_closes")' in state_callback
    assert "dacfuncs.modal.semanticClassNames" in javascript
    assert "dacfuncs.modal.semanticStyles" in javascript


def test_modal_function_examples_only_show_referenced_javascript():
    references = set()
    for demo in DEMOS:
        demo_references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        shown = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}
        references.update(demo_references)
        assert shown == demo_references, demo.id

    assert references == {
        "modal.semanticClassNames",
        "modal.semanticStyles",
    }


def test_modal_fragments_map_controlled_and_functional_events():
    modal = (ROOT / "src" / "components" / "fragments" / "Modal.tsx").read_text(encoding="utf-8")
    confirm = (ROOT / "src" / "components" / "fragments" / "ModalConfirm.tsx").read_text(encoding="utf-8")

    assert "onOk={() => setProps?.({ n_confirms:" in modal
    assert "onCancel={() => setProps?.({ open: false, n_cancels:" in modal
    assert "afterClose={() => setProps?.({ n_after_closes:" in modal
    assert "resolveAntdProps(props as unknown as Record<string, unknown>)" in confirm
    assert "n_modals <= lastTrigger.current" in confirm
