import json
from copy import deepcopy
from typing import cast

import dash_antd_components as dac
from dash_antd_components.G6 import G6DataType

from ....config import RESOURCES_PATH
from ...spec import DemoSpec

CHARACTER_COLORS = {
    "Jia": "#f6bd16",
    "Lin": "#5b8ff9",
    "Xue": "#5ad8a6",
    "Wang": "#e8684a",
    "Shi": "#9270ca",
    "Other": "#6dc8ec",
}


def character_node(node_id, label, family):
    return {
        "id": node_id,
        "data": {"label": label, "family": family},
        "style": {"fill": CHARACTER_COLORS[family]},
    }


def relationship(source, target, label):
    return {
        "source": source,
        "target": target,
        "data": {"relation": label},
        "style": {"labelText": label},
    }


# A compact relationship graph whose identifiers remain stable across locales.
DATA = {
    "nodes": [
        character_node("jia-mu", "Jia Mu", "Jia"),
        character_node("jia-zheng", "Jia Zheng", "Jia"),
        character_node("wang-furen", "Lady Wang", "Wang"),
        character_node("jia-baoyu", "Jia Baoyu", "Jia"),
        character_node("jia-yuanchun", "Jia Yuanchun", "Jia"),
        character_node("jia-tanchun", "Jia Tanchun", "Jia"),
        character_node("lin-daiyu", "Lin Daiyu", "Lin"),
        character_node("xue-baochai", "Xue Baochai", "Xue"),
        character_node("wang-xifeng", "Wang Xifeng", "Wang"),
        character_node("jia-lian", "Jia Lian", "Jia"),
        character_node("shi-xiangyun", "Shi Xiangyun", "Shi"),
        character_node("miaoyu", "Miaoyu", "Other"),
    ],
    "edges": [
        relationship("jia-mu", "jia-zheng", "Mother and son"),
        relationship("jia-zheng", "jia-baoyu", "Father and son"),
        relationship("wang-furen", "jia-baoyu", "Mother and son"),
        relationship("jia-zheng", "jia-yuanchun", "Father and daughter"),
        relationship("wang-furen", "jia-yuanchun", "Mother and daughter"),
        relationship("jia-zheng", "jia-tanchun", "Father and daughter"),
        relationship("jia-mu", "lin-daiyu", "Grandmother and granddaughter"),
        relationship("jia-baoyu", "lin-daiyu", "Cousins and confidants"),
        relationship("jia-baoyu", "xue-baochai", "Husband and wife"),
        relationship("wang-furen", "wang-xifeng", "Aunt and niece"),
        relationship("jia-lian", "wang-xifeng", "Husband and wife"),
        relationship("jia-mu", "shi-xiangyun", "Grand-aunt and grandniece"),
        relationship("lin-daiyu", "xue-baochai", "Friends"),
        relationship("lin-daiyu", "miaoyu", "Friends"),
    ],
}

SCENARIO_OPTIONS = [
    {"label": "资金流向图", "value": "fund-flow"},
    {"label": "组织架构图", "value": "organization"},
    {"label": "系统诊断流程图", "value": "diagnosis"},
    {"label": "子图", "value": "subgraph"},
    {"label": "S 型流程图", "value": "snake"},
]

TREE_OPTIONS = [
    {"label": "缩进树", "value": "indented"},
    {"label": "思维导图", "value": "mindmap"},
    {"label": "决策型鱼骨图", "value": "decision-fishbone"},
    {"label": "原因型鱼骨图", "value": "cause-fishbone"},
    {"label": "径向生态树", "value": "radial-dendrogram"},
    {"label": "径向紧凑树", "value": "radial-compact"},
]

SCENE_OPTIONS = [*SCENARIO_OPTIONS, *TREE_OPTIONS]

VISUALIZATION_TREE = {
    "id": "visualization",
    "label": "可视化方法",
    "children": [
        {
            "id": "charts",
            "label": "图表",
            "children": [
                {"id": "bar", "label": "柱状图"},
                {"id": "line", "label": "折线图"},
                {"id": "scatter", "label": "散点图"},
            ],
        },
        {
            "id": "graphs",
            "label": "关系图",
            "children": [
                {"id": "network", "label": "网络图"},
                {"id": "tree", "label": "树图"},
                {"id": "flow", "label": "流程图"},
            ],
        },
        {
            "id": "maps",
            "label": "地图",
            "children": [
                {"id": "point-map", "label": "点地图"},
                {"id": "heat-map", "label": "热力地图"},
                {"id": "route-map", "label": "路径地图"},
            ],
        },
    ],
}

DECISION_TREE = {
    "id": "delivery-quality",
    "label": "提升交付质量",
    "children": [
        {
            "id": "process",
            "label": "流程",
            "children": [
                {"id": "review", "label": "评审机制"},
                {"id": "acceptance", "label": "验收标准"},
            ],
        },
        {
            "id": "tools",
            "label": "工具",
            "children": [
                {"id": "automation", "label": "自动化测试"},
                {"id": "monitoring", "label": "质量监控"},
            ],
        },
        {
            "id": "collaboration",
            "label": "协作",
            "children": [
                {"id": "ownership", "label": "明确职责"},
                {"id": "feedback", "label": "缩短反馈周期"},
            ],
        },
        {
            "id": "planning",
            "label": "规划",
            "children": [
                {"id": "priority", "label": "任务优先级"},
                {"id": "milestone", "label": "里程碑管理"},
            ],
        },
    ],
}

