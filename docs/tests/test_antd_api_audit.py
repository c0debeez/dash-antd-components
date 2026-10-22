from scripts.audit_antd_api import component_for_heading, parse_api, plain, simple_default


def test_parse_api_accepts_both_official_property_headers():
    markdown = """## API

| 属性 | 说明 | 默认值 | 全局配置 |
| --- | --- | --- | --- |
| disabled | 禁用 | false | × |

### Select

| 参数 | 说明 | 默认值 | 全局配置 |
| --- | --- | --- | --- |
| showSearch | 搜索 | 单选为 false，多选为 true | 6.4.0 |
"""
    result = parse_api(markdown, ("Button", "Select"))
    assert result["Button"]["disabled"]["默认值"] == "false"
    assert result["Select"]["showSearch"]["全局配置"] == "6.4.0"


def test_simple_default_only_accepts_unambiguous_values():
    assert simple_default("false") is False
    assert simple_default("'large'") == simple_default("large")
    assert simple_default("3000") == 3000
    assert simple_default("单选为 false，多选为 true") is None


def test_modal_method_does_not_overwrite_modal_defaults():
    markdown = """## API

| 参数 | 说明 | 默认值 |
| --- | --- | --- |
| closable | 关闭按钮 | true |

### Modal.method()

| 参数 | 说明 | 默认值 |
| --- | --- | --- |
| closable | 关闭按钮 | false |
"""
    result = parse_api(markdown, ("Modal", "ModalConfirm"))
    assert result["Modal"]["closable"]["默认值"] == "true"
    assert result["ModalConfirm"]["closable"]["默认值"] == "false"
    assert component_for_heading("Modal.useModal()", ("Modal", "ModalConfirm")) is None


def test_api_cell_preserves_jsx_defaults_while_removing_html_tags():
    assert plain("`<EllipsisOutlined />` <br />") == "<EllipsisOutlined />"


def test_props_headings_map_to_the_component_without_matching_nested_sections():
    assert component_for_heading("Select props", ("Select",)) == "Select"
    assert component_for_heading("Anchor Props", ("Anchor",)) == "Anchor"
    assert component_for_heading("AnchorItem", ("Anchor",)) is None
    assert component_for_heading("Tree props", ("TreeSelect", "TreeSelectNode")) == "TreeSelect"
    assert component_for_heading("TreeNode props", ("TreeSelect", "TreeSelectNode")) == "TreeSelectNode"
    assert component_for_heading("Avatar.Group <Badge>4.5.0+</Badge>", ("Avatar", "AvatarGroup")) == "AvatarGroup"
    assert component_for_heading("共同的 API", ("Tooltip",)) == "Tooltip"
    assert component_for_heading("Common API", ("Tooltip",)) == "Tooltip"
