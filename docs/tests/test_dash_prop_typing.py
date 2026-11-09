import inspect
import json
import sys
from pathlib import Path
from typing import get_args

from dash.development._py_prop_typing import get_prop_typing, shapes

import dash_antd_components as dac

COMPONENT_PACKAGE = Path(dac.__file__).resolve().parent
sys.path.insert(0, str(COMPONENT_PACKAGE.parent))
import dash_prop_typing

from .component_helpers import component_props


def _contains_component_type(type_info):
    type_name = type_info.get("name")
    if type_name in {"node", "element"}:
        return True
    if type_name in {"arrayOf", "objectOf"}:
        return _contains_component_type(type_info.get("value", {}))
    if type_name == "union":
        return any(_contains_component_type(item) for item in type_info.get("value", []))
    if type_name in {"shape", "exact"}:
        return any(_contains_component_type(item) for item in type_info.get("value", {}).values())
    return False


def test_backend_build_uses_dash_custom_typing_loader():
    package_path = COMPONENT_PACKAGE.parent / "package.json"
    package = json.loads(package_path.read_text(encoding="utf-8"))
    command = package["scripts"]["build:backends"]

    assert "dash-generate-components" in command
    assert "python dash_prop_typing.py" not in command


def test_custom_typing_configuration_matches_dash_generator_contract():
    metadata = json.loads((COMPONENT_PACKAGE / "metadata.json").read_text(encoding="utf-8"))
    component_props = {entry["displayName"]: entry["props"] for entry in metadata.values()}

    assert isinstance(dash_prop_typing.custom_imports, dict)
    assert isinstance(dash_prop_typing.custom_props, dict)

    for imports in dash_prop_typing.custom_imports.values():
        compile("\n".join(imports), "dash_prop_typing_imports", "exec")

    for component_name, props in dash_prop_typing.custom_props.items():
        if component_name != "*":
            assert component_name in component_props

        for prop_name, generate_type in props.items():
            assert list(inspect.signature(generate_type).parameters) == [
                "type_info",
                "component_name",
                "prop_name",
            ]

            type_info = {} if component_name == "*" else component_props[component_name][prop_name]["type"]
            annotation = generate_type(type_info, component_name, prop_name)

            assert isinstance(annotation, str)
            compile(f"value: {annotation}", "dash_prop_typing", "exec")


def test_custom_typing_preserves_all_component_types_extracted_by_dash_docgen():
    metadata = json.loads((COMPONENT_PACKAGE / "metadata.json").read_text(encoding="utf-8"))
    custom_props = dash_prop_typing.custom_props

    for entry in metadata.values():
        component_name = entry["displayName"]
        imports = "\n".join(dash_prop_typing.custom_imports.get(component_name, dash_prop_typing.custom_imports.get("*", [])))
        for prop_name, prop in entry.get("props", {}).items():
            type_info = prop["type"]
            if not _contains_component_type(type_info):
                continue

            shapes.clear()
            annotation = get_prop_typing(
                type_info["name"],
                component_name,
                prop_name,
                type_info,
                custom_props=custom_props,
            )
            generated_shapes = "\n".join(shapes.get(component_name, {}).values())

            # Table records and locale dictionaries intentionally allow arbitrary
            # application values as well as component-valued cells.
            if component_name == "Table" and prop_name in {"dataSource", "locale"}:
                assert "Mapping[str, typing.Any]" in annotation
                continue

            assert "Component" in f"{imports}\n{annotation}\n{generated_shapes}", (
                f"{component_name}.{prop_name} discarded a Dash component type"
            )


