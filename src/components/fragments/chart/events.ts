import { ChartEvent, PLOT_CLASS_NAME } from "@antv/g2";
import type { ChartEventDetail, ChartProps } from "props/extensions/Chart";
import { sanitizeForDash } from "utils/antd";
import type { useDashEventPublisher } from "utils/dashEvents";
import { isRecord } from "./options";
import type { AntVChartInstance } from "./runtime";

const DEFAULT_MAX_EVENT_ITEMS = 500;
const SELECTION_EVENTS = [
    "element:select",
    "element:unselect",
    "brush:end",
    "brush:remove",
    "brush:filter",
    "brushAxis:highlight",
    "brushAxis:remove",
];

const finiteCoordinate = (...values: unknown[]) =>
    values.find((value) => typeof value === "number" && Number.isFinite(value)) as number | undefined;

const normalizeEventDetail = (event: unknown): ChartEventDetail => {
    const source = event && typeof event === "object" ? (event as Record<string, any>) : {}; // eslint-disable-line @typescript-eslint/no-explicit-any
    const eventData = source.data && typeof source.data === "object" ? source.data : undefined;
    const client = source.client && typeof source.client === "object" ? source.client : undefined;
    const pointX = finiteCoordinate(client?.x, source.offsetX, source.x);
    const pointY = finiteCoordinate(client?.y, source.offsetY, source.y);
    const datum = sanitizeForDash(eventData && "data" in eventData ? eventData.data : eventData);
    const selection = sanitizeForDash(eventData?.selection);
    const data = Array.isArray(datum) ? datum : undefined;

    return {
        ...(datum === undefined || Array.isArray(datum) ? {} : { datum }),
        ...(data === undefined ? {} : { data }),
        ...(selection === undefined ? {} : { selection }),
        ...(pointX === undefined || pointY === undefined ? {} : { pointer: { x: pointX, y: pointY } }),
    };
};

const eventDataItems = (detail: ChartEventDetail) => detail.data ?? (detail.datum === undefined ? [] : [detail.datum]);

export type ChartCallbacks = Pick<ReturnType<typeof useDashEventPublisher>, "emit" | "emitLazy" | "getOptions"> & {
    onSelection: (value: ChartProps["selectionState"]) => void;
};

export class ChartEvents {
    private readonly selectedElements = new Map<unknown, unknown>();
    private lastSelection: ChartProps["selectionState"] = undefined;
    private hasSelection = false;
    private lastViewState: { width: number; height: number; autoFit: boolean } | null = null;
    private readonly listeners = new Map<string, (event: unknown) => void>();
    private destroyed = false;

    constructor(
        private readonly chart: AntVChartInstance,
        private readonly callbacks: ChartCallbacks,
        private readonly getSpec: () => Record<string, unknown> | null
    ) {
        for (const name of ["element:click", "plot:click", "element:pointerover", "element:pointerout"]) {
            this.listen(name, (event) => {
                if (name === "plot:click") {
                    const target = isRecord(event) ? event.target : undefined;
                    if (!isRecord(target) || target.className !== PLOT_CLASS_NAME) return;
                }
                callbacks.emitLazy(name, "pointer", () => normalizeEventDetail(event));
            });
        }
        for (const name of SELECTION_EVENTS) {
            this.listen(name, (event) => this.handleSelection(name, event));
        }
        this.listen(ChartEvent.AFTER_CHANGE_SIZE, () => {
            callbacks.emitLazy("afterchangesize", "viewport", () => {
                if (this.destroyed) return undefined;
                const bounds = chart.getContext().canvas?.getConfig();
                if (!bounds?.width || !bounds.height) return undefined;
                const { width, height } = bounds;
                const autoFit = getSpec()?.autoFit === true;
                const previous = this.lastViewState;
                if (previous?.autoFit === autoFit && previous.width === width && previous.height === height) {
                    return undefined;
                }
                this.lastViewState = { width, height, autoFit };
                return { width, height, autoFit, timestamp: Date.now() };
            });
        });
    }

    syncSelection(value: ChartProps["selectionState"]) {
        if (this.lastSelection === value) return;
        this.lastSelection = value;
        this.hasSelection = value != null;
    }

    clearSelection() {
        this.selectedElements.clear();
        if (!this.hasSelection) return;
        this.hasSelection = false;
        this.callbacks.onSelection(null);
    }

    destroy() {
        this.destroyed = true;
        this.listeners.forEach((listener, name) => this.chart.off(name, listener));
        this.listeners.clear();
        this.selectedElements.clear();
    }

    private listen(name: string, listener: (event: unknown) => void) {
        this.listeners.set(name, listener);
        this.chart.on(name, listener);
    }

    private handleSelection(eventName: string, event: unknown) {
        const detail = normalizeEventDetail(event);
        const isRemove = eventName.endsWith(":remove");
        const isElement = eventName.startsWith("element:");
        const mode = isElement ? "element" : eventName.startsWith("brushAxis:") ? "axis" : "brush";

        let records = eventDataItems(detail);
        if (isElement) {
            const elements = this.selectedElements;
            if (detail.data) {
                // Built-in G2 selection events carry the complete selection, including equal rows.
                elements.clear();
                const interaction = this.getSpec()?.interaction;
                const elementSelect = isRecord(interaction) ? interaction.elementSelect : undefined;
                if (isRecord(elementSelect) && elementSelect.single === true && !elementSelect.multipleSelectHotkey) {
                    // In single mode G2 prepends the clicked datum to the selected group's data.
                    records = records.slice(1);
                }
            } else {
                const rawEvent = isRecord(event) ? event : {};
                const payload = isRecord(rawEvent.data) ? rawEvent.data : {};
                const key = rawEvent.target ?? payload.data ?? rawEvent.data;
                if (eventName === "element:unselect") {
                    if (detail.datum === undefined || key === undefined) elements.clear();
                    else elements.delete(key);
                } else if (detail.datum !== undefined && key !== undefined) {
                    elements.set(key, detail.datum);
                }
                records = [...elements.values()];
            }
        }

        const maxItems = Math.max(
            0,
            Math.floor(this.callbacks.getOptions(eventName)?.maxItems ?? DEFAULT_MAX_EVENT_ITEMS)
        );
        const data = records.slice(0, maxItems);
        const count = records.length;
        const truncated = count > maxItems;
        if (isRemove || (isElement && count === 0)) {
            this.clearSelection();
        } else {
            this.hasSelection = true;
            this.callbacks.onSelection({
                mode,
                data,
                count,
                truncated,
                ...(detail.selection === undefined ? {} : { selection: detail.selection }),
                timestamp: Date.now(),
            });
        }
        this.callbacks.emit(eventName, "selection", { ...detail, data, count, truncated });
    }
}
