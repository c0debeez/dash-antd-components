from dash import Dash, Patch, no_update
from src.layouts.app.app_shell import search_items, sidebar_items, theme_menu
from src.utils.locale_patch import localized_patch, serialized_tree
from src.utils.renderer import clear_document_caches, document_search_index


def test_locale_patch_updates_labels_without_replacing_menu_items():
    app = Dash(__name__)
    before = serialized_tree(sidebar_items(app, "zh-cn"))
    after = sidebar_items(app, "en-us")

    patch = localized_patch(before, after)
    assert isinstance(patch, Patch)
    operations = patch.to_plotly_json()["operations"]
    assert operations
    assert all(operation["location"][-1] == "label" for operation in operations)
    assert all(operation["location"][0] < len(before) for operation in operations)


def test_locale_patch_replaces_changed_shape_and_skips_equal_trees():
    before = [{"children": ["one"]}]
    after = [{"children": ["one", "two"]}]
    patch = localized_patch(before, after)

    assert patch.to_plotly_json()["operations"] == [
        {"operation": "Assign", "location": [0, "children"], "params": {"value": ["one", "two"]}}
    ]
    assert localized_patch(before, before) is no_update


def test_locale_patch_preserves_search_and_theme_menu_structure():
    app = Dash(__name__)
    for before, after in (
        (search_items(app, "zh-cn", "button"), search_items(app, "en-us", "button")),
        (theme_menu("zh-cn"), theme_menu("en-us")),
    ):
        patch = localized_patch(before, after)
        assert isinstance(patch, Patch)
        operations = patch.to_plotly_json()["operations"]
        assert operations
        assert all(len(operation["location"]) > 1 for operation in operations)


def test_search_index_is_reused_between_queries_and_cleared_with_documents():
    app = Dash(__name__)
    first = document_search_index(app.get_relative_path, "en-us")
    assert first is document_search_index(app.get_relative_path, "en-us")

    clear_document_caches()
    assert document_search_index(app.get_relative_path, "en-us") is not first
