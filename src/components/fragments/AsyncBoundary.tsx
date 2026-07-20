import React from "react";

type AsyncGroup = "data-entry" | "data-display";

interface AsyncBoundaryProps {
    children: React.ReactNode;
    componentName: string;
    group: AsyncGroup;
    componentProps?: Record<string, unknown>;
    fallback?: React.ReactNode;
}

const ZERO_HEIGHT_COMPONENTS = new Set(["Tour"]);
const BLOCK_ENTRY_COMPONENTS = new Set([
    "Form",
    "FormErrorList",
    "FormItem",
    "FormList",
    "FormProvider",
    "Transfer",
    "Upload",
    "UploadDragger",
]);
const INLINE_DISPLAY_COMPONENTS = new Set([
    "Avatar",
    "AvatarGroup",
    "CheckableTag",
    "CheckableTagGroup",
    "QRCode",
    "Segmented",
    "Statistic",
    "StatisticTimer",
    "Tag",
]);

const DATA_DISPLAY_HEIGHTS: Record<string, number> = {
    Calendar: 256,
    Card: 96,
    CardGrid: 96,
    Carousel: 160,
    Collapse: 48,
    Descriptions: 96,
    DirectoryTree: 96,
    Empty: 96,
    Image: 96,
    ImagePreviewGroup: 96,
    Table: 144,
    Timeline: 96,
    Tree: 96,
};

const getStyleObject = (value: unknown): React.CSSProperties =>
    value && typeof value === "object" && !Array.isArray(value) ? (value as React.CSSProperties) : {};

const AsyncPlaceholder = ({ componentName, group, componentProps = {} }: Omit<AsyncBoundaryProps, "children">) => {
    const sourceStyle = getStyleObject(componentProps.style);
    const isZeroHeight = ZERO_HEIGHT_COMPONENTS.has(componentName);
    const isInline =
        group === "data-entry"
            ? !BLOCK_ENTRY_COMPONENTS.has(componentName)
            : group === "data-display" && INLINE_DISPLAY_COMPONENTS.has(componentName);
    const defaultHeight = group === "data-display" ? (DATA_DISPLAY_HEIGHTS[componentName] ?? 40) : 32;

    return React.createElement(isInline ? "span" : "div", {
        "aria-hidden": true,
        "data-dac-async-placeholder": componentName,
        style: {
            boxSizing: "border-box",
            display: isZeroHeight ? "none" : isInline ? "inline-block" : "block",
            height: sourceStyle.height,
            minHeight: isZeroHeight ? 0 : (sourceStyle.minHeight ?? sourceStyle.height ?? defaultHeight),
            minWidth: isInline ? (sourceStyle.minWidth ?? sourceStyle.width ?? 120) : sourceStyle.minWidth,
            width: sourceStyle.width,
            visibility: "hidden",
        },
    });
};

/** Keep lazy component positions stable while their shared chunk is loading. */
export const AsyncBoundary = ({ children, componentName, group, componentProps, fallback }: AsyncBoundaryProps) => (
    <React.Suspense
        fallback={
            fallback === undefined ? (
                <AsyncPlaceholder componentName={componentName} group={group} componentProps={componentProps} />
            ) : (
                fallback
            )
        }
    >
        {children}
    </React.Suspense>
);
