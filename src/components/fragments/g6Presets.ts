import { Rect as GRect, Text as GText } from "@antv/g";
import type { GlobalToken } from "antd";
import {
    Badge,
    BaseBehavior,
    BaseCombo,
    BaseNode,
    BaseTransform,
    CommonEvent,
    CubicHorizontal,
    ExtensionCategory,
    Graph,
    GraphEvent,
    HTML,
    HoverActivate,
    Label,
    NodeEvent,
    Polyline,
    Rect,
    idOf,
    iconfont,
    isCollapsed,
    positionOf,
    register,
    subStyleProps,
} from "@antv/g6";
import { ReactNode } from "@antv/g6-extension-react";
import { createElement } from "react";
import isEqual from "lodash/isEqual";
import DiagnosisNode from "./g6Diagnosis";

const COLORS = [
    "#1783FF",
    "#F08F56",
    "#D580FF",
    "#00C9C9",
    "#7863FF",
    "#DB9D0D",
    "#60C42D",
    "#FF80CA",
    "#2491B3",
    "#17C76F",
];
const STATUS_COLORS = { online: "#17BEBB", busy: "#E36397", offline: "#B7AD99" };
const GREY = "#CED4D9";
const FUND_COLORS = { B: "#1783FF", R: "#F46649", Y: "#DB9D0D", G: "#60C42D", DI: "#A7A7A7" };
const ROOT_ID = "visualization";
const INDENTED_COLORS = [
    "#5B8FF9",
    "#F6BD16",
    "#5AD8A6",
    "#945FB9",
    "#E86452",
    "#6DC8EC",
    "#FF99C3",
    "#1E9493",
    "#FF9845",
    "#5D7092",
];
const TREE_EVENT = { COLLAPSE_EXPAND: "dac-collapse-expand", ADD_CHILD: "dac-add-child" };
// G6's extension base classes intentionally expose narrower protected types than
// their runtime extension contract. Keep the official extension implementations
// type-checked internally while widening only the inheritance boundary.
const RectNode: any = Rect;
const Behavior: any = BaseBehavior;
const Combo: any = BaseCombo;
const Node: any = BaseNode;
const Transform: any = BaseTransform;
const HtmlNode: any = HTML;
const HoverBehavior: any = HoverActivate;
const PolylineEdge: any = Polyline;
const CubicHorizontalEdge: any = CubicHorizontal;
let registered = false;
let textShape: GText | undefined;

const measureText = (style: Record<string, unknown>) => {
    if (!textShape) textShape = new GText({ style: style as any });
    textShape.attr(style);
    return textShape.getBBox().width;
};

const mindmapWidth = (text: string, isRoot: boolean) =>
    measureText({ text, fontSize: isRoot ? 24 : 16, fontFamily: "Gill Sans" }) + (isRoot ? 40 : 30);

class FundFlowNode extends RectNode {
    get datum() {
        const node = this.context.model.getNodeLikeDatum(this.id);
        return node.name === undefined ? node.data || {} : node;
    }

    get childrenData() {
        return this.context.model.getChildrenData(this.id);
    }

    getKeyStyle(attributes: any) {
        return { ...super.getKeyStyle(attributes), fill: "#fff", lineWidth: 1, stroke: GREY };
    }

    getLabelStyle(attributes: any) {
        const [width, height] = this.getSize(attributes);
        return {
            x: -width / 2 + 8,
            y: -height / 2 + 16,
            text: this.datum.name,
            fontSize: 12,
            opacity: 0.85,
            fill: "#000",
            cursor: "pointer",
        };
    }

    render(attributes = this.parsedAttributes, container = this) {
        super.render(attributes, container);
        const [width, height] = this.getSize(attributes);
        this.upsert(
            "price",
            GText,
            { x: -width / 2 + 8, y: height / 2 - 8, text: this.datum.label, fontSize: 16, fill: "#000", opacity: 0.85 },
            container
        );
        const price = this.shapeMap.price;
        this.upsert(
            "currency",
            GText,
            {
                x: price.getLocalBounds().max[0] + 4,
                y: height / 2 - 8,
                text: this.datum.currency,
                fontSize: 12,
                fill: "#000",
                opacity: 0.75,
            },
            container
        );
        const color = FUND_COLORS[this.datum.status] || this.datum.color || FUND_COLORS.B;
        const percent = `${((Number(this.datum.variableValue) || 0) * 100).toFixed(2)}%`;
        this.upsert(
            "percent",
            GText,
            { x: width / 2 - 4, y: height / 2 - 8, text: percent, textAlign: "right", fontSize: 12, fill: color },
            container
        );
        const percentMinX = this.shapeMap.percent.getLocalBounds().min[0];
        this.upsert(
            "triangle",
            Label,
            {
                fill: color,
                x: this.datum.variableUp ? percentMinX - 18 : percentMinX,
                y: height / 2 - 16,
                fontFamily: "iconfont",
                fontSize: 16,
                text: "\ue62d",
                transform: this.datum.variableUp ? [] : [["rotate", 180]],
            },
            container
        );
        this.upsert(
            "variable",
            GText,
            {
                x: this.shapeMap.triangle.getLocalBounds().min[0] - 4,
                y: height / 2 - 8,
                text: this.datum.variableName,
                textAlign: "right",
                fontSize: 12,
                fill: "#000",
                opacity: 0.45,
            },
            container
        );
        const rate = Number(this.datum.rate);
        this.upsert(
            "process-bar",
            GRect,
            {
                x: -width / 2,
                y: height / 2 - 4,
                width,
                height: 4,
                radius: [0, 0, attributes.radius, attributes.radius],
                fill: `linear-gradient(to right, ${color} ${rate * 100}%, ${GREY} ${rate * 100}%)`,
            },
            container
        );
        if (this.childrenData.length) {
            const button = this.upsert(
                "collapse",
                Badge,
                {
                    x: width / 2,
                    y: 0,
                    text: attributes.collapsed ? "+" : "-",
                    textAlign: "center",
                    textBaseline: "middle",
                    fontSize: 16,
                    fill: GREY,
                    backgroundFill: "#fff",
                    backgroundStroke: GREY,
                    backgroundLineWidth: 1,
                    backgroundRadius: 0,
                    backgroundWidth: 16,
                    backgroundHeight: 16,
                    cursor: "pointer",
                },
                container
            );
            bindOnce(button, CommonEvent.CLICK, () => {
                if (this.attributes.collapsed) this.context.graph.expandElement(this.id);
                else this.context.graph.collapseElement(this.id);
            });
        } else {
            this.upsert("collapse", Badge, false, container);
        }
    }
}

