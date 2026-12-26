import { ChartEvent, Runtime, extend, stdlib } from "@antv/g2";
import { plotlib as extensionPlotlib } from "@antv/g2-extension-plot";
import isEqual from "lodash/isEqual";
import cloneDeep from "lodash/cloneDeep";
import type { ChartImageExportConfig, ChartProps } from "props/extensions/Chart";
import { downloadDataUrl } from "utils/browserDownload";
import { rasterizeChart } from "../chartImageExport";
import { observeChartTooltip, usesNativeTooltipBounds } from "../chartTooltip";
import { ChartEvents, type ChartCallbacks } from "./events";
import {
    canChangeData,
    getResolvedSpec,
    resolveChartData,
    resolveExtensionSpec,
    resolveResponsive,
    type ChartConfig,
} from "./options";

const AntVChart = extend(Runtime, { ...stdlib(), ...extensionPlotlib() });
export type AntVChartInstance = InstanceType<typeof AntVChart>;
const RESIZE_DELAY_MS = 75;
const ZERO_HEIGHT_WARNING_DELAY_MS = 500;
const EXPORT_MIME_TYPES = {
    png: "image/png",
    jpeg: "image/jpeg",
    webp: "image/webp",
} as const;
type ChartSize = { width: number; height: number };

const measureChart = (container: HTMLDivElement, spec: Record<string, unknown>): ChartSize | null => {
    if (container.clientWidth <= 0 || container.clientHeight <= 0) return null;
    const fixedSize = (value: unknown, fallback: number) =>
        typeof value === "number" && Number.isFinite(value) && value > 0 ? value : fallback;
    return {
        width: fixedSize(spec.width, container.clientWidth),
        height: fixedSize(spec.height, container.clientHeight),
    };
};

const sameSize = (a: ChartSize | null, b: ChartSize | null) =>
    a === b || (a !== null && b !== null && a.width === b.width && a.height === b.height);

const dashPropChecksEnabled = () => {
    try {
        return JSON.parse(document.getElementById("_dash-config")?.textContent ?? "{}").props_check === true;
    } catch {
        return false;
    }
};

// One runtime per G2 instance. A destroyed instance never shares work with its replacement.
export class ChartRuntime {
    private readonly chart: AntVChartInstance;
    private readonly events: ChartEvents;
    private readonly hasResizeObserver = typeof ResizeObserver !== "undefined";
    private destroyed = false;
    private request = 0;
    private queue = Promise.resolve();
    private appliedLayout = -1;
    private appliedOptions: Record<string, unknown> | null = null;
    private appliedSpec: Record<string, unknown> | null = null;
    private renderedSize: ChartSize | null = null;
    private failedSize: ChartSize | null = null;
    private pendingRender = false;
    private resizeTimer?: ReturnType<typeof setTimeout>;
    private heightWarning?: ReturnType<typeof setTimeout>;
    private warnedHeight = false;
    private disconnectTooltip?: () => void;

    constructor(
        private readonly container: HTMLDivElement,
        private config: ChartConfig,
        callbacks: ChartCallbacks,
        private readonly context: Record<string, unknown>
    ) {
        const autoFit = resolveResponsive(config.responsive, config.options);
        this.chart = new AntVChart({ container, autoFit: autoFit && !this.hasResizeObserver });
        context.chart = this.chart;
        this.events = new ChartEvents(this.chart, callbacks, () => this.appliedSpec);
    }

    syncSelection(value: ChartProps["selectionState"], reset = false) {
        this.events.syncSelection(value);
        if (reset) this.events.clearSelection();
    }

    setTooltip(tooltipBoundary: ChartProps["tooltipBoundary"], tooltipPadding: number) {
        this.disconnectTooltip?.();
        this.disconnectTooltip = undefined;
        const { chart, container } = this;
        if (this.destroyed || !tooltipBoundary) return;
        const tooltip = observeChartTooltip(container, tooltipBoundary, tooltipPadding, () =>
            usesNativeTooltipBounds(this.appliedSpec)
        );
        if (!tooltip) return;
        chart.on("tooltip:show", tooltip.schedule);
        chart.on("tooltip:hide", tooltip.hide);
        this.disconnectTooltip = () => {
            chart.off("tooltip:show", tooltip.schedule);
            chart.off("tooltip:hide", tooltip.hide);
            tooltip.disconnect();
        };
    }

