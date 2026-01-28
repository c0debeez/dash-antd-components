/**
 * Utility functions to support both Dash 2 and Dash 3 components
 *
 * For more details, refer to the Dash documentation:
 * Dash 3 for Component Developers - https://dash.plotly.com/dash-3-for-component-developers
 */

import React, { createElement } from "react";
import { DashBaseProps } from "props/dash";
import { includes, isEmpty, isNil, type } from "ramda";
import { cloneDeep } from "lodash";
import { renderDashComponent, renderDashComponents } from "dash-extensions-js";

const SIMPLE_COMPONENT_TYPES = ["String", "Number", "Null", "Boolean"];
const isSimpleComponent = (component: unknown) => includes(type(component), SIMPLE_COMPONENT_TYPES);

interface DashComponentAPI {
    stringifyId: (id: unknown) => string;
    ExternalWrapper: React.ComponentType<unknown>;
    useDashContext: () => {
        componentPath: unknown[];
        isLoading: (options?: {
            extraPath?: unknown[];
            rawPath?: unknown[];
            filterFunc?: (loading: unknown) => boolean;
        }) => boolean;
        useLoading: (options?: {
            extraPath?: unknown[];
            rawPath?: unknown[];
            filterFunc?: (loading: unknown) => boolean;
        }) => boolean;
    };
    getLayout: (path: unknown) => { type: unknown; props: unknown };
}

interface WindowWithDash extends Window {
    dash_component_api: DashComponentAPI;
}

/** check for dash version */

export const isDash3 = (): boolean => {
    return !!(window as unknown as { dash_component_api: unknown }).dash_component_api;
};

// stringifies object ids used in pattern matching callbacks
export const stringifyId = (id: unknown): string => {
    if (isDash3()) {
        return (
            window as unknown as { dash_component_api: { stringifyId: (id: unknown) => string } }
        ).dash_component_api.stringifyId(id);
    }
    if (typeof id !== "object" || id === null) {
        return id as string;
    }
    const stringifyVal = (v: unknown) => (v as Record<string, unknown>)?.wild || JSON.stringify(v);
    const parts = Object.keys(id as Record<string, unknown>)
        .sort()
        .map((key) => JSON.stringify(key) + ":" + stringifyVal((id as Record<string, unknown>)[key]));
    return "{" + parts.join(",") + "}";
};

export const newRenderDashComponent = (component: unknown, index?: number | null, basePath?: unknown[]) => {
    if (!isDash3() || isEmpty(basePath) || !basePath) {
        return renderDashComponent(component, index);
    }
    // Nothing to render.
    if (isNil(component) || isEmpty(component)) {
        return null;
    }
    // Simple stuff such as strings.
    if (isSimpleComponent(component)) {
        return component;
    }
    // Array of stuff.
    if (Array.isArray(component)) {
        return component.map((item, i) => newRenderDashComponent(item, i, [...(basePath || []), i, "props"]));
    }
    // Merge props.
    const allProps = {
        component,
        componentPath: [...(basePath || [])],
        key: index ?? 0,
    };
    // Render the component.
    return createElement((window as unknown as WindowWithDash).dash_component_api.ExternalWrapper, allProps);
};

export const newRenderDashComponents = (
    props: Record<string, unknown>,
    propsToRender: string[],
    basePath: unknown[] = []
) => {
    const newProps = cloneDeep(props);
    if (!isDash3() || isEmpty(basePath)) {
        return renderDashComponents(newProps, propsToRender);
    }
    for (let i = 0; i < propsToRender.length; i++) {
        const key = propsToRender[i];
        if (Object.prototype.hasOwnProperty.call(newProps, key)) {
            newProps[key] = newRenderDashComponent(newProps[key], i, [...basePath, "props", key]);
        }
    }
    return newProps;
};

/** Apply persistence settings based on React version */
export const setPersistence = (
    Component: React.ComponentType<unknown> & { defaultProps?: unknown; dashPersistence?: unknown },
    props: string[] = ["value"]
): void => {
    const persistence = { persisted_props: props, persistence_type: "local" };

    if (parseFloat(React.version.substring(0, React.version.lastIndexOf("."))) < 18.3) {
        Component.defaultProps = persistence;
    } else {
        Component.dashPersistence = persistence;
    }
};

/** Get the loading state for the current component */
export const getLoadingState = (loading_state?: DashBaseProps["loading_state"]): boolean => {
    return isDash3()
        ? (window as unknown as WindowWithDash).dash_component_api.useDashContext().useLoading()
        : (loading_state?.is_loading ?? false);
};

/** Get layout information for a child component */
export const getChildLayout = (child: {
    props?: { componentPath?: unknown; _dashprivate_layout?: { type: unknown; props: unknown } };
}): { type: unknown; props: unknown } => {
    if (isSimpleComponent(child)) {
        return child as { type: unknown; props: unknown };
    }
    if (isDash3()) {
        return (window as unknown as WindowWithDash).dash_component_api.getLayout(child?.props?.componentPath);
    }

    return {
        type: child.props?._dashprivate_layout?.type,
        props: child.props?._dashprivate_layout?.props,
    };
};

/** Get only the props of a child component */
export const getChildProps = (child: {
    props?: { componentPath?: unknown; _dashprivate_layout?: { type: unknown; props: unknown } };
}): unknown => getChildLayout(child).props;

/** Get the loading state of child components */

export const getLoadingStateChildren = (
    loading_state?: DashBaseProps["loading_state"],
    children?: React.ReactNode
): boolean => {
    if (isDash3()) {
        const ctx = (window as unknown as WindowWithDash).dash_component_api.useDashContext();

        return React.Children.toArray(children).some((child: unknown) =>
            ctx.useLoading({ rawPath: (child as { props?: { componentPath?: unknown[] } }).props?.componentPath })
        );
    }

    return loading_state?.is_loading ?? false; // Dash 2 fallback
};

/** Apply props to a Dash component, handling Dash 2 & Dash 3 compatibility */
export const applyDashProps = (
    component: React.ReactElement & { props?: { _dashprivate_layout?: { props?: Record<string, unknown> } } },
    props: Record<string, unknown>
) => {
    if (isDash3()) {
        return React.cloneElement(component, { ...props });
    }

    if (component.props?._dashprivate_layout?.props) {
        Object.assign(component.props._dashprivate_layout.props, props);
    }

    return component;
};

export const getContextPath = (): unknown[] => {
    let componentPath: unknown[] = [];
    if (isDash3()) {
        const ctx = (window as unknown as WindowWithDash).dash_component_api.useDashContext();
        componentPath = ctx.componentPath;
    }
    return componentPath;
};

export const getTargetText = (targetId: string): string | null => {
    const id = stringifyId(targetId);
    const target = document.getElementById(id);
    if (!target) {
        throw new Error("Clipboard copy failed: no element found for target_id " + targetId);
    }

    let text = target.innerText;

    if (!text && "value" in target) {
        text = (target as HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement).value;
    }

    return text || null;
};