def test_menu_item_aliases_preserve_recursive_component_typing():
    from dash_antd_components.Menu import ItemType, MenuItemGroupType, MenuItemType, SubMenuType

    menu_items = str(inspect.signature(dac.Menu.__init__).parameters["items"].annotation)

    assert all(type_name in menu_items for type_name in ("MenuItemType", "SubMenuType", "MenuItemGroupType"))
    assert "dash.development.base_component.Component" in str(MenuItemType.__annotations__["label"])
    assert "dash.development.base_component.Component" in str(SubMenuType.__annotations__["label"])
    assert "dash.development.base_component.Component" in str(MenuItemGroupType.__annotations__["label"])
    assert "ItemType" in str(SubMenuType.__annotations__["children"])
    assert "onTitleClick" not in SubMenuType.__annotations__
    assert ItemType


def test_function_reference_alias_matches_the_public_protocol():
    from dash_antd_components.InputNumber import FunctionPropsType

    annotations = FunctionPropsType.__annotations__

    assert set(annotations) == {"function", "options"}


def test_static_render_slots_preserve_dash_components_and_function_references():
    slots = {
        "Collapse": (dac.Collapse, "expandIcon"),
        "ConfigProvider": (dac.ConfigProvider, "renderEmpty"),
        "DatePicker": (dac.DatePicker, "renderExtraFooter"),
        "DateRangePicker": (dac.DateRangePicker, "renderExtraFooter"),
        "QRCode": (dac.QRCode, "statusRender"),
        "TableFooter": (dac.Table, "footer"),
        "TableTitle": (dac.Table, "title"),
        "TimePicker": (dac.TimePicker, "renderExtraFooter"),
        "TimeRangePicker": (dac.TimeRangePicker, "renderExtraFooter"),
        "Transfer": (dac.Transfer, "footer"),
    }

    for label, (component, prop_name) in slots.items():
        annotation = str(inspect.signature(component.__init__).parameters[prop_name].annotation)
        assert "dash.development.base_component.Component" in annotation, label
        assert "FunctionPropsType" in annotation, label
        assert prop_name in component._children_props, label


def test_checkable_tag_group_typing_preserves_single_and_multiple_values():
    parameters = inspect.signature(dac.CheckableTagGroup.__init__).parameters
    for prop in ("value", "defaultValue"):
        annotation = str(parameters[prop].annotation)
        assert "Sequence" in annotation
        assert "str" in annotation
    for value in ("text", 1, ["text", "annotations"], [1, 2]):
        group = dac.CheckableTagGroup(value=value, defaultValue=value)
        assert component_props(group)["value"] == value
        assert component_props(group)["defaultValue"] == value


def test_native_dash_typing_is_not_replaced_when_metadata_is_precise():
    for component_name in ("Link", "Paragraph", "Text", "Title"):
        props = dash_prop_typing.custom_props[component_name]
        assert "copyable" not in props
        assert "editable" not in props
        assert "ellipsis" not in props

    icon_parameters = inspect.signature(dac.Icon.__init__).parameters
    paragraph_parameters = inspect.signature(dac.Paragraph.__init__).parameters

    assert "Sequence[str]" in str(icon_parameters["twoToneColor"].annotation)
    assert "Copyable" in str(paragraph_parameters["copyable"].annotation)
    assert "Editable" in str(paragraph_parameters["editable"].annotation)
    assert "Ellipsis" in str(paragraph_parameters["ellipsis"].annotation)

    for component_name, prop_name in (
        ("Cascader", "showSearch"),
        ("Tabs", "tabBarExtraContent"),
        ("Transfer", "titles"),
    ):
        assert prop_name not in dash_prop_typing.custom_props[component_name]

    for component_name in ("Anchor", "Breadcrumb", "Steps", "Tabs"):
        assert dash_prop_typing.custom_props[component_name]["items"] is dash_prop_typing.generated_item_sequence_prop


def test_icon_names_expose_all_kebab_case_literal_completions():
    from dash_antd_components.Icon import IconName

    annotation = str(inspect.signature(dac.Icon.__init__).parameters["icon"].annotation)
    names = get_args(IconName)

    assert dash_prop_typing.custom_props["Icon"]["icon"] is dash_prop_typing.icon_name_prop
    assert "typing.Literal" in annotation
    expected = ("home-outlined", "twitter-square-filled", "api-twotone")
    assert all(repr(name) in annotation for name in expected)
    assert all(name in names for name in expected)
    assert "twitter-square-twotone" not in names
    assert "home" not in names
    assert all(name == name.lower() and "_" not in name for name in names)
    assert len(names) > 100


