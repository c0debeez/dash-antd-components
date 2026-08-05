from docs.examples.navigation.anchor import ANCHOR_JS, DEMOS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT


def test_anchor_event_examples_use_dash_state_props():
    by_id = {demo.id: demo for demo in DEMOS}
    click_demo = by_id["anchor-on-click"]
    change_demo = by_id["anchor-on-change"]

    click_anchor = click_demo.layout().children[0]
    change_anchor = change_demo.layout().children[0]

    assert getattr(click_anchor, "onClick", None) is None
    assert getattr(change_anchor, "onChange", None) is None
    assert 'Input("anchor-click-demo", "clickedLink")' in click_demo.python_callback
    assert 'Input("anchor-click-demo", "n_clicks")' in click_demo.python_callback
    assert 'Input("anchor-change-demo", "activeLink")' in change_demo.python_callback
    assert 'Input("anchor-change-demo", "n_changes")' in change_demo.python_callback
    assert click_demo.source == "dash"
    assert change_demo.source == "dash"


def test_anchor_javascript_only_registers_non_event_functions():
    definitions = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(ANCHOR_JS)}

    assert definitions == {
        "anchor.fixedHighlight",
        "anchor.semanticStyles",
    }
    assert "anchor.preventNavigation" not in ANCHOR_JS
    assert "anchor.trackChange" not in ANCHOR_JS


def test_anchor_function_examples_show_only_referenced_javascript():
    for demo in DEMOS:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        definitions = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}
        assert definitions == references, demo.id
