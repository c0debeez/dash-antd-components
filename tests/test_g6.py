import json

import dash_antd_components as dac


def test_snake_matches_official_times_and_completion_states():
    from docs.src.layouts.extensions.g6.layout import snake_case

    data, options = snake_case()
    times = [
        "17:00:00",
        "17:00:05",
        "17:00:12",
        "17:00:30",
        "17:02:00",
        "17:02:40",
        "17:05:50",
        "17:10:00",
        "17:11:20",
        "17:15:00",
        "17:30:00",
    ]
    assert [node["id"] for node in data["nodes"]] == [str(index) for index in range(16)]
    assert [node["data"]["time"] for node in data["nodes"][:11]] == times
    for index, node in enumerate(data["nodes"]):
        done = index < len(times)
        assert node["style"]["fill"] == ("#1783ff" if done else "#d9d9d9")
        assert node["style"]["stroke"] == ("lightblue" if done else "")
        assert node["style"]["badges"][0]["text"] == (times[index] if done else "--")
        if not done:
            assert "time" not in node["data"]
    assert len(data["edges"]) == 15
    for index, edge in enumerate(data["edges"]):
        assert (edge["source"], edge["target"]) == (str(index), str(index + 1))
        assert edge["data"]["done"] is (index < 10)
        assert edge["style"]["stroke"] == ("#1783ff" if index < 10 else "#d9d9d9")
    assert options["node"]["style"]["badge"] is True
    assert options["autoFit"] == "center"
    assert "background" not in options
    assert options["layout"] == {"type": "snake", "cols": 6, "rowGap": 200, "padding": [20, 140, 80]}


def test_subgraph_matches_official_nested_groups():
    from docs.src.layouts.extensions.g6.layout import subgraph_case

    data, options = subgraph_case()
    assert [node["id"] for node in data["nodes"]] == ["1", "2", "node-4"]
    assert [node["combo"] for node in data["nodes"]] == ["A", "C", "D"]
    assert [len(node["data"]["data"]["nodes"]) for node in data["nodes"]] == [8, 4, 4]
    assert [combo["id"] for combo in data["combos"]] == ["root", "A", "B", "C", "D"]
    assert [combo["combo"] for combo in data["combos"][1:]] == ["root", "root", "B", "B"]
    assert all(combo["style"]["collapsed"] for combo in data["combos"][2:])
    assert options["autoFit"] is False
    assert options["zoom"] == 0.8
    assert options["plugins"] == [{"type": "contextmenu"}]


def test_diagnosis_uses_official_data_and_styles():
    from docs.src.layouts.extensions.g6.layout import DIAGNOSIS_DATA, diagnosis_case

    data, options = diagnosis_case()
    assert len(data["nodes"]) == 18
    assert len(data["edges"]) == 17
    for node, original in zip(data["nodes"], DIAGNOSIS_DATA["nodes"], strict=True):
        assert node["data"] == original["data"]
        width, height = node["style"]["size"]
        assert node["style"]["dx"] == -width / 2
        assert node["style"]["dy"] == -height / 2
    for edge, original in zip(data["edges"], DIAGNOSIS_DATA["edges"], strict=True):
        assert edge["style"]["labelText"] == original["data"].get("text", "")
    assert options["layout"] == {"type": "antv-dagre"}
    assert options["edge"]["style"]["labelBackgroundLineWidth"] == 3
    assert options["edge"]["state"]["active"]["labelBackgroundStroke"] == "#f6c523"
    assert all("style" not in node for node in DIAGNOSIS_DATA["nodes"])


def test_organization_preserves_official_data_and_options():
    from docs.src.layouts.extensions.g6.layout import ORGANIZATION_DATA, organization_case

    data, options = organization_case()
    assert data == ORGANIZATION_DATA
    assert len(data["nodes"]) == 19
    assert len(data["edges"]) == 18
    assert data["nodes"][0]["data"]["name"] == "Eric Joplin"
    assert options["layout"] == {"type": "dagre"}
    assert options["autoFit"] == "view"
    assert options["node"]["style"]["size"] == [150, 60]
    assert options["behaviors"] == ["dac-level-of-detail", "zoom-canvas", "drag-canvas"]
    data["nodes"][0]["data"]["level"] = "overview"
    assert "level" not in ORGANIZATION_DATA["nodes"][0]["data"]