CAUSE_TREE = {
    "id": "profitability",
    "label": "利润低于预期",
    "children": [
        {
            "id": "positioning",
            "label": "品牌定位",
            "children": [
                {"id": "packaging", "label": "产品包装"},
                {"id": "pricing", "label": "定价策略"},
            ],
        },
        {
            "id": "channels",
            "label": "销售渠道",
            "children": [
                {"id": "coverage", "label": "区域覆盖"},
                {"id": "partners", "label": "合作伙伴"},
            ],
        },
        {
            "id": "awareness",
            "label": "市场认知",
            "children": [
                {"id": "media", "label": "媒体组合"},
                {"id": "advertising", "label": "广告投入"},
            ],
        },
        {
            "id": "repurchase",
            "label": "复购率",
            "children": [
                {"id": "experience", "label": "用户体验"},
                {"id": "service", "label": "售后服务"},
            ],
        },
    ],
}


def tree_graph_data(root):
    nodes = []
    edges = []

    def visit(item, parent=None, depth=0):
        children = item.get("children", [])
        node = {
            "id": item["id"],
            "depth": depth,
            "data": {"label": item["label"], "depth": depth},
            "children": [child["id"] for child in children],
        }
        if depth == 0:
            node["style"] = {"fill": "#1677ff", "labelFill": "#ffffff"}
        nodes.append(node)
        if parent:
            edges.append({"source": parent, "target": item["id"]})
        for child in children:
            visit(child, item["id"], depth + 1)

    visit(root)
    return {"nodes": nodes, "edges": edges}


BRANCH_COLORS = [
    "#1783FF",
    "#F08F56",
    "#D580FF",
    "#00C9C9",
    "#7863FF",
    "#DB9D0D",
    "#60C42D",
]


def style_tree_branches(data, *, directions=False):
    nodes = {node["id"]: node for node in data["nodes"]}
    root = data["nodes"][0]

    def apply(node_id, color, direction):
        node = nodes[node_id]
        node["style"] = {**node.get("style", {}), "color": color, "direction": direction}
        for child_id in node.get("children", []):
            apply(child_id, color, direction)

    for index, child_id in enumerate(root.get("children", [])):
        apply(child_id, BRANCH_COLORS[index % len(BRANCH_COLORS)], "left" if directions and index % 2 else "right")
    return data


# Official G6 decision-tree example data.
FUND_FLOW_TREE = {
    "id": "g1",
    "name": "Name1",
    "count": 123456,
    "label": "538.90",
    "currency": "Yuan",
    "rate": 1,
    "status": "B",
    "variableName": "V1",
    "variableValue": 0.341,
    "variableUp": False,
    "children": [
        {
            "id": "g12",
            "name": "Deal with LONG label LONG label LONG label LONG label",
            "count": 123456,
            "label": "338.00",
            "rate": 0.627,
            "status": "R",
            "currency": "Yuan",
            "variableName": "V2",
            "variableValue": 0.179,
            "variableUp": True,
            "children": [
                {
                    "id": "g121",
                    "name": "Name3",
                    "collapsed": True,
                    "count": 123456,
                    "label": "138.00",
                    "rate": 0.123,
                    "status": "B",
                    "currency": "Yuan",
                    "variableName": "V2",
                    "variableValue": 0.27,
                    "variableUp": True,
                    "children": [
                        {
                            "id": "g1211",
                            "name": "Name4",
                            "count": 123456,
                            "label": "138.00",
                            "rate": 1,
                            "status": "B",
                            "currency": "Yuan",
                            "variableName": "V1",
                            "variableValue": 0.164,
                            "variableUp": False,
                            "children": [],
                        }
                    ],
                },
                {
                    "id": "g122",
                    "name": "Name5",
                    "collapsed": True,
                    "count": 123456,
                    "label": "100.00",
                    "rate": 0.296,
                    "status": "G",
                    "currency": "Yuan",
                    "variableName": "V1",
                    "variableValue": 0.259,
                    "variableUp": True,
                    "children": [
                        {
                            "id": "g1221",
                            "name": "Name6",
                            "count": 123456,
                            "label": "40.00",
                            "rate": 0.4,
                            "status": "G",
                            "currency": "Yuan",
                            "variableName": "V1",
                            "variableValue": 0.135,
                            "variableUp": True,
                            "children": [
                                {
                                    "id": "g12211",
                                    "name": "Name6-1",
                                    "count": 123456,
                                    "label": "40.00",
                                    "rate": 1,
                                    "status": "R",
                                    "currency": "Yuan",
                                    "variableName": "V1",
                                    "variableValue": 0.181,
                                    "variableUp": True,
                                    "children": [],
                                }
                            ],
                        },
                        {
                            "id": "g1222",
                            "name": "Name7",
                            "count": 123456,
                            "label": "60.00",
                            "rate": 0.6,
                            "status": "G",
                            "currency": "Yuan",
                            "variableName": "V1",
                            "variableValue": 0.239,
                            "variableUp": False,
                            "children": [],
                        },
                    ],
                },
                {
                    "id": "g123",
                    "name": "Name8",
                    "collapsed": True,
                    "count": 123456,
                    "label": "100.00",
                    "rate": 0.296,
                    "status": "DI",
                    "currency": "Yuan",
                    "variableName": "V2",
                    "variableValue": 0.131,
                    "variableUp": False,
                    "children": [
                        {
                            "id": "g1231",
                            "name": "Name8-1",
                            "count": 123456,
                            "label": "100.00",
                            "rate": 1,
                            "status": "DI",
                            "currency": "Yuan",
                            "variableName": "V2",
                            "variableValue": 0.131,
                            "variableUp": False,
                            "children": [],
                        }
                    ],
                },
            ],
        },
        {
            "id": "g13",
            "name": "Name9",
            "count": 123456,
            "label": "100.90",
            "rate": 0.187,
            "status": "B",
            "currency": "Yuan",
            "variableName": "V2",
            "variableValue": 0.221,
            "variableUp": True,
            "children": [
                {
                    "id": "g131",
                    "name": "Name10",
                    "count": 123456,
                    "label": "33.90",
                    "rate": 0.336,
                    "status": "R",
                    "currency": "Yuan",
                    "variableName": "V1",
                    "variableValue": 0.12,
                    "variableUp": True,
                    "children": [],
                },
                {
                    "id": "g132",
                    "name": "Name11",
                    "count": 123456,
                    "label": "67.00",
                    "rate": 0.664,
                    "status": "G",
                    "currency": "Yuan",
                    "variableName": "V1",
                    "variableValue": 0.241,
                    "variableUp": False,
                    "children": [],
                },
            ],
        },
        {
            "id": "g14",
            "name": "Name12",
            "count": 123456,
            "label": "100.00",
            "rate": 0.186,
            "status": "G",
            "currency": "Yuan",
            "variableName": "V2",
            "variableValue": 0.531,
            "variableUp": True,
            "children": [],
        },
    ],
}


