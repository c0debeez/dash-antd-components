import React, { useCallback, useEffect, useRef, useState } from "react";
import AntdColorPicker from "antd/es/color-picker";
import { useThrottledCallback } from "hooks/useTiming";
import { ColorPickerProps } from "props/dataEntry/ColorPicker";
import { cleanAntdProps, renderDashSlotAtPath, renderRefableChild, withDefaultConfigProvider } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

type AntdColor = {
    cleared?: boolean;
    getColors?: () => Array<{
        color: AntdColor;
        percent: number;
    }>;
    isGradient?: () => boolean;
    toRgbString?: () => string;
    toCssString?: () => string;
};

const colorToCssString = (color: unknown, fallback = ""): string => {
    if (color && typeof color === "object" && typeof (color as AntdColor).toCssString === "function") {
        return (color as AntdColor).toCssString?.() || fallback;
    }
    return typeof color === "string" ? color : fallback;
};

const colorToDashValue = (color: unknown, fallback = ""): unknown => {
    if (color && typeof color === "object") {
        const antdColor = color as AntdColor;
        if (antdColor.cleared) {
            return null;
        }
        if (antdColor.isGradient?.()) {
            return (antdColor.getColors?.() || []).map((stop) => ({
                color: stop.color.toRgbString?.() || stop.color.toCssString?.() || "",
                percent: stop.percent,
            }));
        }
    }
    return colorToCssString(color, fallback);
};

/** ColorPicker */
const ColorPicker = (props: ColorPickerProps) => {
    const {
        children,
        completeValue: _completeValue,
        defaultValue,
        loading_state,
        open,
        setProps,
        value,
        valueUpdateMode = "change",
        ...antdProps
    } = props;
    void _completeValue;
    const componentPath = getContextPath();
    const Component = AntdColorPicker as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const functionContext = { component: "ColorPicker", id: antdProps.id, props };
    const resolvedAntdProps = resolveProp(
        cleanAntdProps(antdProps as unknown as Record<string, unknown>),
        functionContext
    ) as Record<string, unknown>;
    const resolvedPanelRender = resolvedAntdProps.panelRender;
    if (typeof resolvedPanelRender === "function") {
        const panelRenderPath = componentPath.length > 0 ? [...componentPath, "props", "panelRender"] : undefined;
        resolvedAntdProps.panelRender = (...args: unknown[]) =>
            renderDashSlotAtPath(resolvedPanelRender(...args), panelRenderPath);
    }
    const [localValue, setLocalValue] = useState<unknown>(value ?? defaultValue);
    const [popupOpen, setPopupOpen] = useState(Boolean(open));
    const lastSyncedValueRef = useRef(value);

    useEffect(() => {
        if (value !== undefined && value !== lastSyncedValueRef.current) {
            lastSyncedValueRef.current = value;
            setLocalValue(value);
        }
    }, [value]);
    useEffect(() => {
        if (open !== undefined) {
            setPopupOpen(open);
        }
    }, [open]);
    const { run: scheduleDashChange, cancel: cancelPendingChange } = useThrottledCallback(
        (nextValue: unknown) => {
            setProps?.({ value: nextValue });
        },
        { wait: 32, leading: false, trailing: true }
    );

    const onChange = useCallback(
        (color: unknown, css: string) => {
            if (valueUpdateMode === "change") {
                setLocalValue(color);
                scheduleDashChange(colorToDashValue(color, css));
            }
        },
        [scheduleDashChange, valueUpdateMode]
    );
    const onChangeComplete = useCallback(
        (color: unknown) => {
            cancelPendingChange();
            setLocalValue(color);
            const nextValue = colorToDashValue(color);
            lastSyncedValueRef.current = nextValue;
            setProps?.({
                value: nextValue,
                completeValue: colorToCssString(color),
            });
        },
        [cancelPendingChange, setProps]
    );
    const onFormatChange = useCallback(
        (format: string) => {
            setProps?.({ format });
        },
        [setProps]
    );
    const onOpenChange = useCallback(
        (nextOpen: boolean) => {
            setPopupOpen(nextOpen);
            setProps?.({ open: nextOpen });
        },
        [setProps]
    );
    const onClear = useCallback(() => {
        cancelPendingChange();
        setLocalValue(null);
        lastSyncedValueRef.current = null;
        setProps?.({ value: null });
    }, [cancelPendingChange, setProps]);

    return withDefaultConfigProvider(
        <Component
            {...resolvedAntdProps}
            value={localValue}
            open={popupOpen}
            onChange={onChange}
            onChangeComplete={onChangeComplete}
            onFormatChange={onFormatChange}
            onOpenChange={onOpenChange}
            onClear={onClear}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children == null ? children : renderRefableChild(children)}
        </Component>,
        {}
    );
};

export default ColorPicker;