def test_python_icon_factories_create_the_unified_icon_component():
    from dash_antd_components.icons import HomeOutlined, StarFilled

    home = HomeOutlined(id="home").to_plotly_json()
    star = StarFilled(id="star").to_plotly_json()

    assert home["type"] == star["type"] == "Icon"
    assert home["props"]["icon"] == "home-outlined"
    assert star["props"]["icon"] == "star-filled"
    assert "variant" not in home["props"]
    assert "variant" not in star["props"]


def test_style_exposes_css_property_completions_for_ty_language_server():
    from dash_antd_components.Button import StyleType

    annotation = str(inspect.signature(dac.Button.__init__).parameters["style"].annotation)
    properties = StyleType.__annotations__
    button_style = dac.Button(style={"backgroundColor": "#fff", "fontSize": 14}).to_plotly_json()["props"]["style"]

    assert dash_prop_typing.custom_props["Button"]["style"] is dash_prop_typing.style_prop
    assert all(name in properties for name in ("backgroundColor", "gridTemplateColumns", "WebkitMaskImage"))
    assert len(properties) > 800
    assert "StyleType" in annotation
    assert "Dict[str, typing.Any]" not in annotation
    assert "extra_items" not in dash_prop_typing._STYLE_TYPE_IMPORTS
    assert button_style == {"backgroundColor": "#fff", "fontSize": 14}


def test_semantic_dom_registry_matches_generated_component_apis():
    root = Path(__file__).parents[1]
    semantic_dom = json.loads((root / "src" / "resources" / "generated" / "semantic-dom.json").read_text(encoding="utf-8"))
    metadata = json.loads((COMPONENT_PACKAGE / "metadata.json").read_text(encoding="utf-8"))
    component_props = {entry["displayName"]: entry["props"] for entry in metadata.values()}
    exposed_components = {
        component_name for component_name, props in component_props.items() if "classNames" in props and "styles" in props
    }
    partially_exposed_components = {
        component_name for component_name, props in component_props.items() if ("classNames" in props) != ("styles" in props)
    }

    # This registry is generated from upstream Ant Design, not DAC extensions.
    assert exposed_components - {"SliderCaptcha"} == set(semantic_dom)
    for prop in ("classNames", "styles"):
        assert set(component_props["SliderCaptcha"][prop]["type"]["value"]) == {"root", "track", "handle", "text"}
    assert not partially_exposed_components
    assert all({"classNames", "styles"}.issubset(component_props[component_name]) for component_name in semantic_dom)


def test_semantic_dom_typing_exposes_exact_and_nested_slot_completions():
    from dash_antd_components.Button import SemanticClassNamesType as ButtonClassNames
    from dash_antd_components.Button import SemanticStylesType as ButtonStyles
    from dash_antd_components.Listy import SemanticClassNamesType as ListyClassNames
    from dash_antd_components.Listy import SemanticStylesType as ListyStyles
    from dash_antd_components.Menu import SemanticStylesTypePopup as MenuPopupStyles
    from dash_antd_components.Table import SemanticStylesType as TableStyles

    class_names_annotation = str(inspect.signature(dac.Button.__init__).parameters["classNames"].annotation)
    styles_annotation = str(inspect.signature(dac.Button.__init__).parameters["styles"].annotation)
    table_header = TableStyles.__annotations__["header"]

    assert set(ButtonClassNames.__annotations__) == {"content", "icon", "root"}
    assert set(ButtonStyles.__annotations__) == {"content", "icon", "root"}
    assert set(ListyClassNames.__annotations__) == {"groupHeader", "item", "root"}
    assert set(ListyStyles.__annotations__) == {"groupHeader", "item", "root"}
    assert set(table_header.__annotations__) == {"cell", "row", "wrapper"}
    assert {"backgroundColor", "fontSize", "root"}.issubset(MenuPopupStyles.__annotations__)
    assert "SemanticClassNamesType" in class_names_annotation
    assert "SemanticStylesType" in styles_annotation
    assert "FunctionPropsType" in class_names_annotation
    assert "FunctionPropsType" in styles_annotation

    props = dac.Button(
        "Semantic DOM",
        classNames={"content": "my-classname"},
        styles={"content": {"color": "red"}},
    ).to_plotly_json()["props"]
    assert props["classNames"] == {"content": "my-classname"}
    assert props["styles"] == {"content": {"color": "red"}}


