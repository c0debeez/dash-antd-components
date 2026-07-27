import inspect
import json
from pathlib import Path

import dash_antd_components as dac
import dash_prop_typing


def test_custom_typing_configuration_matches_dash_generator_contract():
    metadata = json.loads(
        (Path(__file__).parents[1] / "dash_antd_components" / "metadata.json").read_text(encoding="utf-8")
    )
    component_props = {entry["displayName"]: entry["props"] for entry in metadata.values()}

    assert isinstance(dash_prop_typing.custom_imports, dict)
    assert isinstance(dash_prop_typing.custom_props, dict)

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
