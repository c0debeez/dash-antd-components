import dash_antd_components as dac


def test_removed_exports():
    for name in ("DirectoryTree", "UploadDragger", "TreeSelectNode", "FormList", "HappyProvider", "RadioButton"):
        assert not hasattr(dac, name)


def test_directory_and_drag_modes_preserve_existing_props():
    tree = dac.Tree(directory=True, expandAction=False, draggable=True, selectedKeys=["file"])
    assert tree.directory and tree.expandAction is False and tree.selectedKeys == ["file"]
    upload = dac.Upload("Drop", drag=True, directory=False, title="Upload", persistence=True)
    assert upload.drag and not upload.directory and upload.persistence
    assert "drag" not in dac.Upload().to_plotly_json()["props"]
    assert "directory" not in dac.Tree().to_plotly_json()["props"]


def test_data_driven_nodes_and_radio_buttons():
    tree = dac.TreeSelect(treeData=[{"value": "group", "children": [{"value": "item"}]}])
    assert "children" not in tree._prop_names
    assert tree.treeData[0]["children"][0]["value"] == "item"
    options = [{"label": dac.Text("A"), "value": "a", "disabled": True}]
    group = dac.RadioGroup(options=options, optionType="button", buttonStyle="solid")
    assert group.options == options