def test_fund_flow_preserves_official_tree_and_initial_collapse():
    from docs.src.layouts.extensions.g6.layout import FUND_FLOW_TREE, fund_flow_case

    original = json.dumps(FUND_FLOW_TREE)
    data, options = fund_flow_case()
    nodes = {node["id"]: node for node in data["nodes"]}

    def check(item, depth=0):
        node = nodes[item["id"]]
        for key, value in item.items():
            if key != "children":
                assert node[key] == value
        children = item.get("children", [])
        assert node["children"] == [child["id"] for child in children]
        assert node["style"]["collapsed"] is (depth >= 2)
        for child in children:
            check(child, depth + 1)

    check(FUND_FLOW_TREE)
    assert len(nodes) == 14
    assert len(data["edges"]) == 13
    assert options["layout"]["dropCap"] is False
    assert options["behaviors"] == ["zoom-canvas", "drag-canvas"]
    assert json.dumps(FUND_FLOW_TREE) == original


def test_g6_serializable_data_options_and_async_registration():
    component = dac.G6(
        data={"nodes": [{"id": "a", "data": {"label": "Alpha"}}], "edges": []},
        options={"node": {"style": {"labelText": {"function": "graphLabel"}}}},
    )
    assert json.loads(json.dumps(component.to_plotly_json()))["props"]["data"]["nodes"][0]["id"] == "a"
    assert any(resource.get("relative_package_path") == "async-g6.js" and resource.get("async") for resource in dac._js_dist)


def test_g6_python_types_keep_open_application_data_and_styles():
    import inspect
    import typing

    from dash_antd_components.G6 import G6DataType, G6NodeType

    signature = inspect.signature(dac.G6.__init__)
    assert G6DataType in typing.get_args(signature.parameters["data"].annotation)
    node_hints = typing.get_type_hints(G6NodeType)
    assert node_hints["data"] == dict[str, typing.Any] or node_hints["data"] == typing.Dict[str, typing.Any]


def test_g6_demonstrations_use_existing_nodes():
    from docs.src.layouts.extensions.g6.layout import (
        DATA,
        DEMOS,
        SCENARIO_CASES,
        SCENARIO_OPTIONS,
        SCENE_OPTIONS,
        TREE_OPTIONS,
        scene_case,
        scenario_case,
        tree_case,
    )

    ids = {node["id"] for node in DATA["nodes"]}
    assert all(edge["source"] in ids and edge["target"] in ids for edge in DATA["edges"])
    assert len(DEMOS) == 4
    for demo in DEMOS:
        assert demo.layout() is not None

    assert [item["value"] for item in SCENE_OPTIONS] == [
        *[item["value"] for item in SCENARIO_OPTIONS],
        *[item["value"] for item in TREE_OPTIONS],
    ]
    for item in SCENE_OPTIONS:
        case_data, options = scene_case(item["value"])
        case_ids = {node["id"] for node in case_data["nodes"]}
        assert all(edge["source"] in case_ids and edge["target"] in case_ids for edge in case_data["edges"])
        assert options["behaviors"]

    scenario_demo = next(demo for demo in DEMOS if demo.id == "g6-scenarios").layout()
    radio_group, graph = scenario_demo.children
    assert isinstance(radio_group, dac.RadioGroup)
    assert all(isinstance(item, dac.Radio) for item in radio_group.children)
    assert [item.value for item in radio_group.children] == [item["value"] for item in SCENE_OPTIONS]
    assert graph.id == "g6-scenario-graph"

    for name in SCENARIO_CASES:
        case_data, options = scenario_case(name)
        case_ids = {node["id"] for node in case_data["nodes"]}
        assert all(edge["source"] in case_ids and edge["target"] in case_ids for edge in case_data["edges"])
        assert options["behaviors"]

    for item in TREE_OPTIONS:
        case_data, options = tree_case(item["value"])
        case_ids = {node["id"] for node in case_data["nodes"]}
        assert all(edge["source"] in case_ids and edge["target"] in case_ids for edge in case_data["edges"])
        assert all(isinstance(node["depth"], int) and "children" in node for node in case_data["nodes"])
        assert options["layout"]["type"] in {"indented", "mindmap", "fishbone", "dendrogram", "compact-box"}

    assert scenario_case("fund-flow")[1]["node"]["type"] == "dac-fund-flow"
    assert scenario_case("organization")[1]["node"]["type"] == "dac-organization"
    assert scenario_case("diagnosis")[1]["node"]["type"] == "dac-diagnosis"
    assert scenario_case("subgraph")[1]["node"]["type"] == "dac-subgraph"
    assert scenario_case("snake")[1]["edge"]["type"] == "dac-snake"
    assert tree_case("indented")[1]["node"]["type"] == "dac-indented"
    assert tree_case("mindmap")[1]["node"]["type"] == "dac-mindmap"