def fund_flow_case():
    data = {"nodes": [], "edges": []}

    def visit(item, depth=0):
        children = item.get("children", [])
        node = {key: value for key, value in item.items() if key != "children"}
        node["children"] = [child["id"] for child in children]
        node["style"] = {**item.get("style", {}), "collapsed": depth >= 2}
        data["nodes"].append(node)
        for child in children:
            data["edges"].append({"source": item["id"], "target": child["id"]})
            visit(child, depth + 1)

    visit(FUND_FLOW_TREE)
    return data, {
        "autoFit": "view",
        "layout": {
            "type": "indented",
            "direction": "LR",
            "dropCap": False,
            "indent": 300,
            "preLayout": False,
        },
        "node": {
            "type": "dac-fund-flow",
            "style": {
                "size": [202, 60],
                "ports": [{"placement": "left"}, {"placement": "right"}],
                "radius": 4,
            },
        },
        "edge": {"type": "cubic-horizontal", "style": {"stroke": "#CED4D9"}},
        "behaviors": ["zoom-canvas", "drag-canvas"],
    }


ORGANIZATION_DATA = {
    "nodes": [
        {
            "id": "0",
            "data": {
                "email": "ejoplin@yoyodyne.com",
                "fax": "555-0101",
                "name": "Eric Joplin",
                "phone": "555-0100",
                "position": "Chief Executive Officer",
                "status": "online",
            },
        },
        {
            "id": "1",
            "data": {
                "email": "groberts@yoyodyne.com",
                "fax": "555-0101",
                "name": "Gary Roberts",
                "phone": "555-0100",
                "position": "Chief Executive Assistant",
                "status": "busy",
            },
        },
        {
            "id": "2",
            "data": {
                "email": "aburns@yoyodyne.com",
                "fax": "555-0103",
                "name": "Alex Burns",
                "phone": "555-0102",
                "position": "Senior Executive Assistant",
                "status": "offline",
            },
        },
        {
            "id": "4",
            "data": {
                "email": "msmith@yoyodyne.com",
                "fax": "555-0115",
                "name": "Mary Smith",
                "phone": "555-0114",
                "position": "Finance Manager",
                "status": "busy",
            },
        },
        {
            "id": "5",
            "data": {
                "email": "bwhite@yoyodyne.com",
                "fax": "555-0117",
                "name": "Bob White",
                "phone": "555-0116",
                "position": "HR Manager",
                "status": "online",
            },
        },
        {
            "id": "6",
            "data": {
                "email": "jjones@yoyodyne.com",
                "fax": "555-0119",
                "name": "John Jones",
                "phone": "555-0118",
                "position": "IT Manager",
                "status": "offline",
            },
        },
        {
            "id": "7",
            "data": {
                "email": "klee@yoyodyne.com",
                "fax": "555-0121",
                "name": "Karen Lee",
                "phone": "555-0120",
                "position": "Marketing Manager",
                "status": "online",
            },
        },
        {
            "id": "8",
            "data": {
                "email": "dmiller@yoyodyne.com",
                "fax": "555-0123",
                "name": "David Miller",
                "phone": "555-0122",
                "position": "Sales Manager",
                "status": "busy",
            },
        },
        {
            "id": "9",
            "data": {
                "email": "rjoe@yoyodyne.com",
                "fax": "555-0125",
                "name": "Rachel Joe",
                "phone": "555-0124",
                "position": "Operations Manager",
                "status": "offline",
            },
        },
        {
            "id": "10",
            "data": {
                "email": "tadams@yoyodyne.com",
                "fax": "555-0127",
                "name": "Tom Adams",
                "phone": "555-0126",
                "position": "Product Manager",
                "status": "online",
            },
        },
        {
            "id": "11",
            "data": {
                "email": "wbrown@yoyodyne.com",
                "fax": "555-0129",
                "name": "Will Brown",
                "phone": "555-0128",
                "position": "Customer Support Manager",
                "status": "busy",
            },
        },
        {
            "id": "12",
            "data": {
                "email": "dmartin@yoyodyne.com",
                "fax": "555-0131",
                "name": "Diana Martin",
                "phone": "555-0130",
                "position": "Compliance Officer",
                "status": "offline",
            },
        },
        {
            "id": "13",
            "data": {
                "email": "jwilson@yoyodyne.com",
                "fax": "555-0133",
                "name": "Jim Wilson",
                "phone": "555-0132",
                "position": "Legal Counsel",
                "status": "online",
            },
        },
        {
            "id": "14",
            "data": {
                "email": "charris@yoyodyne.com",
                "fax": "555-0135",
                "name": "Cathy Harris",
                "phone": "555-0134",
                "position": "Procurement Manager",
                "status": "busy",
            },
        },
        {
            "id": "15",
            "data": {
                "email": "eblack@yoyodyne.com",
                "fax": "555-0137",
                "name": "Evan Black",
                "phone": "555-0136",
                "position": "Logistics Manager",
                "status": "offline",
            },
        },
        {
            "id": "16",
            "data": {
                "email": "ywang@yoyodyne.com",
                "fax": "555-0139",
                "name": "Yvonne Wang",
                "phone": "555-0138",
                "position": "Research and Development Manager",
                "status": "online",
            },
        },
        {
            "id": "17",
            "data": {
                "email": "jsanchez@yoyodyne.com",
                "fax": "555-0141",
                "name": "Juan Sanchez",
                "phone": "555-0140",
                "position": "Chief Technology Officer",
                "status": "busy",
            },
        },
        {
            "id": "18",
            "data": {
                "email": "mjones@yoyodyne.com",
                "fax": "555-0143",
                "name": "Molly Jones",
                "phone": "555-0142",
                "position": "Chief Financial Officer",
                "status": "offline",
            },
        },
        {
            "id": "19",
            "data": {
                "email": "rking@yoyodyne.com",
                "fax": "555-0145",
                "name": "Richard King",
                "phone": "555-0144",
                "position": "Chief Operating Officer",
                "status": "online",
            },
        },
    ],
    "edges": [
        {"source": "0", "target": "1"},
        {"source": "1", "target": "2"},
        {"source": "0", "target": "17"},
        {"source": "0", "target": "18"},
        {"source": "0", "target": "19"},
        {"source": "17", "target": "6"},
        {"source": "17", "target": "16"},
        {"source": "18", "target": "4"},
        {"source": "18", "target": "12"},
        {"source": "19", "target": "9"},
        {"source": "19", "target": "15"},
        {"source": "4", "target": "5"},
        {"source": "4", "target": "10"},
        {"source": "5", "target": "8"},
        {"source": "6", "target": "11"},
        {"source": "9", "target": "7"},
        {"source": "15", "target": "13"},
        {"source": "15", "target": "14"},
    ],
}


