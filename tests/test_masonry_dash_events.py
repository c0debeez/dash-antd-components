from pathlib import Path

from dash import Dash

from docs.examples.layout.masonry import (
    DEMOS,
    _dynamic_items,
    _next_masonry_column,
    dynamic,
    images,
    register_callbacks,
)


def _props(component):
    return component.to_plotly_json()["props"]


def test_dynamic_masonry_delete_buttons_use_dash_click_events():
    items = _dynamic_items()

    for index, item in enumerate(items):
        item_props = _props(item)
        card_props = _props(item_props["children"])
        remove_button = card_props["children"][1]
        button_props = _props(remove_button)

        assert button_props["id"] == {
            "type": "masonry-remove-item",
            "index": index,
        }
        assert "n_clicks" not in button_props
        assert "onClick" not in button_props
        assert button_props["style"] == {
            "position": "absolute",
            "insetBlockStart": 8,
            "insetInlineEnd": 8,
        }
        assert card_props["style"] == {
            "height": item_props["data"],
            "position": "relative",
        }


def test_dynamic_masonry_has_no_store_or_browser_event_bridge():
    layout_props = _props(dynamic())
    child_types = [type(child).__name__ for child in layout_props["children"]]
    demo = next(demo for demo in DEMOS if demo.id == "masonry-dynamic")

    assert "Store" not in child_types
    assert "masonry-remove-controls" not in str(layout_props)
    assert "masonry.removeItem" not in demo.python_source
    assert "masonry.removeItem" not in demo.javascript_source
    assert "masonry.renderCard" not in demo.javascript_source
    assert "onClick" not in demo.javascript_source


def test_image_masonry_uses_native_uncontrolled_layout():
    props = _props(images())

    assert "id" not in props
    assert props["itemRender"] == {"function": "masonry.renderImage"}


def test_dynamic_masonry_registers_pattern_matching_n_clicks_callback():
    app = Dash(__name__)
    app.layout = dynamic()
    register_callbacks(app)

    callback = next(
        callback
        for callback in app.callback_map.values()
        if callback["output"].component_id == "masonry-dynamic" and callback["output"].component_property == "items"
    )
    inputs = callback["inputs"]
    demo = next(demo for demo in DEMOS if demo.id == "masonry-dynamic")

    assert callback["output"].component_id == "masonry-dynamic"
    assert callback["output"].component_property == "items"
    assert {"id": "masonry-add-item", "property": "n_clicks"} in inputs
    assert {
        "id": '{"index":["ALL"],"type":"masonry-remove-item"}',
        "property": "n_clicks",
    } in inputs
    assert 'remove_key = triggered_id["index"]' in demo.python_callback
    assert 'triggered_id.get("type") == "masonry-remove-item"' in demo.python_callback
    assert "Patch()" not in demo.python_callback
    assert "column = _next_masonry_column(items)" in demo.python_callback
    assert "column=column" in demo.python_callback
    assert 'return [item for item in items if _item_props(item)["key"] != remove_key]' in demo.python_callback


def test_dynamic_masonry_assigns_new_items_to_the_shortest_column():
    items = _dynamic_items()

    assert _next_masonry_column(items) == 3

    items.append(
        {
            "key": len(items),
            "column": _next_masonry_column(items),
            "data": 105,
        }
    )
    assert _next_masonry_column(items) == 1


def test_dynamic_masonry_reports_synchronized_items():
    app = Dash(__name__)
    app.layout = dynamic()
    register_callbacks(app)

    callback = next(
        callback for callback in app.callback_map.values() if callback["output"].component_id == "masonry-items-output"
    )
    demo = next(demo for demo in DEMOS if demo.id == "masonry-dynamic")

    assert callback["inputs"] == [{"id": "masonry-dynamic", "property": "items"}]
    assert '"items": [_item_state(item) for item in (items or [])]' in demo.python_callback


def test_masonry_react_wrapper_updates_only_items():
    source = (Path(__file__).parents[1] / "src/components/fragments/Masonry.tsx").read_text()

    assert "items: nextItems" in source
    assert "updateMasonryItemColumn" in source
    assert "getChildLayout(item)" in source
    assert "_dashprivate_layout" not in source
    assert "if (itemsChanged)" in source
    assert "const canSynchronizeLayout = itemChildren.size === 0" in source
    assert "canSynchronizeLayout && id !== undefined && id !== null && setProps" in source
    assert "layout:" not in source
    assert "n_layout_changes" not in source