class OrganizationNode extends RectNode {
    get datum() {
        return this.context.model.getNodeLikeDatum(this.id).data || {};
    }

    get level() {
        return this.datum.level || "detailed";
    }

    getKeyStyle(attributes: any) {
        return {
            ...super.getKeyStyle(attributes),
            fill: this.level === "overview" ? STATUS_COLORS[this.datum.status] : "#fff",
        };
    }

    getLabelStyle() {
        if (this.level === "overview") {
            return {
                text: this.datum.name,
                fill: "#fff",
                fontSize: 20,
                fontWeight: 600,
                textAlign: "center",
                transform: [["translate", 0, 0]],
            };
        }
        return {
            text: this.datum.name,
            fill: "#2078B4",
            fontSize: 14,
            fontWeight: 400,
            textAlign: "left",
            transform: [["translate", -65, -15]],
        };
    }

    render(attributes = this.parsedAttributes, container = this) {
        super.render(attributes, container);
        if (this.level === "overview") {
            this.upsert("position", Label, false, container);
            this.upsert("status", Badge, false, container);
            this.upsert("phone", Label, false, container);
            return;
        }
        this.upsert(
            "position",
            Label,
            {
                text: this.datum.position,
                fontSize: 8,
                fontWeight: 400,
                textTransform: "uppercase",
                fill: "#343f4a",
                textAlign: "left",
                transform: [["translate", -65, 0]],
            },
            container
        );
        this.upsert(
            "status",
            Badge,
            {
                text: this.datum.statusLabel ?? this.datum.status,
                fontSize: 8,
                textAlign: "left",
                transform: [["translate", 40, -16]],
                padding: [0, 4],
                fill: "#fff",
                backgroundFill: STATUS_COLORS[this.datum.status],
            },
            container
        );
        this.upsert(
            "phone",
            Label,
            {
                text: this.datum.phone,
                fontSize: 8,
                fontWeight: 300,
                textAlign: "left",
                transform: [["translate", -65, 20]],
            },
            container
        );
    }
}

class LevelOfDetail extends Behavior {
    prevLevel = "detailed";

    constructor(context: any, options: any) {
        super(context, options);
        this.bindEvents();
    }

    update(options: any) {
        this.unbindEvents();
        super.update(options);
        this.bindEvents();
    }

    updateZoomLevel = async (event: any) => {
        const scale = event.data?.scale;
        if (typeof scale !== "number" || scale <= 0) return;
        const level = scale <= 0.6 ? "overview" : "detailed";
        if (level === this.prevLevel) return;
        const { graph } = this.context;
        graph.updateNodeData((nodes: any[]) => nodes.map((node) => ({ ...node, data: { ...node.data, level } })));
        await graph.draw();
        this.prevLevel = level;
    };

    bindEvents() {
        this.context.graph.on(GraphEvent.AFTER_TRANSFORM, this.updateZoomLevel);
    }

    unbindEvents() {
        this.context.graph.off(GraphEvent.AFTER_TRANSFORM, this.updateZoomLevel);
    }

    destroy() {
        this.unbindEvents();
        super.destroy();
    }
}

class HoverElement extends HoverBehavior {
    getActiveIds(event: any) {
        const { model, graph } = this.context;
        const ids = [event.target.id];
        if (event.targetType === "edge") {
            const edge = model.getEdgeDatum(event.target.id);
            ids.push(edge.source, edge.target);
        } else if (event.targetType === "node") {
            ids.push(...model.getRelatedEdgesData(event.target.id).map(idOf));
        }
        graph.frontElement(ids);
        return ids;
    }
}

class SubGraphNode extends HtmlNode {
    previousData: unknown;
    previousTheme: unknown;
    graph?: Graph;

    connectedCallback() {
        super.connectedCallback();
        this.drawSubGraph();
    }

    render(attributes = this.parsedAttributes, container = this) {
        super.render(attributes, container);
        this.drawSubGraph();
    }