def organization_case():
    return deepcopy(ORGANIZATION_DATA), {
        "autoFit": "view",
        "layout": {"type": "dagre"},
        "node": {
            "type": "dac-organization",
            "style": {
                "labelPlacement": "center",
                "lineWidth": 1,
                "ports": [{"placement": "top"}, {"placement": "bottom"}],
                "radius": 2,
                "shadowBlur": 10,
                "shadowColor": "#e0e0e0",
                "shadowOffsetX": 3,
                "size": [150, 60],
                "stroke": "#C0C0C0",
            },
        },
        "edge": {"type": "polyline", "style": {"router": {"type": "orth"}, "stroke": "#C0C0C0"}},
        "behaviors": ["dac-level-of-detail", "zoom-canvas", "drag-canvas"],
    }


DIAGNOSIS_DATA = {
    "nodes": [
        {"id": "0", "data": {"type": "pre-inspection", "text": "Check I/O wait (top)"}},
        {"id": "1", "data": {"type": "pre-inspection", "text": "Check swap (free-m)"}},
        {"id": "2", "data": {"type": "pre-inspection", "text": "Check % CPU (top)"}},
        {"id": "3", "data": {"type": "problem", "text": "RAM PROBLEM"}},
        {"id": "4", "data": {"type": "problem", "text": "I/O"}},
        {"id": "5", "data": {"type": "problem", "text": "APP PROBLEM"}},
        {"id": "6", "data": {"type": "problem", "text": "CPU PROBLEM"}},
        {"id": "7", "data": {"type": "inspection", "text": "What's hogging RAM? (top)"}},
        {"id": "8", "data": {"type": "inspection", "text": "Check history - Is the usage an anomaly?"}},
        {"id": "9", "data": {"type": "solution", "text": "Kill processes"}},
        {"id": "10", "data": {"type": "solution", "text": "Infrastructure problem - add RAM"}},
        {"id": "11", "data": {"type": "inspection", "text": "What's hogging IO? (lotop)"}},
        {
            "id": "12",
            "data": {
                "type": "inspection",
                "text": "Look for an external dependency. Use strace and Iso to track down issues",
            },
        },
        {
            "id": "13",
            "data": {"type": "inspection", "text": "Confirm by checking CPU % user time (top) expect it to be high"},
        },
        {"id": "14", "data": {"type": "inspection", "text": "Check list of processes (top) - which are using CPU?"}},
        {"id": "15", "data": {"type": "inspection", "text": "Check-history - Is the usage an anomaly?"}},
        {"id": "16", "data": {"type": "solution", "text": "Kill processes"}},
        {"id": "17", "data": {"type": "solution", "text": "Infrastructure problem - add cores"}},
    ],
    "edges": [
        {"source": "0", "target": "1", "data": {"text": "HIGH"}},
        {"source": "0", "target": "2", "data": {"text": "LOW"}},
        {"source": "1", "target": "3", "data": {"text": "HIGH"}},
        {"source": "1", "target": "4", "data": {"text": "LOW"}},
        {"source": "2", "target": "5", "data": {"text": "HIGH"}},
        {"source": "2", "target": "6", "data": {"text": "LOW"}},
        {"source": "3", "target": "7", "data": {}},
        {"source": "7", "target": "8", "data": {}},
        {"source": "8", "target": "9", "data": {"text": "YES"}},
        {"source": "8", "target": "10", "data": {"text": "NO"}},
        {"source": "4", "target": "11", "data": {}},
        {"source": "5", "target": "12", "data": {}},
        {"source": "6", "target": "13", "data": {}},
        {"source": "13", "target": "14", "data": {}},
        {"source": "14", "target": "15", "data": {}},
        {"source": "15", "target": "16", "data": {"text": "YES"}},
        {"source": "15", "target": "17", "data": {"text": "NO"}},
    ],
}