def test_components_without_semantic_dom_do_not_expose_semantic_props():
    for component_name in ("Avatar", "AvatarGroup", "Carousel", "FormItem", "Rate", "StyleProvider", "Watermark"):
        parameters = inspect.signature(getattr(dac, component_name).__init__).parameters
        assert "classNames" not in parameters
        assert "styles" not in parameters


def test_semantic_dom_api_descriptions_list_component_specific_slots():
    from src.utils.i18n import component_api_description

    button_description = component_api_description("Button", "classNames", "", "zh-cn")
    table_description = component_api_description("Table", "styles", "", "en-us")

    assert "content, icon, root" in button_description
    assert "对象或命名函数引用" in button_description
    assert "header.cell" in table_description
    assert "Semantic DOM inline style" in table_description


def test_input_union_overrides_preserve_dash_supported_values():
    text_area_auto_size = str(inspect.signature(dac.TextAreaInput.__init__).parameters["autoSize"].annotation)
    otp_separator = str(inspect.signature(dac.OTPInput.__init__).parameters["separator"].annotation)

    assert "bool" in text_area_auto_size
    assert "Dict[str, typing.Any]" in text_area_auto_size
    assert "dash.development.base_component.Component" in otp_separator
    assert "Dict[str, typing.Any]" in otp_separator
    assert "separator" in dac.OTPInput._children_props


def test_otp_separator_accepts_a_dash_component():
    from dash import html

    component = dac.OTPInput(separator=html.Span("/"))

    assert component_props(component)["separator"].to_plotly_json()["props"]["children"] == "/"


def test_avatar_group_max_accepts_regular_configuration_dicts():
    annotation = str(inspect.signature(dac.AvatarGroup.__init__).parameters["max"].annotation)

    assert dash_prop_typing.custom_props["AvatarGroup"]["max"] is dash_prop_typing.mapping_prop
    assert "Dict[str, typing.Any]" in annotation


def test_collapse_items_preserve_generated_field_types():
    annotation = str(inspect.signature(dac.Collapse.__init__).parameters["items"].annotation)

    assert "items" not in dash_prop_typing.custom_props["Collapse"]
    assert "Sequence" in annotation and "Items" in annotation
    fields = dac.Collapse.Items.__annotations__
    assert "bool" in str(fields["forceRender"])
    assert "Component" in str(fields["children"])
    assert "Literal" in str(fields["collapsible"])


def test_descriptions_items_accept_regular_string_keyed_dicts():
    annotation = str(inspect.signature(dac.Descriptions.__init__).parameters["items"].annotation)

    assert dash_prop_typing.custom_props["Descriptions"]["items"] is dash_prop_typing.item_sequence_prop
    assert "Sequence[typing.Dict[str, typing.Any]]" in annotation


def test_timeline_items_preserve_generated_field_types():
    annotation = str(inspect.signature(dac.Timeline.__init__).parameters["items"].annotation)

    assert "items" not in dash_prop_typing.custom_props["Timeline"]
    assert "Sequence" in annotation and "Items" in annotation
    fields = dac.Timeline.Items.__annotations__
    assert "bool" in str(fields["loading"])
    assert "Component" in str(fields["content"])
    assert "Literal" in str(fields["placement"])


