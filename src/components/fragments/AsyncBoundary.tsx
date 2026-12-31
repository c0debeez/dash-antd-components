import React, { useEffect, useMemo, useRef } from "react";
import { getContextPath, isDash3 } from "utils/dash3";
import { FormFieldContext } from "utils/formField";

type AsyncGroup = "extensions" | "data-entry" | "data-display" | "feedback" | "other";

interface AsyncBoundaryProps {
    children: React.ReactNode;
    componentName: string;
    group: AsyncGroup;
    componentProps?: Record<string, unknown>;
    fallback?: React.ReactNode;
}

const BLOCK_ENTRY_COMPONENTS = new Set(["Form", "FormErrorList", "FormItem", "FormProvider", "Transfer", "Upload"]);
const INLINE_DISPLAY_COMPONENTS = new Set([
    "Avatar",
    "AvatarGroup",
    "CheckableTag",
    "CheckableTagGroup",
    "CountDown",
    "CountUp",
    "Dropdown",
    "IconFont",
    "QRCode",
    "Segmented",
    "Statistic",
    "StatisticTimer",
    "Tag",
]);

const DATA_DISPLAY_HEIGHTS: Record<string, number> = {
    Chart: 450,
    Infographic: 450,
    Lottie: 300,
    Sheet: 450,
    Calendar: 256,
    Breadcrumb: 24,
    Card: 96,
    CardGrid: 96,
    Carousel: 160,
    Collapse: 48,
    Descriptions: 96,
    Empty: 96,
    Image: 96,
    ImagePreviewGroup: 96,
    Listy: 160,
    Masonry: 160,
    Splitter: 160,
    Table: 144,
    Timeline: 96,
    Tree: 96,
};

const getStyleObject = (value: unknown): React.CSSProperties =>
    value && typeof value === "object" && !Array.isArray(value) ? (value as React.CSSProperties) : {};

// Copy layout constraints only. Visual styles and interaction belong to the loaded component.
const layoutKeys = new Set([
    "position",
    "inset",
    "top",
    "right",
    "bottom",
    "left",
    "width",
    "height",
    "minWidth",
    "minHeight",
    "maxWidth",
    "maxHeight",
    "aspectRatio",
    "alignSelf",
    "justifySelf",
    "order",
    "gridArea",
    "gridRow",
    "gridColumn",
]);

const AsyncPlaceholder = ({
    componentName,
    group,
    componentProps = {},
    fallback,
}: Omit<AsyncBoundaryProps, "children">) => {
    const sourceStyle = getStyleObject(componentProps.style);
    const layout = Object.fromEntries(
        Object.entries(sourceStyle).filter(
            ([key]) => layoutKeys.has(key) || /^(margin|inset|flex$|flexBasis|flexGrow|flexShrink)/.test(key)
        )
    );
    if (fallback !== undefined) {
        if (!React.isValidElement<{ style?: React.CSSProperties }>(fallback) || typeof fallback.type !== "string")
            return fallback;
        const style = fallback.props.style;
        return React.cloneElement(fallback, {
            style: { ...style, minHeight: sourceStyle.height ?? style?.minHeight, ...layout },
        });
    }
    const forwardedAttributes = Object.fromEntries(
        Object.entries(componentProps).filter(
            ([name, value]) => (name.startsWith("data-") || name.startsWith("aria-")) && value != null
        )
    );
    const isInline =
        group === "data-entry"
            ? !BLOCK_ENTRY_COMPONENTS.has(componentName)
            : group === "data-display" && INLINE_DISPLAY_COMPONENTS.has(componentName);
    const defaultHeight = group === "data-display" ? (DATA_DISPLAY_HEIGHTS[componentName] ?? 40) : 32;

    return React.createElement(isInline ? "span" : "div", {
        ...forwardedAttributes,
        "aria-hidden": true,
        "data-dac-async-placeholder": componentName,
        style: {
            boxSizing: "border-box",
            display: sourceStyle.display ?? (isInline ? "inline-block" : "block"),
            minHeight: sourceStyle.height ?? defaultHeight,
            minWidth: isInline ? (sourceStyle.width ?? 120) : undefined,
            ...layout,
            visibility: "hidden",
        },
    });
};

// Dash layout updates can interrupt a Suspense retry during hydration.
// Retry only while the fallback is mounted, including for null placeholders.
const AsyncFallback = ({ children, retry }: { children: React.ReactNode; retry: () => void }) => {
    useEffect(() => {
        const delays = [80, 200, 500, 1000, 2000, 4000];
        let index = 0;
        const tick = () => {
            if (++index < delays.length) timer = window.setTimeout(tick, delays[index]);
            retry();
        };
        let timer = window.setTimeout(tick, delays[index]);
        return () => window.clearTimeout(timer);
    }, [retry]);
    return children;
};