    destroy() {
        if (this.destroyed) return;
        this.destroyed = true;
        clearTimeout(this.resizeTimer);
        clearTimeout(this.heightWarning);
        this.disconnectTooltip?.();
        this.events.destroy();
        this.chart.destroy();
        this.context.chart = null;
    }

    private checkContainerHeight() {
        const {
            container,
            context: { id },
        } = this;
        if (
            container.clientWidth <= 0 ||
            container.clientHeight > 0 ||
            this.warnedHeight ||
            this.heightWarning !== undefined ||
            !dashPropChecksEnabled()
        )
            return;
        this.heightWarning = setTimeout(() => {
            this.heightWarning = undefined;
            if (
                !this.destroyed &&
                container.clientWidth > 0 &&
                container.clientHeight === 0 &&
                getComputedStyle(container).visibility === "visible"
            ) {
                this.warnedHeight = true;
                console.warn(
                    `G2${id ? ` "${id}"` : ""} has no container height. Set a CSS height or give its parent a definite height.`
                );
            }
        }, ZERO_HEIGHT_WARNING_DELAY_MS);
    }

    update(config: ChartConfig): Promise<void> {
        if (this.destroyed) return Promise.resolve();
        if (config.optionsSignal !== this.config.optionsSignal) this.events.clearSelection();
        this.config = config;
        const {
            chart,
            hasResizeObserver,
            context: { id },
        } = this;
        const { options: rawOptions, layoutSignal } = config;
        const request = ++this.request;
        const isCurrent = () => !this.destroyed && request === this.request;
        this.pendingRender = false;
        this.failedSize = null;
        const update = async () => {
            let size: ChartSize | null = null;
            try {
                if (!isCurrent()) return;
                // Reuse the applied layout when only root data changed. G2 can mutate
                // its inputs, so resolve a private copy even on the incremental path.
                const previousSpec = this.appliedSpec;
                if (
                    previousSpec &&
                    this.appliedLayout === layoutSignal &&
                    canChangeData(this.appliedOptions, rawOptions)
                ) {
                    const observe = hasResizeObserver && previousSpec.autoFit === true;
                    size = observe ? measureChart(this.container, previousSpec) : null;
                    if (observe && !size) {
                        this.pendingRender = true;
                        this.checkContainerHeight();
                        return;
                    }
                    if (sameSize(this.renderedSize, size)) {
                        const data = resolveChartData(cloneDeep(rawOptions.data), this.context);
                        await chart.changeData(data);
                        if (!this.destroyed) {
                            this.appliedOptions = rawOptions;
                            this.appliedSpec = { ...previousSpec, data };
                        }
                        return;
                    }
                }
                const spec = getResolvedSpec(rawOptions, this.context, this.container, config);
                const managesSize = hasResizeObserver && spec.autoFit === true;
                size = managesSize ? measureChart(this.container, spec) : null;
                if (managesSize && !size) {
                    this.pendingRender = true;
                    this.checkContainerHeight();
                    return;
                }
                if (previousSpec && isEqual(this.appliedOptions, rawOptions)) {
                    // A layout change alone must not clear the scene or the user's selection.
                    chart
                        .attr("marginRight", spec.marginRight)
                        .attr("autoFit", size ? false : spec.autoFit)
                        .attr("width", size?.width ?? spec.width)
                        .attr("height", size?.height ?? spec.height);
                } else {
                    const runtimeSpec = await resolveExtensionSpec(spec);
                    if (!isCurrent()) return;
                    // Extension loading can finish after the container has been hidden again.
                    size = managesSize ? measureChart(this.container, spec) : null;
                    if (managesSize && !size) {
                        this.pendingRender = true;
                        return;
                    }
                    // G2 merges specs, including coordinates and mark transforms. Dash options replace them.
                    // Keep listeners, but also remove layout attributes that clear() intentionally retains.
                    chart.clear(false);
                    Object.keys(chart.options()).forEach((key) => chart.attr(key, undefined));
                    // The wrapper owns sizing when observing the container. Disable G2's separate
                    // window resize handler so it cannot race the render queue or fit hidden charts.
                    chart.options({ type: "view", ...runtimeSpec, ...(size && { ...size, autoFit: false }) } as never);
                }
                await chart.render();
                if (!this.destroyed) {
                    this.appliedOptions = rawOptions;
                    this.appliedLayout = layoutSignal;
                    this.appliedSpec = spec;
                    this.renderedSize = size;
                }
            } catch (error) {
                if (!this.destroyed) {
                    this.appliedOptions = null;
                    this.appliedSpec = null;
                    this.renderedSize = null;
                    if (request === this.request) {
                        this.failedSize = size;
                        console.error(`G2${id ? ` "${id}"` : ""} failed to render.`, error);
                    }
                }
            }
        };
        this.queue = this.queue.then(update);
        return this.queue;
    }