def test_lottie_src_accepts_string_keyed_animation_data():
    annotation = str(inspect.signature(dac.Lottie.__init__).parameters["src"].annotation)

    assert dash_prop_typing.custom_props["Lottie"]["src"] is dash_prop_typing.lottie_src_prop
    assert "str" in annotation
    assert "Mapping[str, typing.Any]" in annotation


def test_masonry_items_use_typed_dict_for_editor_completion():
    from dash_antd_components.Masonry import MasonryGapType, MasonryItemType

    annotation = str(inspect.signature(dac.Masonry.__init__).parameters["items"].annotation)

    assert dash_prop_typing.custom_props["Masonry"]["items"] is dash_prop_typing.masonry_item_sequence_prop
    assert "Sequence[dash_antd_components.Masonry.MasonryItemType]" in annotation
    assert "Mapping" not in annotation
    assert set(MasonryItemType.__annotations__) == {"key", "data", "column", "height", "children"}
    assert set(dac.Masonry.Columns.__annotations__) == {"xs", "sm", "md", "lg", "xl", "xxl", "xxxl"}
    gutter_annotation = str(inspect.signature(dac.Masonry.__init__).parameters["gutter"].annotation)
    assert dash_prop_typing.custom_props["Masonry"]["gutter"] is dash_prop_typing.masonry_gutter_prop
    assert "MasonryGapType" in gutter_annotation
    assert "Sequence" in gutter_annotation
    assert "str" not in gutter_annotation
    assert "xxxl" not in gutter_annotation
    assert set(MasonryGapType.__annotations__) == {"xs", "sm", "md", "lg", "xl", "xxl"}

    component = dac.Masonry(items=[{"key": "item-1", "data": 120, "column": 0, "height": 120}])
    assert component_props(component)["items"][0]["key"] == "item-1"


def test_listy_typing_matches_data_group_scroll_and_semantic_apis():
    parameters = inspect.signature(dac.Listy.__init__).parameters

    items_annotation = str(parameters["items"].annotation)
    assert "Sequence" in items_annotation
    assert "Mapping" in items_annotation
    assert "ComponentType" in items_annotation
    assert "typing.Any" in items_annotation
    item_render_annotation = str(parameters["itemRender"].annotation)
    assert "str" in item_render_annotation
    assert "FunctionPropsType" in item_render_annotation
    assert "ListyGroupType" in str(parameters["group"].annotation)
    scroll_to_annotation = str(parameters["scrollTo"].annotation)
    assert "ListyScrollPositionType" in scroll_to_annotation
    assert "ListyScrollItemType" in scroll_to_annotation
    assert "ListyScrollGroupType" in scroll_to_annotation

    props = dac.Listy(
        items=[{"id": "one", "children": dac.Text("Item")}],
        height=200,
        rowKey="id",
        group={
            "key": {"function": "listy.groupKey"},
            "title": {"function": "listy.groupTitle"},
        },
        scrollTo={"key": "one", "align": "top"},
        classNames={"root": "listy-root"},
        styles={"item": {"backgroundColor": "red", "fontSize": 14}},
    ).to_plotly_json()["props"]
    assert props["scrollTo"] == {"key": "one", "align": "top"}
    assert props["styles"]["item"]["fontSize"] == 14
    assert "itemRender" not in props
    assert props["items"][0]["children"].to_plotly_json()["type"] == "Text"

    field_props = dac.Listy(
        items=[{"id": "one", "content": dac.Tag("Item")}],
        itemRender="content",
        rowKey="id",
    ).to_plotly_json()["props"]
    assert field_props["itemRender"] == "content"
    assert field_props["items"][0]["content"].to_plotly_json()["type"] == "Tag"

    function_props = dac.Listy(
        items=[{"id": "one"}],
        itemRender={"function": "listy.item"},
        rowKey="id",
    ).to_plotly_json()["props"]
    assert function_props["itemRender"] == {"function": "listy.item"}