interface AsyncErrorBoundaryProps {
    children: React.ReactNode;
    componentName: string;
    fallback?: React.ReactNode;
}

interface AsyncErrorBoundaryState {
    hasError: boolean;
}

const reportAsyncError = (componentName: string, error: Error, errorInfo?: React.ErrorInfo) => {
    const reporterDescriptor =
        typeof window !== "undefined" ? Object.getOwnPropertyDescriptor(window, "dashAntdOnError") : undefined;
    if (reporterDescriptor && "value" in reporterDescriptor && typeof reporterDescriptor.value === "function") {
        try {
            reporterDescriptor.value({
                code: "async-chunk-error",
                componentName,
                message: error.message,
                error,
                componentStack: errorInfo?.componentStack,
                source: "dash-antd-components",
            });
        } catch {
            // Never allow a custom error reporter to crash the boundary.
        }
    }
    console.error(`[dash-antd-components] Failed to load or render async component "${componentName}":`, error);
};

class AsyncErrorBoundary extends React.Component<AsyncErrorBoundaryProps, AsyncErrorBoundaryState> {
    state: AsyncErrorBoundaryState = { hasError: false };

    static getDerivedStateFromError(): AsyncErrorBoundaryState {
        return { hasError: true };
    }

    componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
        reportAsyncError(this.props.componentName, error, errorInfo);
    }

    render() {
        if (this.state.hasError) {
            return this.props.fallback ?? null;
        }
        return this.props.children;
    }
}

const deferDashChildren = (value: unknown): unknown => {
    if (React.isValidElement(value)) {
        const element = value as React.ReactElement<Record<string, unknown>>;
        if (Array.isArray(element.props.componentPath)) {
            // Mount the existing Dash wrapper by its public layout path. A deferred
            // mount must not replay the renderer's private parent-render snapshot:
            // callbacks may already have updated this path while the chunk loaded.
            const props = Object.fromEntries(Object.entries(element.props).filter(([name]) => !name.startsWith("_")));
            return React.createElement(element.type, { ...props, key: element.key });
        }
        const props = deferDashChildren(element.props);
        return props === element.props ? element : React.cloneElement(element, props as Record<string, unknown>);
    }
    if (!value || typeof value !== "object") {
        return value;
    }
    if (Array.isArray(value)) {
        const items = value.map(deferDashChildren);
        return items.some((item, index) => item !== value[index]) ? items : value;
    }
    if (Object.getPrototypeOf(value) !== Object.prototype) {
        return value;
    }
    let changed = false;
    const entries = Object.entries(value).map(([key, item]) => {
        const next = deferDashChildren(item);
        changed ||= next !== item;
        return [key, next];
    });
    return changed ? Object.fromEntries(entries) : value;
};

const AsyncContent = ({
    children,
    mounted,
}: {
    children: React.ReactNode;
    mounted: React.MutableRefObject<boolean>;
}) => {
    useEffect(() => {
        mounted.current = true;
    }, [mounted]);
    return children;
};

const FormFieldContent = ({
    children,
    binding,
}: {
    children: React.ReactNode;
    binding: NonNullable<React.ContextType<typeof FormFieldContext>>;
}) => {
    const path = getContextPath();
    return JSON.stringify(path) === binding.path && React.isValidElement<Record<string, unknown>>(children)
        ? React.cloneElement(children, binding.props)
        : children;
};

/** Keep lazy component positions stable while their shared chunk is loading. */
export const AsyncBoundary = ({ children, componentName, group, componentProps, fallback }: AsyncBoundaryProps) => {
    const [, retry] = React.useReducer((revision: number) => revision + 1, 0);
    const mounted = useRef(false);
    const binding = React.useContext(FormFieldContext);
    // Once mounted, preserve normal parent updates and explicit Dash remounts.
    const deferredChildren = useMemo(
        () => (!mounted.current && isDash3() ? (deferDashChildren(children) as React.ReactNode) : children),
        [children]
    );
    const hidden = componentProps?.hidden || getStyleObject(componentProps?.style).display === "none";
    const placeholder =
        hidden || fallback === null ? null : (
            <AsyncPlaceholder
                componentName={componentName}
                group={group}
                componentProps={componentProps}
                fallback={fallback}
            />
        );

    return (
        <AsyncErrorBoundary componentName={componentName} fallback={hidden ? null : fallback}>
            <React.Suspense fallback={<AsyncFallback retry={retry}>{placeholder}</AsyncFallback>}>
                <AsyncContent mounted={mounted}>
                    {binding ? (
                        <FormFieldContent binding={binding}>{deferredChildren}</FormFieldContent>
                    ) : (
                        deferredChildren
                    )}
                </AsyncContent>
            </React.Suspense>
        </AsyncErrorBoundary>
    );
};
