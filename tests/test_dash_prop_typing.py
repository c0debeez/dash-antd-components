import inspect
import json
from pathlib import Path

from dash.development._py_prop_typing import get_prop_typing, shapes

import dash_antd_components as dac
import dash_prop_typing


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


def test_custom_typing_configuration_matches_dash_generator_contract():
    metadata = json.loads((Path(__file__).parents[1] / "dash_antd_components" / "metadata.json").read_text(encoding="utf-8"))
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
    metadata = json.loads((Path(__file__).parents[1] / "dash_antd_components" / "metadata.json").read_text(encoding="utf-8"))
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


def test_native_dash_typing_is_not_replaced_when_metadata_is_precise():
    assert "Icon" not in dash_prop_typing.custom_props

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
        ("Breadcrumb", "items"),
        ("Cascader", "showSearch"),
        ("ColorPicker", "presets"),
        ("Tabs", "items"),
        ("Tabs", "tabBarExtraContent"),
        ("Transfer", "titles"),
    ):
        assert prop_name not in dash_prop_typing.custom_props[component_name]


def test_input_union_overrides_preserve_dash_supported_values():
    text_area_auto_size = str(inspect.signature(dac.TextAreaInput.__init__).parameters["autoSize"].annotation)
    otp_separator = str(inspect.signature(dac.OTPInput.__init__).parameters["separator"].annotation)

    assert "bool" in text_area_auto_size
    assert "Dict[str, typing.Any]" in text_area_auto_size
    assert "dash.development.base_component.Component" in otp_separator
    assert "Dict[str, typing.Any]" in otp_separator