    private async resizeChart(size: ChartSize) {
        const {
            chart,
            context: { id },
        } = this;
        const request = this.request;
        try {
            // G2 changeSize attaches an uncaught continuation if render rejects.
            chart.emit(ChartEvent.BEFORE_CHANGE_SIZE);
            chart.attr("width", size.width).attr("height", size.height);
            await chart.render();
            if (!this.destroyed) {
                this.renderedSize = size;
                chart.emit(ChartEvent.AFTER_CHANGE_SIZE);
            }
        } catch (error) {
            if (!this.destroyed && request === this.request) {
                this.appliedOptions = null;
                this.appliedSpec = null;
                this.failedSize = size;
                console.error(`G2${id ? ` "${id}"` : ""} failed to resize.`, error);
            }
        }
    }

    resize(width: number, height: number) {
        if (this.destroyed) return;
        clearTimeout(this.resizeTimer);
        if (width <= 0 || height <= 0) {
            this.checkContainerHeight();
            return;
        }
        clearTimeout(this.heightWarning);
        this.heightWarning = undefined;
        this.resizeTimer = setTimeout(() => {
            if (this.destroyed) return;
            if (this.pendingRender) {
                void this.update(this.config);
                return;
            }

            const request = this.request;
            this.queue = this.queue.then(async () => {
                if (this.destroyed || request !== this.request) return;
                const spec = this.appliedSpec;
                const failedSize = this.failedSize;
                if (failedSize) {
                    const rawOptions = this.config.options;
                    const size = measureChart(this.container, this.config.responsive === true ? {} : rawOptions);
                    if (size && !sameSize(failedSize, size)) void this.update(this.config);
                    return;
                }
                if (spec?.autoFit !== true) return;
                const size = measureChart(this.container, spec);
                if (!size || sameSize(this.renderedSize, size)) return;
                await this.resizeChart(size);
            });
        }, RESIZE_DELAY_MS);
    }

    exportImage(config: ChartImageExportConfig, current: () => boolean) {
        const { chart, hasResizeObserver } = this;
        const isCurrent = () => !this.destroyed && current();
        const { format = "png", filename = "chart", quality = 0.92, pixelRatio = 1 } = config;
        const normalizedQuality = Math.min(1, Math.max(0, quality));
        const normalizedPixelRatio = Number.isFinite(pixelRatio) ? Math.max(0.1, pixelRatio) : 1;
        const task = this.queue.then(async () => {
            if (!isCurrent()) return;
            const spec = this.appliedSpec;
            if (hasResizeObserver && spec?.autoFit === true) {
                const size = measureChart(this.container, spec);
                if (size && !sameSize(this.renderedSize, size)) await this.resizeChart(size);
            }
            if (!isCurrent()) return;
            const contextCanvas = chart.getContext().canvas;
            if (!this.appliedSpec || !contextCanvas || this.pendingRender) {
                throw new Error("G2 canvas is unavailable for image export.");
            }
            const dataUrl = rasterizeChart(
                contextCanvas,
                normalizedPixelRatio,
                EXPORT_MIME_TYPES[format],
                normalizedQuality
            );
            if (isCurrent()) downloadDataUrl(dataUrl, `${filename}.${format}`);
        });
        // Report errors to the export hook without blocking subsequent renders.
        this.queue = task.catch((): void => undefined);
        return task;
    }
}
