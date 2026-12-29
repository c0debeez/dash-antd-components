"""Source-derived metadata must retain JSON variants and nested Dash slots."""

import json
from pathlib import Path

import dash_antd_components as dac

PACKAGE = Path(dac.__file__).resolve().parent


def test_collapse_items_expose_callback_output_slots():
    assert "items[].children" in dac.Collapse._children_props
    assert "items[].label" in dac.Collapse._children_props
    assert "items[].extra" in dac.Collapse._children_props


def test_image_preview_slots_do_not_force_array_hydration():
    for component in (dac.Image, dac.ImagePreviewGroup):
        paths = set(component._children_props)
        assert {"preview.mask", "preview.closeIcon"} <= paths
        assert not paths & {"preview.mask[]", "preview.closeIcon[]", "preview.icons{}[]"}


def test_numeric_event_schema_version_is_a_literal_not_a_number_object():
    metadata = json.loads((PACKAGE / "metadata.json").read_text())
    for name in ("JsonTree", "JsonViewer", "GridLayout", "ScrollArea"):
        definition = next(value for value in metadata.values() if value["displayName"] == name)
        version = definition["props"]["eventData"]["type"]["value"]["schemaVersion"]
        assert version["name"] == "literal", name
        assert version["value"] == 1, name


def test_metadata_does_not_expand_dom_implementation_details():
    metadata = json.loads((PACKAGE / "metadata.json").read_text())
    source = json.dumps(metadata)
    assert "__@toStringTag@" not in source
    assert (PACKAGE / "metadata.json").stat().st_size < 8_000_000


def test_crop_and_upload_callbacks_remain_json_references():
    metadata = json.loads((PACKAGE / "metadata.json").read_text())
    props = {definition["displayName"]: definition["props"] for definition in metadata.values()}
    reference = {"function": "photo.validate", "options": {"maxSize": 1024}}
    upload = dac.Upload("Choose", beforeUpload=reference)
    crop = dac.ImgCrop(upload, beforeCrop=reference)
    for component, prop in ((crop, "beforeCrop"), (upload, "beforeUpload")):
        assert props[component._type][prop]["type"]["name"] == "shape"
        assert component.to_plotly_json()["props"][prop] == reference