    drawSubGraph() {
        if (!this.isConnected) return;
        const data = this.context.graph.getElementData(this.id).data;
        const datum = data?.data ?? data?.graph;
        const inherited = {
            theme: this.context.graph.getTheme(),
            labelFill: this.attributes.labelFill,
            labelFontFamily: this.attributes.labelFontFamily,
        };
        if (!datum || (isEqual(this.previousData, datum) && isEqual(this.previousTheme, inherited))) return;
        this.previousData = datum;
        this.previousTheme = inherited;
        const [width, height] = this.getSize();
        const container = this.getDomElement();
        this.graph?.destroy();
        container.innerHTML = "";
        this.graph = new Graph({
            container,
            width,
            height,
            animation: false,
            theme: inherited.theme,
            data: datum,
            node: {
                style: {
                    labelText: (node: any) => node.data?.label ?? node.id,
                    labelFill: inherited.labelFill,
                    labelFontFamily: inherited.labelFontFamily,
                    iconFontFamily: "iconfont",
                    iconText: "\ue6e5",
                },
            },
            layout: { type: "force", linkDistance: 50 },
            behaviors: ["zoom-canvas", { type: "drag-canvas", enable: (event: any) => event.shiftKey === true }],
            autoFit: "view",
        });
        this.graph.render();
    }

    destroy() {
        this.graph?.destroy();
        super.destroy();
    }
}

class CardCombo extends Combo {
    getKeyStyle(attributes: any) {
        const [width, height] = this.getKeySize(attributes);
        return { ...super.getKeyStyle(attributes), width, height, x: -width / 2, y: -height / 2 };
    }

    drawKeyShape(attributes: any, container: any) {
        const outer = this.upsert("key", "rect", this.getKeyStyle(attributes), container);
        if (!outer || !attributes.collapsed) {
            this.removeCardShape();
            return outer;
        }
        const [width, height] = this.getCollapsedKeySize(attributes);
        const data = this.context.graph.getComboData(this.id).data;
        const items = data?.data ?? data?.items ?? [];
        const baseX = -width / 2;
        const baseY = -height / 2;
        this.upsert(
            "card-title",
            "text",
            {
                x: baseX,
                y: baseY,
                text: `${attributes.groupLabel ?? "Group"}: ${this.id}`,
                textAlign: "left",
                textBaseline: "top",
                fontSize: 16,
                fontWeight: "bold",
                fill: attributes.labelFill,
                fontFamily: attributes.labelFontFamily,
            },
            container
        );
        const gap = 10;
        const separation = (width + gap) / Math.max(items.length, 1);
        items.forEach((item: any, index: number) => {
            this.upsert(
                `card-item-name-${index}`,
                "text",
                {
                    x: baseX + index * separation,
                    y: baseY + 40,
                    text: item.name,
                    textAlign: "left",
                    textBaseline: "top",
                    fontSize: 12,
                    fill: attributes.labelFill,
                    fontFamily: attributes.labelFontFamily,
                },
                container
            );
            this.upsert(
                `card-item-value-${index}`,
                "text",
                {
                    x: baseX + index * separation,
                    y: baseY + 60,
                    text: `${item.value}%`,
                    fill: attributes.labelFill,
                    fontFamily: attributes.labelFontFamily,
                    textAlign: "left",
                    textBaseline: "top",
                    fontSize: 24,
                },
                container
            );
        });
        return outer;
    }

    removeCardShape() {
        Object.entries(this.shapeMap).forEach(([key, shape]: [string, any]) => {
            if (key.startsWith("card-")) {
                delete this.shapeMap[key];
                shape.destroy();
            }
        });
    }
}

class SnakePolyline extends PolylineEdge {
    getPoints(attributes: any) {
        const [sourcePoint, targetPoint] = this.getEndpoints(attributes, false);
        if (sourcePoint[1] === targetPoint[1]) return [sourcePoint, targetPoint];
        const previousId = this.context.model
            .getRelatedEdgesData(this.sourceNode.id)
            .find((edge: any) => edge.target === this.sourceNode.id)?.source;
        if (!previousId) return [sourcePoint, targetPoint];
        const previousPoint = positionOf(this.context.model.getNodeLikeDatum(previousId));
        const offset = -(previousPoint[0] - sourcePoint[0]) / 4;
        return [
            sourcePoint,
            [sourcePoint[0] + offset, sourcePoint[1]],
            [targetPoint[0] + offset, targetPoint[1]],
            targetPoint,
        ];
    }
}

class IndentedNode extends Node {
    constructor(options: any) {
        options.style = {
            ...options.style,
            ports: [
                { key: "in", placement: "right-bottom" },
                { key: "out", placement: "left-bottom" },
            ],
        };
        super(options);
    }
    get childrenData() {
        return this.context.model.getChildrenData(this.id);
    }

    getKeyStyle(attributes: any) {
        const [width, height] = this.getSize(attributes);
        return { ...super.getKeyStyle(attributes), width, height, fill: "transparent" };
    }

    drawKeyShape(attributes: any, container: any) {
        return this.upsert("key", "rect", this.getKeyStyle(attributes), container);
    }

    getLabelStyle(attributes: any) {
        if (attributes.label === false || !attributes.labelText) return false;
        return subStyleProps(this.getGraphicStyle(attributes), "label");
    }