def test_infographic_typing_accepts_syntax_json_typed_config_and_export():
    from dash_antd_components.Infographic import InfographicImageExportConfig

    parameters = inspect.signature(dac.Infographic.__init__).parameters

    assert "str" in str(parameters["options"].annotation)
    assert "typing.Dict[str, typing.Any]" in str(parameters["options"].annotation)
    assert "InfographicConfigType" in str(parameters["config"].annotation)
    assert "InfographicImageExportConfig" in str(parameters["export"].annotation)
    assert "label" in InfographicImageExportConfig.__annotations__

    component = dac.Infographic(
        options="infographic list-row-simple-horizontal-arrow\ndata\n  lists\n    - label One",
        config={"width": "100%", "height": 320, "padding": [16, 24], "editable": True},
        export={"label": "Export diagram", "format": "svg", "filename": "diagram", "pixelRatio": 2},
    )
    assert component.to_plotly_json()["props"]["config"]["height"] == 320
    assert component.to_plotly_json()["props"]["config"]["editable"] is True
    assert component.to_plotly_json()["props"]["export"]["format"] == "svg"
    assert component.to_plotly_json()["props"]["export"]["label"] == "Export diagram"


def test_infographic_export_api_description_is_localized():
    from src.utils.i18n import component_api_description

    description = component_api_description("Infographic", "export", "", "zh-cn")

    assert "内置图片下载按钮" in description
    assert "format（png 或 svg，默认 png）" in description
    assert "pixelRatio（PNG 输出像素比，默认 1）" in description
    assert "label（下载按钮文字" in description


def test_chart_export_api_description_is_localized():
    from src.utils.i18n import component_api_description

    from dash_antd_components.Chart import ChartImageExportConfig

    parameters = inspect.signature(dac.Chart.__init__).parameters
    description = component_api_description("Chart", "export", "", "zh-cn")
    description_en = component_api_description("Chart", "export", "", "en-us")

    assert "ChartImageExportConfig" in str(parameters["export"].annotation)
    assert "ChartSpecType" in str(parameters["options"].annotation)
    assert "EventSubscriptionOptionsType" in str(parameters["events"].annotation)
    assert "ChartEventDataType" in str(parameters["eventData"].annotation)
    assert "ChartSelectionStateType" in str(parameters["selectionState"].annotation)
    assert "ChartViewStateType" in str(parameters["viewState"].annotation)
    assert "label" in ChartImageExportConfig.__annotations__
    assert "内置图片下载按钮" in description
    assert "format（png、jpeg 或 webp，默认 png）" in description
    assert "filename（不含扩展名，默认 chart）" in description
    assert "quality（JPEG/WebP 编码质量，默认 0.92）" in description
    assert "pixelRatio（输出缩放比例，默认 1）" in description
    assert "label（下载按钮文字" in description
    assert "built-in image download button" in description_en
    assert component_props(dac.Chart(options={}, export={"label": "Export chart"}))["export"] == {"label": "Export chart"}


def test_sheet_data_config_typing():
    parameters = inspect.signature(dac.Sheet.__init__).parameters

    assert (
        not {
            "n_cell_click",
            "cellClickData",
            "n_cell_double_click",
            "cellDoubleClickData",
            "n_selection",
            "selectionData",
            "n_sort",
            "n_filter",
            "n_rendered",
            "n_error",
            "ready",
            "errorData",
        }
        & parameters.keys()
    )
    assert "SheetDataConfigType" in str(parameters["dataCfg"].annotation)
    assert "SheetOptionsType" in str(parameters["options"].annotation)
    assert "EventSubscriptionOptionsType" in str(parameters["events"].annotation)
    assert "SheetEventDataType" in str(parameters["eventData"].annotation)
    assert "SheetSelectionStateType" in str(parameters["selectionState"].annotation)
    assert "SheetOperationStateType" in str(parameters["sortState"].annotation)
    assert "SheetOperationStateType" in str(parameters["filterState"].annotation)
    component = dac.Sheet(
        dataCfg={
            "fields": {"rows": ["region"], "columns": ["type"], "values": ["value"]},
            "data": [{"region": "East", "type": "Sales", "value": 100}],
        }
    )
    assert component_props(component)["dataCfg"]["fields"]["rows"] == ["region"]


