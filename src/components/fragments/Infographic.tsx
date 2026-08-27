import { Infographic as AntVInfographic } from "@antv/infographic";
import { theme as antdTheme } from "antd";
import isEqual from "lodash/isEqual";
import React, { useEffect, useMemo, useRef } from "react";
import type { InfographicProps } from "props/infographic";
import { sanitizeForDash } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { isDarkColor } from "utils/theme";

const RESERVED_CONFIG = new Set(["container", "plugins", "interactions", "elements"]);

const useDeepCompareSignal = (value: unknown) => {
    const previous = useRef(value);
    const revision = useRef(0);
    if (!isEqual(previous.current, value)) {
        previous.current = value;
        revision.current += 1;
    }
    return revision.current;
};

const cleanConfig = (config: InfographicProps["config"] = {}) =>
    Object.fromEntries(Object.entries(config).filter(([name]) => !RESERVED_CONFIG.has(name)));

const cleanOptions = (options: InfographicProps["options"]): InfographicProps["options"] => {
    if (typeof options === "string") return options;
    return Object.fromEntries(Object.entries(options).filter(([name]) => name !== "container"));
};

const normalizeEventData = (value: unknown) => {
    if (value instanceof Error) return { name: value.name, message: value.message };
    if (Array.isArray(value)) return value.map(normalizeEventData);
    return sanitizeForDash(value);
};

/** Runtime adapter for @antv/infographic. */
const Infographic = (props: InfographicProps) => {
    const { token } = antdTheme.useToken();
    const {
        id,
        className,
        style,
        tabIndex,
        role,
        dir,
        lang,
        hidden,
        options,
        config = {},
        n_rendered = 0,
        n_loaded = 0,
        n_warning = 0,
        n_error = 0,
        warningData: _warningData,
        errorData: _errorData,
        loading_state,
        setProps,
        ...otherProps
    } = props;
    void [_warningData, _errorData];

    const rootRef = useRef<HTMLDivElement>(null);
    const infographicRef = useRef<AntVInfographic | null>(null);
    const optionsRef = useRef(options);
    const setPropsRef = useRef(setProps);
    const lifecycleCountsRef = useRef({ n_rendered, n_loaded, n_warning, n_error });
    const appliedOptionsRef = useRef<InfographicProps["options"] | null>(null);
    const defaultTheme = isDarkColor(token.colorBgBase) ? "dark" : "light";
    const configSignal = useDeepCompareSignal({ config, defaultTheme });
    const optionsSignal = useDeepCompareSignal(options);

    optionsRef.current = options;
    setPropsRef.current = setProps;
    lifecycleCountsRef.current.n_rendered = Math.max(lifecycleCountsRef.current.n_rendered, n_rendered);
    lifecycleCountsRef.current.n_loaded = Math.max(lifecycleCountsRef.current.n_loaded, n_loaded);
    lifecycleCountsRef.current.n_warning = Math.max(lifecycleCountsRef.current.n_warning, n_warning);
    lifecycleCountsRef.current.n_error = Math.max(lifecycleCountsRef.current.n_error, n_error);

    const emitLifecycle = React.useCallback((type: "rendered" | "loaded" | "warning" | "error", payload?: unknown) => {
        const counter = `n_${type}` as "n_rendered" | "n_loaded" | "n_warning" | "n_error";
        const nextCount = lifecycleCountsRef.current[counter] + 1;
        lifecycleCountsRef.current[counter] = nextCount;
        const updates: Record<string, unknown> = {
            [counter]: nextCount,
        };
        const data = normalizeEventData(payload);
        if (type === "warning" && data !== undefined) updates.warningData = data;
        if (type === "error" && data !== undefined) updates.errorData = data;
        setPropsRef.current?.(updates);
    }, []);

    const forwardedAttributes = useMemo(
        () =>
            Object.fromEntries(
                Object.entries(otherProps).filter(
                    ([name, value]) => (name.startsWith("data-") || name.startsWith("aria-")) && value != null
                )
            ),
        [otherProps]
    );

    useEffect(() => {
        const container = rootRef.current;
        if (!container) return undefined;

        const infographic = new AntVInfographic({
            container,
            width: "100%",
            height: "100%",
            theme: defaultTheme,
            ...cleanConfig(config),
        });
        infographicRef.current = infographic;

        const listeners = {
            rendered: (payload?: unknown) => emitLifecycle("rendered", payload),
            loaded: (payload?: unknown) => emitLifecycle("loaded", payload),
            warning: (payload?: unknown) => emitLifecycle("warning", payload),
            error: (payload?: unknown) => emitLifecycle("error", payload),
        };
        Object.entries(listeners).forEach(([name, listener]) => infographic.on(name, listener));

        const initialOptions = cleanOptions(optionsRef.current);
        try {
            infographic.render(initialOptions);
            appliedOptionsRef.current = optionsRef.current;
        } catch (error) {
            emitLifecycle("error", error);
        }

        return () => {
            Object.entries(listeners).forEach(([name, listener]) => infographic.off(name, listener));
            infographic.destroy();
            if (infographicRef.current === infographic) infographicRef.current = null;
        };
        // configSignal intentionally recreates the Infographic instance.
    }, [configSignal, emitLifecycle]); // eslint-disable-line react-hooks/exhaustive-deps

    useEffect(() => {
        const infographic = infographicRef.current;
        if (!infographic || isEqual(appliedOptionsRef.current, optionsRef.current)) return;
        try {
            infographic.render(cleanOptions(optionsRef.current));
            appliedOptionsRef.current = optionsRef.current;
        } catch (error) {
            emitLifecycle("error", error);
        }
        // optionsSignal intentionally represents a deep comparison of options.
    }, [optionsSignal, emitLifecycle]);

    const explicitHeight = style?.height ?? 450;
    const rootStyle = { width: "100%", height: explicitHeight, ...style } as React.CSSProperties;

    return (
        <div
            {...forwardedAttributes}
            id={id}
            ref={rootRef}
            className={className}
            style={rootStyle}
            tabIndex={tabIndex}
            role={role}
            dir={dir}
            lang={lang}
            hidden={hidden}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Infographic;