def diagnosis_case():
    data = deepcopy(DIAGNOSIS_DATA)
    sizes = {"pre-inspection": [240, 120], "problem": [200, 120], "inspection": [330, 100], "solution": [200, 120]}
    for node in data["nodes"]:
        width, height = sizes.get(node["data"]["type"], [200, 80])
        node["style"] = {"size": [width, height], "dx": -width / 2, "dy": -height / 2}
    for edge in data["edges"]:
        edge["style"] = {"labelText": edge["data"].get("text", "")}
    return data, {
        "autoFit": "view",
        "layout": {"type": "antv-dagre"},
        "node": {
            "type": "dac-diagnosis",
            "style": {"ports": [{"placement": "top"}, {"placement": "bottom"}]},
            "state": {"active": {"halo": False}, "selected": {"halo": False}},
        },
        "edge": {
            "type": "polyline",
            "style": {
                "router": {"type": "orth"},
                "lineWidth": 3,
                "radius": 20,
                "stroke": "#8b9baf",
                "endArrow": True,
                "labelFill": "#8b9baf",
                "labelFontWeight": 600,
                "labelBackground": True,
                "labelBackgroundFill": "#f8f8f8",
                "labelBackgroundOpacity": 1,
                "labelBackgroundLineWidth": 3,
                "labelBackgroundStroke": "#8b9baf",
                "labelPadding": [1, 10],
                "labelBackgroundRadius": 4,
            },
            "state": {"active": {"stroke": "#f6c523", "labelBackgroundStroke": "#f6c523", "halo": False}},
        },
        "behaviors": ["zoom-canvas", "drag-canvas", "dac-hover-element", "click-select"],
    }


def subgraph_case():
    nodes = []
    for id_, combo, x, y, count in [("1", "A", 120, 70, 8), ("2", "C", 370, 70, 4), ("node-4", "D", 370, 200, 4)]:
        nodes.append(
            {
                "id": id_,
                "combo": combo,
                "style": {"x": x, "y": y},
                "data": {
                    "data": {
                        "nodes": [{"id": f"node-{index}"} for index in range(1, count + 1)],
                        "edges": [{"source": "node-1", "target": f"node-{index}"} for index in range(2, count + 1)],
                    }
                },
            }
        )
    combos = []
    for id_, parent, values, collapsed in [
        ("root", None, [50, 45, 70], False),
        ("A", "root", [30, 90], False),
        ("B", "root", [60, 80], True),
        ("C", "B", [60], True),
        ("D", "B", [80], True),
    ]:
        combo = {"id": id_, "data": {"data": [{"name": "percent", "value": value} for value in values]}}
        if parent:
            combo["combo"] = parent
        if collapsed:
            combo["style"] = {"collapsed": True}
        combos.append(combo)
    return {"nodes": nodes, "edges": [], "combos": combos}, {
        "animation": False,
        "autoFit": False,
        "zoom": 0.8,
        "node": {"type": "dac-subgraph", "style": {"dx": -100, "dy": -50}},
        "combo": {
            "type": "dac-card",
            "style": {"collapsedSize": [200, 100], "collapsedMarker": False, "radius": 10},
        },
        "behaviors": [{"type": "drag-element"}, "collapse-expand", "zoom-canvas", "drag-canvas"],
        "plugins": [{"type": "contextmenu"}],
    }


def snake_case():
    labels = ["开始流程"] + [f"流程{index}" for index in range(1, 15)] + ["流程结束"]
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
    nodes = [
        {
            "id": str(index),
            "data": {"label": label, **({"time": times[index]} if index < len(times) else {})},
            "style": {
                "fill": "#1783ff" if index < 11 else "#d9d9d9",
                "stroke": "lightblue" if index < 11 else "",
                "badges": [
                    {
                        "background": False,
                        "fill": "#858ca6",
                        "fontSize": 10,
                        "offsetY": 39,
                        "placement": "bottom",
                        "text": times[index] if index < len(times) else "--",
                    }
                ],
            },
        }
        for index, label in enumerate(labels)
    ]
    edges = [
        {
            "source": str(index),
            "target": str(index + 1),
            "data": {"done": index < 10},
            "style": {"stroke": "#1783ff" if index < 10 else "#d9d9d9"},
        }
        for index in range(len(nodes) - 1)
    ]
    return {"nodes": nodes, "edges": edges}, {
        "autoFit": "center",
        "layout": {"type": "snake", "cols": 6, "rowGap": 200, "padding": [20, 140, 80]},
        "node": {
            "style": {
                "size": 8,
                "lineWidth": 2,
                "labelFontWeight": 500,
                "labelOffsetY": 8,
                "badge": True,
            }
        },
        "edge": {
            "type": "dac-snake",
            "style": {"lineWidth": 2},
        },
        "behaviors": ["drag-canvas", "zoom-canvas"],
    }


SCENARIO_CASES = {
    "fund-flow": fund_flow_case,
    "organization": organization_case,
    "diagnosis": diagnosis_case,
    "subgraph": subgraph_case,
    "snake": snake_case,
}


def scenario_case(name="fund-flow"):
    return SCENARIO_CASES.get(name, fund_flow_case)()