def test_basic_g6_examples_use_dream_of_the_red_chamber_relationships():
    from docs.src.layouts.extensions.g6.layout import DATA, basic, hierarchy, interaction
    from docs.src.utils.g6 import localize_g6_data

    labels = {node["data"]["label"] for node in DATA["nodes"]}
    assert {"Jia Baoyu", "Lin Daiyu", "Xue Baochai", "Wang Xifeng"} <= labels
    assert all(edge["data"]["relation"] == edge["style"]["labelText"] for edge in DATA["edges"])
    assert basic().data is DATA
    assert hierarchy().data is DATA
    interaction_layout = interaction()
    assert interaction_layout.children[0].style == {"maxWidth": 120, "position": "relative"}
    assert interaction_layout.children[1].data is DATA
    chinese = localize_g6_data(DATA, "zh-cn")
    assert {"贾宝玉", "林黛玉", "薛宝钗", "王熙凤"} <= {
        node["data"]["label"] for node in chinese["nodes"]
    }
    assert all(not edge["style"]["labelText"].isascii() for edge in chinese["edges"])


def test_indented_tree_matches_official_example():
    from docs.src.layouts.extensions.g6.layout import indented_case

    data, options = indented_case()
    assert data["nodes"][0]["id"] == "Modeling Methods"
    assert len(data["nodes"]) == 31
    assert len(data["edges"]) == 30
    assert options["x"] == 60
    assert options["autoFit"] is False
    assert options["layout"]["indent"] == 40
    assert options["layout"]["isHorizontal"] is True
    assert "dac-drag-branch" in options["behaviors"]
    assert "labelMaxWidth" not in options["node"].get("style", {})


def test_mindmap_uses_official_data_and_dynamic_sizes():
    from docs.src.layouts.extensions.g6.layout import modeling_tree_data, tree_case

    data, options = tree_case("mindmap")
    assert data == modeling_tree_data()
    assert len(data["nodes"]) == 31
    assert all("style" not in node for node in data["nodes"])
    assert options["node"] == {"type": "dac-mindmap"}
    assert options["layout"] == {"type": "mindmap", "direction": "H"}
    assert options["transforms"] == ["dac-assign-color-by-branch"]


def test_decision_fishbone_matches_official_example():
    from docs.src.layouts.extensions.g6.layout import tree_case

    data, options = tree_case("decision-fishbone")
    assert len(data["nodes"]) == 21
    assert len(data["edges"]) == 20
    assert data["nodes"][0]["id"] == "Overcome \n procrastination"
    assert len(data["nodes"][0]["children"]) == 5
    assert all("style" not in node for node in data["nodes"])
    assert options["padding"] == 10
    assert options["node"] == {"type": "dac-decision-fishbone"}
    assert options["layout"] == {"type": "fishbone", "direction": "LR", "hGap": 40, "vGap": 60}
    assert options["transforms"] == ["dac-assign-color-by-branch", "dac-arrange-edge-z-index"]


