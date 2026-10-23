from inspect import unwrap

from dash import Dash, html
from src.callbacks.general.icon import register_callbacks
from src.layouts.general.icon.catalog import (
    CATEGORY_ICON_NAMES,
    CATEGORY_TITLES,
    PAGE_SIZE,
    catalog_grid,
    filtered_icons,
    icon_catalog,
)
from src.layouts.general.icon.layout import DEMOS
from src.utils.i18n import localize_component
from src.utils.renderer import demo_grid, load_document

from dash_antd_components import icons

from .component_helpers import component_props


def test_icon_catalog_covers_generated_factories_and_filters():
    catalog = icon_catalog()
    assert len(catalog) == len(icons.__all__)
    assert len({record[1] for record in catalog}) == len(catalog)
    categorized = [name for names in CATEGORY_ICON_NAMES.values() for name in names]
    assert len(categorized) == len(set(categorized))
    assert set(categorized) <= set(icons.__all__)
    groups = {name: category for name, _, category in catalog}
    assert groups["StepBackwardOutlined"] == "directional"
    assert groups["PlayCircleTwoTone"] == "directional"
    assert groups["QuestionCircleFilled"] == "suggestion"
    assert groups["RedoOutlined"] == "editing"
    assert groups["HeatMapOutlined"] == "data"
    assert groups["OpenAIOutlined"] == "brand"
    assert groups["HarmonyOSOutlined"] == "brand"
    assert groups["HomeOutlined"] == "general"
    assert groups["ExpandOutlined"] == "general"
    assert {category for _, _, category in catalog} == {category for category, _ in CATEGORY_TITLES}
    assert sum(len(filtered_icons(style)) for style in ("outlined", "filled", "twotone")) == len(catalog)
    assert filtered_icons(query="Arrow Down")[0][1] == "arrow-down-outlined"
    assert filtered_icons(query="does-not-exist") == ()


def test_icon_catalog_renders_bounded_clickable_pages_in_both_locales():
    grid = catalog_grid(filtered_icons()[:PAGE_SIZE])
    buttons = [
        button
        for section in component_props(grid)["children"]
        for button in component_props(component_props(section)["children"][1])["children"]
    ]
    assert len(buttons) == PAGE_SIZE
    assert all(button.id["index"] in icons.__all__ for button in buttons)
    assert all(button.title == f"{button.id['index']}()" for button in buttons)
    assert all("cursor-pointer" in button.className.split() for button in buttons)
    assert (
        component_props(component_props(component_props(localize_component(grid, "en-us"))["children"][0])["children"][0])[
            "children"
        ]
        == "Directional Icons"
    )

    group_samples = tuple(
        record
        for record in icon_catalog()
        if record[0] in {"QuestionOutlined", "EditOutlined", "AreaChartOutlined", "AndroidOutlined", "HomeOutlined"}
    )
    translated = localize_component(catalog_grid(group_samples), "en-us")
    assert [
        component_props(component_props(section)["children"][0])["children"]
        for section in component_props(translated)["children"]
    ] == [
        "Suggested Actions and Status Icons",
        "Editing Icons",
        "Data Icons",
        "Brand and Logo Icons",
        "General Website Icons",
    ]

    demo = next(demo for demo in DEMOS if demo.id == "icon-catalog")
    assert demo.wide
    assert component_props(component_props(demo.layout_for("en-us"))["children"][0])["children"][0].options[0]["label"] == "All"
    assert component_props(component_props(demo.layout_for("en-us"))["children"][0])["children"][1].debounce == 1000


def test_icon_catalog_callback_filters_and_paginates():
    app = Dash(__name__)
    register_callbacks(app)
    callback = next(callback for key, callback in app.callback_map.items() if "icon-catalog-grid.children" in key)
    callback_spec = next(spec for spec in app._callback_list if "icon-catalog-grid.children" in spec["output"])
    assert callback_spec["prevent_initial_call"]
    render = unwrap(callback["callback"])

    grid, total = render("twotone", "heart", 1, "en-us")
    assert total == len(filtered_icons("twotone", "heart"))
    assert (
        component_props(component_props(component_props(grid)["children"][0])["children"][1])["children"][0].id["index"]
        == "HeartTwoTone"
    )

    empty, total = render("all", "no-such-icon", 1, "en-us")
    assert total == 0
    assert empty.description == "No matching icons"

    clipboard_script = app._inline_scripts[0]
    assert "from dash_antd_components.icons import ${name}" in clipboard_script
    assert "${name}()" in clipboard_script
    assert "dac.Icon(icon=" not in clipboard_script

    message_callback = app.callback_map["icon-catalog-feedback.children"]
    show_message = unwrap(message_callback["callback"])
    success = show_message({"status": "success"}, "zh-cn")
    assert success.type == "success"
    assert success.content == "已复制 Python 图标工厂代码"
    failure = show_message({"status": "error"}, "en-us")
    assert failure.type == "error"
    assert failure.content == "Could not copy icon code"


def test_icon_catalog_precedes_factories_and_spans_demo_columns():
    markdown = load_document("icon")[1]
    assert markdown.index("<!-- demo:icon-catalog -->") < markdown.index("<!-- demo:icon-basic -->")

    demo = next(demo for demo in DEMOS if demo.id == "icon-catalog")
    grid = demo_grid([(demo, html.Div())])
    assert component_props(grid)["className"] == "w-full"
    assert component_props(grid)["children"][0].className == "mb-5 w-full"
    assert "columns" not in component_props(grid)["children"][0].className

    basic = next(demo for demo in DEMOS if demo.id == "icon-basic")
    mixed = demo_grid([(demo, html.Div()), (basic, html.Div())])
    assert component_props(mixed)["children"][0].className == "mb-5 w-full"
    assert component_props(mixed)["children"][1].__class__.__name__ == "Masonry"
    assert component_props(mixed)["children"][1].columns == {"xs": 1, "xl": 2}
