import React, { useCallback, useEffect, useRef, useState } from "react";
import AntdColorPicker from "antd/es/color-picker";
import { ColorPickerProps } from "props/antd";
import { cleanAntdProps, renderDashSlotAtPath, renderRefableChild, withDefaultConfigProvider } from "utils/antd";
import { getLoadingState } from "utils/dash3";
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

const DASH_CHANGE_INTERVAL = 32;

/** ColorPicker */
const ColorPicker = (props: ColorPickerProps) => {
    const {
        children,
        completeValue: _completeValue,
        defaultValue,
        loading_state,
        n_changes,
        n_change_completes,
        n_clears,
        open,
        setProps,
        value,
        valueUpdateMode = "change",
        ...antdProps
    } = props;
    void _completeValue;
    const Component = AntdColorPicker as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const functionContext = { component: "ColorPicker", id: antdProps.id, props };
    const resolvedAntdProps = resolveProp(
        cleanAntdProps(antdProps as unknown as Record<string, unknown>),
        functionContext
    ) as Record<string, unknown>;
    const resolvedPanelRender = resolvedAntdProps.panelRender;
    if (typeof resolvedPanelRender === "function") {
        resolvedAntdProps.panelRender = (...args: unknown[]) =>
            renderDashSlotAtPath(resolvedPanelRender(...args), ["panelRender"]);
    }
    const [localValue, setLocalValue] = useState<unknown>(value ?? defaultValue);
    const changesRef = useRef(n_changes || 0);
    const completesRef = useRef(n_change_completes || 0);
    const clearsRef = useRef(n_clears || 0);
    const pendingChangeRef = useRef<{ value: unknown; n_changes: number } | null>(null);
    const changeTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
    const [popupOpen, setPopupOpen] = useState(Boolean(open));
    const lastSyncedValueRef = useRef(value);

    useEffect(() => {
        if (value !== undefined && !popupOpen && value !== lastSyncedValueRef.current) {
            lastSyncedValueRef.current = value;
            setLocalValue(value);
        }
    }, [popupOpen, value]);
    useEffect(() => {
        if (open !== undefined) {
            setPopupOpen(open);
        }
    }, [open]);
    useEffect(() => {
        changesRef.current = n_changes || 0;
    }, [n_changes]);
    useEffect(() => {
        completesRef.current = n_change_completes || 0;
    }, [n_change_completes]);
    useEffect(() => {
        clearsRef.current = n_clears || 0;
    }, [n_clears]);

    const cancelPendingChange = useCallback(() => {
        if (changeTimerRef.current !== null) {
            clearTimeout(changeTimerRef.current);
            changeTimerRef.current = null;
        }
        pendingChangeRef.current = null;
    }, []);

    useEffect(() => cancelPendingChange, [cancelPendingChange]);

    const scheduleDashChange = useCallback(
        (nextValue: unknown) => {
            pendingChangeRef.current = {
                value: nextValue,
                n_changes: changesRef.current,
            };
            if (changeTimerRef.current !== null) {
                return;
            }
            changeTimerRef.current = setTimeout(() => {
                changeTimerRef.current = null;
                const pending = pendingChangeRef.current;
                pendingChangeRef.current = null;
                if (pending) {
                    setProps?.(pending);
                }
            }, DASH_CHANGE_INTERVAL);
        },
        [setProps]
    );

    const onChange = useCallback(
        (color: unknown, css: string) => {
            changesRef.current += 1;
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
            completesRef.current += 1;
            const nextValue = colorToDashValue(color);
            lastSyncedValueRef.current = nextValue;
            setProps?.({
                value: nextValue,
                n_changes: changesRef.current,
                completeValue: colorToCssString(color),
                n_change_completes: completesRef.current,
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
        clearsRef.current += 1;
        lastSyncedValueRef.current = null;
        setProps?.({ value: null, n_changes: changesRef.current, n_clears: clearsRef.current });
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
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default ColorPicker;