def scene_case(name="fund-flow"):
    if name in SCENARIO_CASES:
        return scenario_case(name)
    return tree_case(name)


def style_tree_case_nodes(data, name):
    fishbone = name.endswith("fishbone")
    for node in data["nodes"]:
        label = node["data"]["label"]
        depth = node["depth"]
        color = node.get("style", {}).get("color", "#576286")
        if name == "indented":
            node["style"].update(
                {
                    "size": [max(40, len(label) * 14 + 6), 20],
                    "labelBackground": node["id"] == "visualization",
                    "labelBackgroundRadius": 0,
                    "labelBackgroundFill": "#576286",
                    "labelFill": "#fff" if node["id"] == "visualization" else "#666",
                    "labelTextAlign": "center" if node["id"] == "visualization" else "left",
                    "labelTextBaseline": "top",
                    "ports": [
                        {"key": "in", "placement": "right-bottom"},
                        {"key": "out", "placement": "left-bottom"},
                    ],
                }
            )
        elif name == "mindmap":
            is_root = depth == 0
            node["style"].update(
                {
                    "size": [
                        max(72, len(label) * (24 if is_root else 16) + (40 if is_root else 30)),
                        48 if is_root else 32,
                    ],
                    "fill": "#EFF0F0" if is_root else "transparent",
                    "labelFill": "#262626",
                    "labelFontSize": 24 if is_root else 16,
                    "labelFontWeight": 600 if is_root else 400,
                    "labelPlacement": "center",
                    "ports": (
                        [{"placement": "right"}, {"placement": "left"}]
                        if is_root
                        else [{"placement": "right-bottom"}, {"placement": "left-bottom"}]
                    ),
                    "radius": 8 if is_root else 0,
                }
            )
        elif fishbone and depth == 0:
            node["style"].update(
                {
                    "size": [max(180, len(label) * 24 + 80), 90 if name == "cause-fishbone" else 70],
                    "fill": "#EFF0F0",
                    "labelFill": "#262626",
                    "labelFontWeight": "bold",
                    "labelFontSize": 24,
                    "labelPlacement": "center",
                    "radius": 8,
                }
            )
        elif fishbone and depth == 1:
            node["style"].update(
                {
                    "size": [max(120, len(label) * 18 + 50), 42],
                    "fill": color,
                    "fillOpacity": 0.6 if name == "cause-fishbone" else 1,
                    "stroke": "#252525" if name == "cause-fishbone" else color,
                    "lineWidth": 2,
                    "labelFill": "#252525" if name == "cause-fishbone" else "#fff",
                    "labelFontSize": 18,
                    "labelFontWeight": 600,
                    "labelPlacement": "center",
                    "radius": 8,
                }
            )
        elif fishbone:
            node["style"].update(
                {
                    "size": [2, 30],
                    "fill": "transparent",
                    "labelFill": "#262626",
                    "labelFontSize": 16,
                    "labelPlacement": "left" if name == "cause-fishbone" else "right",
                }
            )
    return data


def modeling_tree_data():
    def branch(name, children):
        return {
            "id": name,
            "label": name,
            "children": [{"id": child, "label": child} if isinstance(child, str) else child for child in children],
        }

    root = branch(
        "Modeling Methods",
        [
            branch(
                "Classification",
                [
                    "Logistic regression",
                    "Linear discriminant analysis",
                    "Rules",
                    "Decision trees",
                    "Naive Bayes",
                    "K nearest neighbor",
                    "Probabilistic neural network",
                    "Support vector machine",
                ],
            ),
            branch(
                "Consensus",
                [
                    branch(
                        "Models diversity",
                        [
                            "Different initializations",
                            "Different parameter choices",
                            "Different architectures",
                            "Different modeling methods",
                            "Different training sets",
                            "Different feature sets",
                        ],
                    ),
                    branch("Methods", ["Classifier selection", "Classifier fusion"]),
                    branch("Common", ["Bagging", "Boosting", "AdaBoost"]),
                ],
            ),
            branch(
                "Regression",
                [
                    "Multiple linear regression",
                    "Partial least squares",
                    "Multi-layer feed forward neural network",
                    "General regression neural network",
                    "Support vector regression",
                ],
            ),
        ],
    )
    data = tree_graph_data(root)
    for node in data["nodes"]:
        node.pop("style", None)
    return data


def indented_case():
    return modeling_tree_data(), {
        "x": 60,
        "autoFit": False,
        "node": {"type": "dac-indented"},
        "edge": {"type": "dac-indented"},
        "layout": {"type": "indented", "direction": "LR", "isHorizontal": True, "indent": 40},
        "behaviors": ["scroll-canvas", "dac-drag-branch", "dac-collapse-expand-tree", "click-select"],
    }


def decision_fishbone_case():
    branches = {
        "Perfectionism": ["Correctly assess the difficulty of things", "Complete first, then improve", "Just do it"],
        "Improve concentration": [
            "Pomodoro Technique",
            "Limited time, limited quantity, only do one thing at a time",
            "Improve anti-interference ability, reduce interruptions",
        ],
        "Set a clear task management process": [
            "Set priorities for completed tasks",
            "Break down specific executable goals",
            "Collect-sort-sort-execute feedback-summary",
        ],
        "Establish positive feedback": ["Do what you like", "Spiritual motivation", "Material motivation"],
        "Relax and enjoy": [
            "Focus on process rather than results",
            "Driven by needs rather than anxiety",
            "Accept and understand",
        ],
    }
    title = "Overcome \n procrastination"
    root = {
        "id": title,
        "label": title,
        "children": [
            {"id": name, "label": name, "children": [{"id": child, "label": child} for child in children]}
            for name, children in branches.items()
        ],
    }
    data = tree_graph_data(root)
    for node in data["nodes"]:
        node.pop("style", None)
    return data, {
        "autoFit": "view",
        "padding": 10,
        "node": {"type": "dac-decision-fishbone"},
        "edge": {"type": "polyline"},
        "layout": {"type": "fishbone", "direction": "LR", "hGap": 40, "vGap": 60},
        "behaviors": ["zoom-canvas", "drag-canvas"],
        "transforms": ["dac-assign-color-by-branch", "dac-arrange-edge-z-index"],
    }