    render(attributes = this.parsedAttributes, container = this) {
        super.render(attributes, container);
        const [, height] = this.getSize(attributes);
        this.upsert(
            "icon-area",
            GRect,
            { fill: "transparent", height: 30, width: 12, x: -6, y: height, zIndex: -1 },
            container
        );
        if (!attributes.collapsed) this.upsert("count", Badge, false, container);
        if (attributes.collapsed || !this.childrenData.length) this.upsert("collapse", Badge, false, container);
        if (attributes.collapsed) this.upsert("add", Badge, false, container);
        if (attributes.collapsed) {
            const count = this.upsert(
                "count",
                Badge,
                {
                    backgroundFill: attributes.color,
                    cursor: "pointer",
                    fill: "#fff",
                    fontSize: 8,
                    padding: [0, 10],
                    text: `${this.childrenData.length}`,
                    textAlign: "center",
                    y: height + 8,
                },
                container
            );
            bindOnce(count, CommonEvent.CLICK, (event: Event) => {
                event.stopPropagation();
                this.context.graph.emit(TREE_EVENT.COLLAPSE_EXPAND, { id: this.id, collapsed: false });
            });
        } else if (this.childrenData.length) {
            const collapse = this.upsert(
                "collapse",
                Badge,
                {
                    backgroundFill: attributes.color,
                    backgroundHeight: 12,
                    backgroundWidth: 12,
                    cursor: "pointer",
                    fill: "#fff",
                    visibility: attributes.showIcon ? "visible" : "hidden",
                    fontFamily: "iconfont",
                    fontSize: 8,
                    text: "\ue6e4",
                    textAlign: "center",
                    x: -1,
                    y: height + 8,
                },
                container
            );
            bindOnce(collapse, CommonEvent.CLICK, (event: Event) => {
                event.stopPropagation();
                this.context.graph.emit(TREE_EVENT.COLLAPSE_EXPAND, { id: this.id, collapsed: true });
            });
        }
        if (!attributes.collapsed) {
            const add = this.upsert(
                "add",
                Badge,
                {
                    visibility: attributes.showIcon ? "visible" : "hidden",
                    backgroundFill: "#fff",
                    backgroundHeight: 12,
                    backgroundWidth: 12,
                    backgroundLineWidth: 1,
                    backgroundStroke: "#ddd",
                    cursor: "pointer",
                    fill: "#ddd",
                    fontFamily: "iconfont",
                    text: "\ue664",
                    textAlign: "center",
                    x: -1,
                    y: height + (this.childrenData.length ? 22 : 8),
                },
                container
            );
            bindOnce(add, CommonEvent.CLICK, (event: Event) => {
                event.stopPropagation();
                this.context.graph.emit(TREE_EVENT.ADD_CHILD, { id: this.id });
            });
        }
    }
}

class IndentedEdge extends PolylineEdge {
    getControlPoints(attributes: any) {
        const [sourcePoint, targetPoint] = this.getEndpoints(attributes, false);
        return [[sourcePoint[0], targetPoint[1]]];
    }
}

class CollapseExpandTree extends Behavior {
    status = "idle";

    constructor(context: any, options: any) {
        super(context, options);
        this.bindEvents();
    }

    onCollapseExpand = async (event: any) => {
        if (this.status !== "idle") return;
        this.status = "busy";
        try {
            if (this.options.focusNewNode) await this.context.graph.frontElement(event.id);
            if (event.collapsed) await this.context.graph.collapseElement(event.id);
            else await this.context.graph.expandElement(event.id);
        } finally {
            this.status = "idle";
        }
    };

    showIcon = (event: any) => this.setIcon(event, true);
    hideIcon = (event: any) => this.setIcon(event, false);
    setIcon(event: any, showIcon: boolean) {
        if (this.status !== "idle") return;
        this.context.graph.updateNodeData([{ id: event.target.id, style: { showIcon } }]);
        this.context.element.draw({ animation: false, silence: true });
    }
    addChild = async (event: any) => {
        if (this.status !== "idle") return;
        this.status = "busy";
        try {
            const { graph } = this.context;
            const datum = this.options.onCreateChild?.(event.id) ?? {
                id: crypto.randomUUID(),
                style: {
                    labelText:
                        this.options.newNodeLabel ??
                        (this.options.focusNewNode ? `New Node in ${new Date().toLocaleString()}` : "new node"),
                },
            };
            const parent = graph.getNodeData(event.id);
            datum.depth ??= (parent.depth ?? graph.getAncestorsData(event.id, "tree").length) + 1;
            graph.addNodeData([datum]);
            graph.addEdgeData([{ source: event.id, target: datum.id }]);
            graph.updateNodeData([
                {
                    id: event.id,
                    children: [...(parent.children || []), datum.id],
                    style: { collapsed: false, ...(this.options.focusNewNode ? { showIcon: false } : {}) },
                },
            ]);
            await graph.render();
            if (this.options.focusNewNode) await graph.focusElement(datum.id);
        } finally {
            this.status = "idle";
        }
    };

    bindEvents() {
        this.context.graph.on(NodeEvent.POINTER_ENTER, this.showIcon);
        this.context.graph.on(NodeEvent.POINTER_LEAVE, this.hideIcon);
        this.context.graph.on(TREE_EVENT.ADD_CHILD, this.addChild);
        this.context.graph.on(TREE_EVENT.COLLAPSE_EXPAND, this.onCollapseExpand);
    }

    unbindEvents() {
        this.context.graph.off(NodeEvent.POINTER_ENTER, this.showIcon);
        this.context.graph.off(NodeEvent.POINTER_LEAVE, this.hideIcon);
        this.context.graph.off(TREE_EVENT.ADD_CHILD, this.addChild);
        this.context.graph.off(TREE_EVENT.COLLAPSE_EXPAND, this.onCollapseExpand);
    }

    update(options: any) {
        this.unbindEvents();
        super.update(options);
        this.bindEvents();
    }

    destroy() {
        this.unbindEvents();
        super.destroy();
    }
}