def test_radial_dendrogram_matches_official_example():
    from docs.src.layouts.extensions.g6.layout import tree_case

    data, options = tree_case("radial-dendrogram")
    assert len(data["nodes"]) == 239
    assert len(data["edges"]) == 238
    assert data["nodes"][0]["id"] == "flare"
    assert all(node["data"]["label"] == node["id"] for node in data["nodes"])
    assert all("style" not in node for node in data["nodes"])
    assert options["autoFit"] == "view"
    assert options["padding"] == 50
    assert options["node"]["style"] == {
        "size": 12,
        "labelBackground": True,
        "labelFontSize": 14,
        "labelFontFamily": "Gill Sans",
    }
    assert options["edge"] == {"type": "cubic-radial", "style": {"lineWidth": 3}}
    assert options["layout"] == {"type": "dendrogram", "radial": True, "preLayout": False}
    assert options["behaviors"] == [
        "drag-canvas",
        "zoom-canvas",
        "drag-element",
        {"key": "hover-activate", "type": "hover-activate", "degree": 5, "direction": "in", "inactiveState": "inactive"},
    ]
    assert options["transforms"] == ["place-radial-labels"]
    assert options["animation"] is False


def test_radial_compact_matches_official_example():
    from docs.src.layouts.extensions.g6.layout import tree_case

    data, options = tree_case("radial-compact")
    dendrogram_data, dendrogram_options = tree_case("radial-dendrogram")
    assert data == dendrogram_data
    assert options.pop("layout") == {
        "type": "compact-box",
        "radial": True,
        "direction": "RL",
        "getVGap": {"function": "g6RadialGap", "options": {"value": 40}},
        "getHGap": {"function": "g6RadialGap", "options": {"value": 80}},
        "preLayout": False,
    }
    dendrogram_options.pop("layout")
    assert options == dendrogram_options


def test_g6_demo_translation_preserves_identifiers_and_roundtrips():
    from docs.src.layouts.extensions.g6.layout import SCENARIO_OPTIONS, TREE_OPTIONS, scenario_case, tree_case
    from docs.src.utils.g6 import localize_g6_data
    from docs.src.utils.i18n import localize_component

    for factory, cases in [(tree_case, TREE_OPTIONS), (scenario_case, SCENARIO_OPTIONS)]:
        for case in cases:
            data, _ = factory(case["value"])
            chinese = localize_g6_data(data)
            english = localize_g6_data(chinese, "en-us")
            assert [node["id"] for node in chinese["nodes"]] == [node["id"] for node in data["nodes"]]
            assert [(e["source"], e["target"]) for e in chinese["edges"]] == [(e["source"], e["target"]) for e in data["edges"]]
            assert [node["id"] for node in english["nodes"]] == [node["id"] for node in data["nodes"]]
    data, _ = tree_case("cause-fishbone")
    component = localize_component(dac.G6(data=data))
    assert component.data["nodes"][0]["data"]["label"] == "产品盈利能力\n低于预期"
    assert localize_component(component, "en-us").data["nodes"][0]["data"]["label"] == data["nodes"][0]["id"]
    assert data["nodes"][0]["data"]["label"] == data["nodes"][0]["id"]


def test_cause_fishbone_matches_official_example():
    from docs.src.layouts.extensions.g6.layout import tree_case

    data, options = tree_case("cause-fishbone")
    assert len(data["nodes"]) == 31
    assert len(data["edges"]) == 30
    assert data["nodes"][0]["id"] == "Product Profitability\nBelow Expectations"
    assert len(data["nodes"][0]["children"]) == 6
    assert all(len(node["children"]) == 4 for node in data["nodes"] if node["depth"] == 1)
    assert all("style" not in node for node in data["nodes"])
    assert options["padding"] == 30
    assert options["node"] == {"type": "dac-cause-fishbone"}
    assert options["layout"] == {"type": "fishbone", "direction": "RL", "hGap": 40, "vGap": 60}