def cause_fishbone_case():
    branches = {
        "Problem Description": [
            "Brand Sales Volume",
            "Market Capacity",
            "Brand Market Share",
            "Total Contribution Margin",
        ],
        "Brand Positioning": ["Packaging", "Brand Name", "Selling Price", "Product Specifications"],
        "Distribution Channels": ["Region", "Channel", "Customer Type", "Sales Personnel Coverage"],
        "Market Awareness": ["Regional Weighting", "Media Mix", "Advertising Investment", "Quality Perception"],
        "Trial Purchase": ["In-store Display", "Promotion Type", "Timing of Promotion", "Supply Assurance"],
        "Repeat Purchase": ["Consumer Profile", "Usage Occasion", "Frequency of Use", "Returns Due to Product Issues"],
    }
    title = "Product Profitability\nBelow Expectations"
    root = {
        "id": title,
        "label": title,
        "children": [
            {"id": name, "label": name, "children": [{"id": child, "label": child} for child in children]}
            for name, children in branches.items()
        ],
    }
    data = tree_graph_data(root)
    for node in data["nodes"]:
        node.pop("style", None)
    return data, {
        "autoFit": "view",
        "padding": 30,
        "node": {"type": "dac-cause-fishbone"},
        "edge": {"type": "polyline"},
        "layout": {"type": "fishbone", "direction": "RL", "hGap": 40, "vGap": 60},
        "behaviors": ["zoom-canvas", "drag-canvas"],
        "transforms": ["dac-assign-color-by-branch", "dac-arrange-edge-z-index"],
    }


def radial_dendrogram_case():
    root = json.loads((RESOURCES_PATH / "g6" / "flare.json").read_text(encoding="utf-8"))
    nodes, edges = [], []

    def visit(datum, depth=0):
        children = datum.get("children", [])
        nodes.append(
            {
                **datum,
                "depth": depth,
                "children": [child["id"] for child in children],
                "data": {"label": datum["id"]},
            }
        )
        for child in children:
            edges.append({"source": datum["id"], "target": child["id"]})
            visit(child, depth + 1)

    visit(root)
    return {"nodes": nodes, "edges": edges}, {
        "autoFit": "view",
        "padding": 50,
        "node": {
            "style": {
                "size": 12,
                "labelBackground": True,
                "labelFontSize": 14,
                "labelFontFamily": "Gill Sans",
            }
        },
        "edge": {"type": "cubic-radial", "style": {"lineWidth": 3}},
        "layout": {"type": "dendrogram", "radial": True, "preLayout": False},
        "behaviors": [
            "drag-canvas",
            "zoom-canvas",
            "drag-element",
            {
                "key": "hover-activate",
                "type": "hover-activate",
                "degree": 5,
                "direction": "in",
                "inactiveState": "inactive",
            },
        ],
        "transforms": ["place-radial-labels"],
        "animation": False,
    }