class DragBranch extends Behavior {
    child: any;
    parent: any;
    shadow?: GRect;
    constructor(context: any, options: any) {
        super(context, options);
        this.bindEvents();
    }
    onDragStart = (event: any) => {
        this.clear();
        const { graph } = this.context;
        const enabled = this.options.enable ?? (() => !!graph.getParentData(event.target.id, "tree"));
        if (this.destroyed || !(typeof enabled === "function" ? enabled(event) : enabled)) return;
        this.child = event.target;
        this.shadow = new GRect({
            style: {
                pointerEvents: "none",
                fill: "#F3F9FF",
                fillOpacity: 0.5,
                stroke: "#1890FF",
                strokeOpacity: 0.9,
                lineDash: [5, 5],
                ...subStyleProps(this.options, "shadow"),
                ...event.target.getShape("label").getBBox(),
            },
        });
        this.context.canvas.appendChild(this.shadow);
    };
    onDrag = (event: any) => {
        const zoom = this.context.graph.getZoom();
        this.shadow?.translate(event.dx / zoom, event.dy / zoom);
    };
    onDragEnter = (event: any) => {
        if (!this.child || event.target.id === this.child.id) return;
        this.parent = event.target;
        if (this.context.graph.getParentData(this.parent.id, "tree")) {
            this.context.graph.updateNodeData([{ id: this.parent.id, states: ["selected"] }]);
            this.context.element.draw({ animation: false, silence: true });
        }
    };
    onDragLeave = (event: any) => {
        if (!this.child) return;
        this.parent = undefined;
        this.context.graph.updateNodeData([{ id: event.target.id, states: [] }]);
        this.context.element.draw({ animation: false, silence: true });
    };
    onDragEnd = async () => {
        const childId = this.child?.id;
        const parentId = this.parent?.id;
        this.clear();
        if (!childId || !parentId || childId === parentId) return;
        const { graph } = this.context;
        const original = graph.getParentData(childId, "tree");
        if (
            !original ||
            original.id === parentId ||
            graph.getAncestorsData(parentId, "tree").some((node: any) => node.id === childId)
        )
            return;
        graph.removeEdgeData(
            graph
                .getEdgeData()
                .filter((edge: any) => edge.target === childId)
                .map(idOf)
        );
        graph.updateNodeData([
            { id: original.id, children: original.children?.filter((id: string) => id !== childId) },
        ]);
        const parent = graph.getNodeData(parentId);
        graph.updateNodeData([{ id: parentId, children: [...(parent.children || []), childId] }]);
        graph.addEdgeData([{ source: parentId, target: childId }]);
        await graph.render();
    };
    clear() {
        this.shadow?.destroy();
        this.shadow = undefined;
        this.child = this.parent = undefined;
    }
    bindEvents() {
        const graph = this.context.graph;
        graph.on(NodeEvent.DRAG_START, this.onDragStart);
        graph.on(NodeEvent.DRAG, this.onDrag);
        graph.on(NodeEvent.DRAG_END, this.onDragEnd);
        graph.on(NodeEvent.DRAG_ENTER, this.onDragEnter);
        graph.on(NodeEvent.DRAG_LEAVE, this.onDragLeave);
    }
    unbindEvents() {
        const graph = this.context.graph;
        graph.off(NodeEvent.DRAG_START, this.onDragStart);
        graph.off(NodeEvent.DRAG, this.onDrag);
        graph.off(NodeEvent.DRAG_END, this.onDragEnd);
        graph.off(NodeEvent.DRAG_ENTER, this.onDragEnter);
        graph.off(NodeEvent.DRAG_LEAVE, this.onDragLeave);
    }
    update(options: any) {
        this.unbindEvents();
        super.update(options);
        this.bindEvents();
    }
    destroy() {
        this.unbindEvents();
        this.clear();
        super.destroy();
    }
}

class MindmapNode extends Node {
    get datum() {
        return this.context.model.getNodeLikeDatum(this.id);
    }

    get childrenData() {
        return this.context.model.getChildrenData(this.id);
    }

    getKeyStyle(attributes: any) {
        const [width, height] = this.getSize(attributes);
        return {
            ...super.getKeyStyle(attributes),
            width,
            height,
        };
    }

    drawKeyShape(attributes: any, container: any) {
        return this.upsert("key", GRect, this.getKeyStyle(attributes), container);
    }