def test_sheet_export_accepts_a_dash_trigger_and_dropdown_config():
    component = dac.SheetExport(
        dac.Button("Export"),
        fileName="sales",
        asyncExport=False,
        dropdown={"placement": "bottomLeft"},
    )
    props = component.to_plotly_json()["props"]

    assert props["children"].to_plotly_json()["type"] == "Button"
    assert props["fileName"] == "sales"
    assert props["asyncExport"] is False
    assert props["dropdown"] == {"placement": "bottomLeft"}


def test_sheet_export_api_descriptions_are_fully_localized():
    from src.utils.i18n import SHEET_EXPORT_API_DESCRIPTIONS

    expected_properties = set(dac.SheetExport().available_properties)

    assert set(SHEET_EXPORT_API_DESCRIPTIONS) == expected_properties
    assert SHEET_EXPORT_API_DESCRIPTIONS["aria-*"][0] == "传递给根元素的 ARIA 通配属性"
    assert SHEET_EXPORT_API_DESCRIPTIONS["loading_state"][0] == "Dash 提供的组件加载状态，只读"
    assert SHEET_EXPORT_API_DESCRIPTIONS["tabIndex"][0] == "根元素的键盘焦点顺序"


def test_sheet_switcher_api_descriptions_are_fully_localized():
    from src.utils.i18n import SHEET_SWITCHER_API_DESCRIPTIONS

    expected_properties = set(dac.SheetSwitcher().available_properties)

    assert set(SHEET_SWITCHER_API_DESCRIPTIONS) == expected_properties
    assert SHEET_SWITCHER_API_DESCRIPTIONS["fields"][0].startswith("最近一次提交生成的可见")
    assert SHEET_SWITCHER_API_DESCRIPTIONS["loading_state"][0] == "Dash 提供的组件加载状态，只读"


def test_segmented_options_accept_regular_string_keyed_dicts():
    annotation = str(inspect.signature(dac.Segmented.__init__).parameters["options"].annotation)

    assert dash_prop_typing.custom_props["Segmented"]["options"] is dash_prop_typing.option_sequence_prop
    assert "typing.Dict[str, typing.Any]" in annotation
    assert "typing.Dict[typing.Union[str" not in annotation


def test_message_uses_dash_key_as_the_ant_design_message_key():
    parameters = inspect.signature(dac.Message.__init__).parameters

    assert "key" in parameters
    assert "messageKey" not in parameters
    assert dac.Message("Loading", key="message-key").to_plotly_json()["props"]["key"] == "message-key"


def test_button_loading_icon_is_config_provider_only():
    button_parameters = inspect.signature(dac.Button.__init__).parameters
    provider_parameters = inspect.signature(dac.ConfigProvider.__init__).parameters

    assert "loadingIcon" not in button_parameters
    assert "Button" in str(provider_parameters["button"].annotation)
    assert "button.loadingIcon" in dac.ConfigProvider._children_props

    icon = dac.Icon(icon="sync-outlined", spin=True)
    props = dac.ConfigProvider(
        dac.Button("Loading", loading=True),
        button={"loadingIcon": icon},
    ).to_plotly_json()["props"]
    assert props["button"]["loadingIcon"] is icon

    api = json.loads((Path(__file__).parents[1] / "src" / "resources" / "generated" / "api.json").read_text(encoding="utf-8"))
    loading_icon = next(prop for prop in api["components"]["Button"]["props"] if prop["property"] == "loadingIcon")
    assert loading_icon["category"] == "config"
    assert loading_icon["constructor_default"] == "not a Button argument"
    assert loading_icon["global_config"] == "ConfigProvider.button.loadingIcon"