RADIAL_TREE_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.g6RadialGap = function (node, options) {
    return options.value;
};
"""


def radial_compact_case():
    data, options = radial_dendrogram_case()
    options["layout"] = {
        "type": "compact-box",
        "radial": True,
        "direction": "RL",
        "getVGap": {"function": "g6RadialGap", "options": {"value": 40}},
        "getHGap": {"function": "g6RadialGap", "options": {"value": 80}},
        "preLayout": False,
    }
    return data, options


def tree_case(name="indented"):
    cases = {
        "radial-dendrogram": radial_dendrogram_case,
        "radial-compact": radial_compact_case,
        "cause-fishbone": cause_fishbone_case,
        "decision-fishbone": decision_fishbone_case,
        "indented": indented_case,
    }
    if name in cases:
        return cases[name]()
    if name == "mindmap":
        return modeling_tree_data(), {
            "autoFit": "view",
            "animation": False,
            "node": {"type": "dac-mindmap"},
            "edge": {"type": "dac-mindmap"},
            "layout": {"type": "mindmap", "direction": "H"},
            "behaviors": ["drag-canvas", "zoom-canvas", "dac-collapse-expand-tree"],
            "transforms": ["dac-assign-color-by-branch"],
        }
    root = CAUSE_TREE if name == "cause-fishbone" else DECISION_TREE if name == "decision-fishbone" else VISUALIZATION_TREE
    layouts = {
        "indented": {"type": "indented", "direction": "LR", "indent": 150},
        "mindmap": {"type": "mindmap", "direction": "H"},
        "decision-fishbone": {"type": "fishbone", "direction": "LR", "hGap": 44, "vGap": 54},
        "cause-fishbone": {"type": "fishbone", "direction": "RL", "hGap": 44, "vGap": 54},
        "radial-dendrogram": {"type": "dendrogram", "radial": True, "preLayout": False},
        "radial-compact": {
            "type": "compact-box",
            "radial": True,
            "direction": "RL",
            "preLayout": False,
        },
    }
    radial = name.startswith("radial-")
    fishbone = name.endswith("fishbone")
    data = style_tree_branches(tree_graph_data(root), directions=name == "mindmap")
    style_tree_case_nodes(data, name)

    node_type = "rect"
    edge_type = "polyline"
    behaviors = ["drag-canvas", "zoom-canvas"]
    transforms = []
    if name == "indented":
        node_type = edge_type = "dac-indented"
        behaviors = ["scroll-canvas", "dac-collapse-expand-tree", "click-select"]
    elif name == "mindmap":
        node_type = "dac-mindmap"
        edge_type = "dac-mindmap"
        behaviors.append("dac-collapse-expand-tree")
        transforms = ["dac-assign-color-by-branch"]
    elif radial:
        node_type = "circle"
        edge_type = "cubic-radial"
        behaviors.extend(["drag-element", "hover-activate"])
        transforms = ["place-radial-labels"]
    elif fishbone:
        transforms = ["dac-assign-color-by-branch", "dac-arrange-edge-z-index"]

    node_style = {"labelFontFamily": "Gill Sans", "labelMaxWidth": 130}
    if radial:
        node_style.update({"size": 12, "labelFontSize": 14, "labelPlacement": "right", "labelBackground": True})

    return data, {
        "padding": 36,
        "layout": layouts.get(name, layouts["indented"]),
        "node": {
            "type": node_type,
            "style": node_style,
        },
        "edge": {
            "type": edge_type,
            "style": {"lineWidth": 3 if fishbone or name == "mindmap" else 2},
        },
        "behaviors": behaviors,
        "transforms": transforms,
        "animation": False,
    }


def basic():
    return dac.G6(
        data=cast(G6DataType, DATA),
        options={
            "layout": {"type": "circular"},
            "node": {"style": {"size": 44}},
            "edge": {"style": {"labelBackground": True}},
            "behaviors": ["drag-canvas", "zoom-canvas", "drag-element"],
        },
        style={"height": 400},
    )


def hierarchy():
    return dac.G6(
        data=cast(G6DataType, DATA),
        options={
            "layout": {"type": "antv-dagre", "rankdir": "LR"},
            "node": {"type": "rect", "style": {"size": [112, 40], "radius": 6}},
            "edge": {"type": "polyline", "style": {"endArrow": True, "labelBackground": True}},
        },
        style={"height": 400},
    )


def interaction():
    return dac.Flex(
        [
            dac.Button(
                "更新数据",
                id="g6-update",
                style={"maxWidth": 120, "position": "relative"},
            ),
            dac.G6(
                id="g6-events",
                data=cast(G6DataType, DATA),
                clear_on_unhover=True,
                options={
                    "layout": {"type": "circular"},
                    "edge": {"style": {"labelBackground": True}},
                    "behaviors": ["drag-canvas", "zoom-canvas", "drag-element", "click-select", "brush-select"],
                },
                style={"height": 400},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(id="g6-output", language="json", theme="system"),
                    }
                ]
            ),
        ],
        vertical=True,
        gap="middle",
    )


def scenarios():
    data, options = scene_case()
    return dac.Flex(
        [
            dac.RadioGroup(
                [dac.Radio(item["label"], value=item["value"]) for item in SCENE_OPTIONS],
                id="g6-scenario-control",
                value="fund-flow",
                style={"display": "flex", "flexWrap": "wrap", "gap": "12px 20px"},
            ),
            dac.G6(id="g6-scenario-graph", data=cast(G6DataType, data), options=options, style={"height": 560}),
        ],
        vertical=True,
        gap="middle",
    )


CALLBACK = """app.clientside_callback(
    "(clickData, selectedData) => JSON.stringify({clickData, selectedData}, null, 2)",
    Output("g6-output", "code"),
    Input("g6-events", "clickData"),
    Input("g6-events", "selectedData"),
)

@app.callback(
    Output("g6-events", "data"),
    Input("g6-update", "n_clicks"),
    State("usage-locale", "data"),
    prevent_initial_call=True,
)
def update_graph(n_clicks, locale):
    if n_clicks % 2 == 0:
        data = DATA
    else:
        visible = {node["id"] for node in DATA["nodes"][:8]}
        data = {
            "nodes": DATA["nodes"][:8],
            "edges": [edge for edge in DATA["edges"] if edge["source"] in visible and edge["target"] in visible],
        }
    return localize_g6_data(data, normalize_locale(locale))
"""

SCENARIO_CALLBACK = """
@app.callback(
    Output("g6-scenario-graph", "data"),
    Output("g6-scenario-graph", "options"),
    Input("g6-scenario-control", "value"),
)
def update_g6_scenario(value):
    return scene_case(value)
"""

DEMOS = (
    DemoSpec("g6-basic", "g6", "基础使用", "使用环形布局展示《红楼梦》人物关系，支持拖拽与缩放。", basic),
    DemoSpec("g6-hierarchy", "g6", "层次布局", "使用有向分层布局展示《红楼梦》人物关系。", hierarchy),
    DemoSpec(
        "g6-scenarios",
        "g6",
        "场景案例",
        "通过单选框在流程图、关系图与多种树图场景之间切换。",
        scenarios,
        python_callback=SCENARIO_CALLBACK,
        javascript=RADIAL_TREE_JS,
        source="dash",
        wide=True,
    ),
    DemoSpec(
        "g6-interaction",
        "g6",
        "图交互",
        "监听《红楼梦》人物节点的点击、框选结果，并通过 Dash 回调更新图数据。",
        interaction,
        python_callback=CALLBACK,
        python_preamble=(
            "from docs.src.utils.g6 import localize_g6_data\n"
            "from docs.src.utils.i18n import normalize_locale"
        ),
        source="dash",
    ),
)