    render(attributes = this.parsedAttributes, container = this) {
        super.render(attributes, container);
        const [width, height] = this.getSize(attributes);
        const direction = attributes.direction;
        const x = direction === "left" ? -6 : width + 6;
        const showCollapse = !attributes.collapsed && attributes.showIcon && this.childrenData.length > 0;
        if (!attributes.collapsed || !this.childrenData.length) this.upsert("count", Badge, false, container);
        if (!showCollapse) this.upsert("collapse", Badge, false, container);
        if (attributes.collapsed && this.childrenData.length) {
            const count = this.upsert(
                "count",
                Badge,
                {
                    backgroundFill: attributes.color,
                    backgroundHeight: 12,
                    backgroundWidth: 12,
                    cursor: "pointer",
                    fill: "#fff",
                    fontSize: 8,
                    text: `${this.context.model.getDescendantsData(this.id).length}`,
                    textAlign: "center",
                    x,
                    y: height,
                },
                container
            );
            bindOnce(count, CommonEvent.CLICK, (event: Event) => {
                event.stopPropagation();
                this.context.graph.emit(TREE_EVENT.COLLAPSE_EXPAND, { id: this.id, collapsed: false });
            });
        } else if (showCollapse) {
            const collapse = this.upsert(
                "collapse",
                Badge,
                {
                    backgroundFill: attributes.color,
                    backgroundHeight: 12,
                    backgroundWidth: 12,
                    cursor: "pointer",
                    fill: "#fff",
                    fontFamily: "iconfont",
                    fontSize: 8,
                    text: "\ue6e4",
                    transform: direction === "left" ? [["rotate", 90]] : [["rotate", -90]],
                    textAlign: "center",
                    x,
                    y: height,
                },
                container
            );
            bindOnce(collapse, CommonEvent.CLICK, (event: Event) => {
                event.stopPropagation();
                this.context.graph.emit(TREE_EVENT.COLLAPSE_EXPAND, { id: this.id, collapsed: true });
            });
        }
        const showAdd = !attributes.collapsed && attributes.showIcon;
        const isRoot = !this.context.graph.getParentData(this.id, "tree");
        const offsetX = showCollapse ? 24 : 12;
        const barOffset = showCollapse ? 12 : 0;
        const color = attributes.color || "#1783FF";
        this.upsert(
            "add-bar",
            GRect,
            showAdd
                ? {
                      cursor: "pointer",
                      fill:
                          direction === "left"
                              ? `linear-gradient(180deg, #fff 20%, ${color})`
                              : `linear-gradient(0deg, #fff 20%, ${color})`,
                      height: 2,
                      width: 6,
                      x: isRoot ? width : direction === "left" ? -barOffset - 6 : width + barOffset,
                      y: isRoot ? height / 2 - 1 : height - 1,
                      zIndex: -1,
                  }
                : false,
            container
        );
        const add = this.upsert(
            "add",
            Badge,
            showAdd
                ? {
                      backgroundFill: "#fff",
                      backgroundHeight: 12,
                      backgroundWidth: 12,
                      backgroundLineWidth: 1,
                      backgroundStroke: "#ddd",
                      cursor: "pointer",
                      fill: "#ddd",
                      fontFamily: "iconfont",
                      fontSize: 8,
                      text: "\ue664",
                      textAlign: "center",
                      x: isRoot ? width + 12 : direction === "left" ? -offsetX : width + offsetX,
                      y: isRoot ? height / 2 : height,
                  }
                : false,
            container
        );
        bindOnce(add, CommonEvent.CLICK, (event: Event) => {
            event.stopPropagation();
            this.context.graph.emit(TREE_EVENT.ADD_CHILD, { id: this.id, direction: this.attributes.direction });
        });
    }
}

class MindmapEdge extends CubicHorizontalEdge {
    getKeyPath(attributes: any) {
        const path = super.getKeyPath(attributes);
        const width = this.targetNode.getSize()[0];
        const [, targetPoint] = this.getEndpoints(attributes);
        const sign = this.sourceNode.getCenter()[0] < this.targetNode.getCenter()[0] ? 1 : -1;
        return [...path, ["L", targetPoint[0] + width * sign, targetPoint[1]]];
    }
}

class AssignColorByBranch extends Transform {
    beforeDraw(input: any) {
        const nodes = this.context.model.getNodeData();
        const colors = this.options.colors?.length ? this.options.colors : COLORS;
        let colorIndex = 0;
        const visit = (nodeId: string, color?: string) => {
            const node = nodes.find((datum: any) => datum.id === nodeId);
            if (!node) return;
            node.style ||= {};
            node.style.color = color || colors[colorIndex++ % colors.length];
            node.children?.forEach((childId: string) => visit(childId, node.style.color));
        };
        nodes.filter((node: any) => node.depth === 1).forEach((node: any) => visit(node.id));
        return input;
    }
}

class ArrangeEdgeZIndex extends Transform {
    beforeDraw(input: any) {
        const { nodes, edges } = this.context.model.getData();
        const firstLevel = nodes.filter((node: any) => node.depth === 1);
        const ids = firstLevel.map((node: any) => node.id);
        edges.forEach((edge: any) => {
            if (ids.includes(edge.target)) {
                edge.style ||= {};
                edge.style.zIndex = firstLevel.length - firstLevel.findIndex((node: any) => node.id === edge.target);
            }
        });
        return input;
    }
}

function bindOnce(target: any, type: string, listener: (event: any) => void) {
    if (target && !Reflect.has(target, "__dacBind")) {
        Reflect.set(target, "__dacBind", true);
        target.addEventListener(type, listener);
    }
}

export function registerG6PresetExtensions() {
    if (registered) return;
    registered = true;
    register(ExtensionCategory.NODE, "dac-fund-flow", FundFlowNode as any);
    register(ExtensionCategory.NODE, "dac-organization", OrganizationNode as any);
    register(ExtensionCategory.NODE, "dac-diagnosis", ReactNode);
    register(ExtensionCategory.NODE, "dac-subgraph", SubGraphNode as any);
    register(ExtensionCategory.NODE, "dac-indented", IndentedNode as any);
    register(ExtensionCategory.NODE, "dac-mindmap", MindmapNode as any);
    register(ExtensionCategory.NODE, "dac-decision-fishbone", Rect);
    register(ExtensionCategory.NODE, "dac-cause-fishbone", Rect);
    register(ExtensionCategory.EDGE, "dac-snake", SnakePolyline as any);
    register(ExtensionCategory.EDGE, "dac-indented", IndentedEdge as any);
    register(ExtensionCategory.EDGE, "dac-mindmap", MindmapEdge as any);
    register(ExtensionCategory.COMBO, "dac-card", CardCombo as any);
    register(ExtensionCategory.BEHAVIOR, "dac-level-of-detail", LevelOfDetail as any);
    register(ExtensionCategory.BEHAVIOR, "dac-hover-element", HoverElement as any);
    register(ExtensionCategory.BEHAVIOR, "dac-collapse-expand-tree", CollapseExpandTree as any);
    register(ExtensionCategory.BEHAVIOR, "dac-drag-branch", DragBranch as any);
    register(ExtensionCategory.TRANSFORM, "dac-assign-color-by-branch", AssignColorByBranch as any);
    register(ExtensionCategory.TRANSFORM, "dac-arrange-edge-z-index", ArrangeEdgeZIndex as any);
}

export function applyG6PresetOptions(options: any, graph: Graph, locale: string, token: GlobalToken) {
    const type = options.node?.type;
    if (type === "dac-decision-fishbone" || type === "dac-cause-fishbone") {
        const cause = type === "dac-cause-fishbone";
        return {
            ...options,
            ...(cause ? { layout: { getRibSep: (node: any) => (node.depth === 0 ? 0 : -50), ...options.layout } } : {}),
            node: {
                ...options.node,
                style: (node: any) => {
                    const depth = node.depth ?? graph.getAncestorsData(node.id, "tree").length;
                    const text = node.data?.label ?? node.id;
                    const size =
                        depth === 0
                            ? [
                                  measureText({
                                      text,
                                      fontSize: 24,
                                      fontWeight: "bold",
                                      fontFamily: "system-ui, sans-serif",
                                  }) + 80,
                                  cause ? 90 : 70,
                              ]
                            : depth === 1
                              ? [
                                    measureText({
                                        text,
                                        fontSize: 18,
                                        fontWeight: "normal",
                                        fontFamily: "system-ui, sans-serif",
                                    }) + 50,
                                    42,
                                ]
                              : [2, 30];
                    return {
                        radius: 8,
                        size,
                        labelText: text,
                        labelPlacement: cause ? "left" : "right",
                        labelFontFamily: "Gill Sans",
                        ...(depth === 0
                            ? {
                                  fill: token.colorFillSecondary,
                                  labelFill: token.colorText,
                                  labelFontWeight: "bold",
                                  labelFontSize: 24,
                                  labelOffsetY: cause ? 3 : 4,
                                  labelPlacement: "center",
                                  labelLineHeight: cause ? 32 : 24,
                              }
                            : depth === 1
                              ? {
                                    labelFontSize: 18,
                                    labelFill: cause ? token.colorText : "#fff",
                                    labelFillOpacity: 0.9,
                                    labelOffsetY: 5,
                                    labelPlacement: "center",
                                    fill: node.style?.color,
                                    ...(cause
                                        ? {
                                              labelFontWeight: 600,
                                              fillOpacity: 0.6,
                                              lineWidth: 2,
                                              stroke: token.colorTextSecondary,
                                          }
                                        : {}),
                                }
                              : { fill: "transparent", labelFontSize: 16, labelFill: token.colorText }),
                        ...(typeof options.node.style === "function" ? options.node.style(node) : options.node.style),
                    };
                },
            },
            edge: {
                ...options.edge,
                style: {
                    lineWidth: 3,
                    stroke: cause
                        ? token.colorTextSecondary
                        : (edge: any) => graph.getNodeData(edge.target).style?.color || "#99ADD1",
                    ...options.edge?.style,
                },
            },
        };
    }
    if (options.edge?.type === "dac-snake") {
        return {
            ...options,
            node: {
                ...options.node,
                style: {
                    fill: (node: any) => (node.data?.time ? "#1783ff" : "#d9d9d9"),
                    stroke: (node: any) => (node.data?.time ? "lightblue" : ""),
                    ...options.node?.style,
                },
            },
            edge: {
                ...options.edge,
                style: {
                    stroke: (edge: any) => (edge.data?.done ? "#1783ff" : "#d9d9d9"),
                    ...options.edge.style,
                },
            },
        };
    }
    if (type === "dac-subgraph") {
        return {
            ...options,
            combo: {
                ...options.combo,
                style: { groupLabel: locale.startsWith("zh") ? "分组" : "Group", ...options.combo?.style },
            },
            node: {
                ...options.node,
                style: {
                    size: (node: any) =>
                        node.data?.type === "card"
                            ? [200, node.data.status === "expanded" ? 100 * node.data.children.length : 100]
                            : [200, 200],
                    ...options.node.style,
                },
            },
            behaviors: options.behaviors?.map((behavior: any) => {
                const item = typeof behavior === "string" ? { type: behavior } : behavior;
                return item.type === "drag-element"
                    ? { enable: (event: any) => event.shiftKey !== true, ...item }
                    : behavior;
            }),
            plugins: options.plugins?.map((plugin: any) => {
                if (plugin.type !== "contextmenu") return plugin;
                return {
                    getItems: (event: any) => {
                        if (!["node", "combo"].includes(event.targetType)) return [];
                        const expand = event.targetType === "combo" && isCollapsed(graph.getComboData(event.target.id));
                        return [
                            {
                                name: locale.startsWith("zh")
                                    ? expand
                                        ? "展开"
                                        : "收起"
                                    : expand
                                      ? "Expand"
                                      : "Collapse",
                                value: expand ? "expanded" : "collapsed",
                            },
                        ];
                    },
                    onClick: (value: string, _target: unknown, current: any) => {
                        const id = current.id;
                        if (graph.getElementType(id) === "node") {
                            const parent = graph.getParentData(id, "combo");
                            if (parent) return graph.collapseElement(parent.id, false);
                        }
                        return value === "expanded" ? graph.expandElement(id, false) : graph.collapseElement(id, false);
                    },
                    ...plugin,
                };
            }),
        };
    }
    if (type === "dac-diagnosis") {
        return {
            ...options,
            node: {
                ...options.node,
                style: (data: any) => ({
                    component: createElement(DiagnosisNode, { data }),
                    ...(typeof options.node.style === "function" ? options.node.style(data) : options.node.style),
                }),
            },
        };
    }
    if (type === "dac-mindmap") {
        const isRoot = (node: any) => !graph.getParentData(node.id, "tree");
        const text = (node: any) => node.style?.labelText || node.data?.label || node.id;
        return {
            ...options,
            node: {
                ...options.node,
                style: (node: any) => {
                    const parent = graph.getParentData(node.id, "tree");
                    const root = !parent;
                    const direction = !parent
                        ? "center"
                        : positionOf(parent)[0] > positionOf(node)[0]
                          ? "left"
                          : "right";
                    return {
                        direction,
                        labelText: text(node),
                        size: [mindmapWidth(text(node), root), root ? 48 : 32],
                        labelFontFamily: "Gill Sans",
                        labelPlacement: "center",
                        labelBackground: true,
                        labelBackgroundFill: "transparent",
                        labelPadding: direction === "left" ? [2, 0, 10, 40] : [2, 40, 10, 0],
                        ...(root
                            ? {
                                  fill: token.colorFillSecondary,
                                  labelFill: token.colorText,
                                  labelFontSize: 24,
                                  labelFontWeight: 600,
                                  labelOffsetY: 8,
                                  ports: [{ placement: "right" }, { placement: "left" }],
                                  radius: 8,
                              }
                            : {
                                  fill: "transparent",
                                  labelFontSize: 16,
                                  ports: [{ placement: "right-bottom" }, { placement: "left-bottom" }],
                              }),
                        ...(typeof options.node.style === "function" ? options.node.style(node) : options.node.style),
                    };
                },
            },
            edge: {
                ...options.edge,
                style: {
                    lineWidth: 3,
                    stroke: (edge: any) => graph.getNodeData(edge.target).style?.color || "#99ADD1",
                    ...options.edge?.style,
                },
            },
            behaviors: options.behaviors?.map((behavior: any) =>
                behavior === "dac-collapse-expand-tree" ? { type: behavior, focusNewNode: true } : behavior
            ),
            layout: {
                ...options.layout,
                getWidth: (node: any) => mindmapWidth(text(node), isRoot(node)),
                getHeight: () => 30,
                getVGap: () => 6,
                getHGap: () => 60,
                animation: false,
            },
        };
    }
    if (type === "dac-indented") {
        const isRoot = (datum: any) => !graph.getParentData(datum.id, "tree");
        return {
            ...options,
            node: {
                ...options.node,
                style: {
                    size: (datum: any) => [
                        measureText({ text: datum.style?.labelText || datum.data?.label || datum.id, fontSize: 12 }) +
                            6,
                        20,
                    ],
                    labelFontSize: 12,
                    labelBackground: isRoot,
                    labelBackgroundRadius: 0,
                    labelBackgroundFill: "#576286",
                    labelFill: (datum: any) => (isRoot(datum) ? "#fff" : token.colorText),
                    labelText: (datum: any) => datum.style?.labelText || datum.data?.label || datum.id,
                    labelTextAlign: (datum: any) => (isRoot(datum) ? "center" : "left"),
                    labelTextBaseline: "top",
                    color: (datum: any) =>
                        INDENTED_COLORS[
                            (graph.getAncestorsData(datum.id, "tree").length - 1) % INDENTED_COLORS.length
                        ] || "#576286",
                    ...options.node?.style,
                },
                state: {
                    selected: {
                        lineWidth: 0,
                        labelFill: "#40A8FF",
                        labelBackground: true,
                        labelFontWeight: "normal",
                        labelBackgroundFill: "#e8f7ff",
                        labelBackgroundRadius: 10,
                    },
                    ...options.node?.state,
                },
            },
            edge: {
                ...options.edge,
                style: {
                    radius: 16,
                    lineWidth: 2,
                    sourcePort: "out",
                    targetPort: "in",
                    stroke: (datum: any) =>
                        INDENTED_COLORS[graph.getAncestorsData(datum.source, "tree").length % INDENTED_COLORS.length],
                    ...options.edge?.style,
                },
            },
            behaviors: options.behaviors?.map((behavior: any) =>
                behavior === "click-select"
                    ? {
                          type: "click-select",
                          enable: (event: any) =>
                              event.targetType === "node" && !!graph.getParentData(event.target.id, "tree"),
                      }
                    : behavior
            ),
            layout: {
                ...options.layout,
                getHeight: () => 20,
                getVGap: () => 10,
            },
        };
    }
    if (type === "dac-fund-flow" && options.layout?.type === "indented") {
        return {
            ...options,
            layout: {
                getHeight: () => 60,
                ...options.layout,
            },
        };
    }
    return options;
}

let iconFontReady: Promise<unknown> | undefined;

export function prepareG6Preset(options: any) {
    if (!["dac-fund-flow", "dac-subgraph", "dac-indented", "dac-mindmap"].includes(options.node?.type))
        return Promise.resolve();
    if (!iconFontReady) {
        iconFontReady = new Promise<void>((resolve, reject) => {
            const link = document.createElement("link");
            link.rel = "stylesheet";
            const fontUrl = new URL(iconfont.css, window.location.href);
            fontUrl.protocol = "https:";
            link.href = fontUrl.href;
            link.onload = () => resolve();
            link.onerror = () => reject(new Error("Unable to load the G6 icon font stylesheet."));
            document.head.appendChild(link);
        }).then(() => document.fonts.load("16px iconfont", "\ue62d\ue6e5\ue6e4\ue664"));
    }
    return iconFontReady;
}
