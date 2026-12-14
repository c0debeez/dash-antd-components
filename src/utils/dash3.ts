/**
 * Utility functions to support both Dash 2 and Dash 3 components
 *
 * For more details, refer to the Dash documentation:
 * Dash 3 for Component Developers - https://dash.plotly.com/dash-3-for-component-developers
 */

import React, { createElement } from "react";
import { DashBaseProps } from "props/shared/dash";

const isNil = (value: unknown): value is null | undefined => value === null || value === undefined;

const isEmpty = (value: unknown): boolean => {
    if (typeof value === "string" || Array.isArray(value)) return value.length === 0;
    if (value && typeof value === "object") return Object.keys(value).length === 0;
    return false;
};

const isSimpleComponent = (component: unknown): boolean =>
    component === null || ["string", "number", "boolean"].includes(typeof component);

interface DashComponentAPI {
    stringifyId: (id: unknown) => string;
    ExternalWrapper: React.ComponentType<unknown>;
    useDashContext: () => {
        componentPath: unknown[];
        useSelector?: <T>(
            selector: (state: { loading?: Record<string, unknown[]> }) => T,
            equalityFn?: (previous: T, next: T) => boolean
        ) => T;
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
    [namespace: string]: unknown;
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

const isDashComponent = (
    component: unknown
): component is {
    namespace: string;
    type: string;
    props?: Record<string, unknown>;
} => {
    return (
        !!component &&
        typeof component === "object" &&
        typeof (component as { namespace?: unknown }).namespace === "string" &&
        typeof (component as { type?: unknown }).type === "string"
    );
};

const resolveDashComponent = (component: { namespace: string; type: string }): React.ComponentType<unknown> => {
    const namespace = (window as unknown as WindowWithDash)[component.namespace] as
        Record<string, React.ComponentType<unknown>> | undefined;

    if (!namespace) {
        throw new Error(`${component.namespace} was not found.`);
    }

    const element = namespace[component.type];
    if (!element) {
        throw new Error(`Component ${component.type} not found in ${component.namespace}`);
    }

    return element;
};

export const renderDashComponent = (component: unknown, index: number | null = null): React.ReactNode => {
    if (isNil(component) || isEmpty(component)) {
        return null;
    }

    if (isSimpleComponent(component)) {
        return component as React.ReactNode;
    }

    if (Array.isArray(component)) {
        return component.map((item, i) => renderDashComponent(item, i));
    }

    if (!isDashComponent(component)) {
        return component as React.ReactNode;
    }

    const props = { ...(component.props || {}) };
    const children = renderDashComponent(props.children);
    delete props.children;

    if (props.id !== null && typeof props.id === "object" && !Array.isArray(props.id)) {
        props.id = stringifyId(props.id);
    }

    const allProps = {
        ...props,
        loading_state: { is_loading: false },
        setProps: () => null,
    };
    const element = resolveDashComponent(component) as React.ComponentType<typeof allProps>;

    const rendered = Array.isArray(children)
        ? createElement(element, allProps, ...children)
        : createElement(element, allProps, children);
    return index === null ? rendered : createElement(React.Fragment, { key: index }, rendered);
};

export const renderDashComponents = (
    props: Record<string, unknown>,
    propsToRender: string[]
): Record<string, unknown> => {
    for (let i = 0; i < propsToRender.length; i++) {
        const key = propsToRender[i];
        if (Object.prototype.hasOwnProperty.call(props, key)) {
            props[key] = renderDashComponent(props[key]);
        }
    }

    return props;
};

export const newRenderDashComponent = (
    component: unknown,
    index?: number | null,
    basePath?: unknown[]
): React.ReactNode => {
    if (!isDash3() || isEmpty(basePath) || !basePath) {
        return renderDashComponent(component, index);
    }
    // Nothing to render.
    if (isNil(component) || isEmpty(component)) {
        return null;
    }
    // Simple stuff such as strings.
    if (isSimpleComponent(component)) {
        return component as React.ReactNode;
    }
    // Array of stuff.
    if (Array.isArray(component)) {
        return component.map((item, i) => newRenderDashComponent(item, i, [...(basePath || []), i, "props"]));
    }
    // Merge props.
    const allProps = {
        component,
        componentPath: [...(basePath || [])],
    };
    // Render the component.
    const ExternalWrapper = (window as unknown as WindowWithDash).dash_component_api
        .ExternalWrapper as React.ComponentType<typeof allProps>;
    const rendered = createElement(ExternalWrapper, allProps);
    return index === null || index === undefined ? rendered : createElement(React.Fragment, { key: index }, rendered);
};

export const newRenderDashComponents = (
    props: Record<string, unknown>,
    propsToRender: string[],
    basePath: unknown[] = []
) => {
    const newProps = { ...props };
    if (!isDash3() || isEmpty(basePath)) {
        return renderDashComponents(newProps, propsToRender);
    }
    for (let i = 0; i < propsToRender.length; i++) {
        const key = propsToRender[i];
        if (Object.prototype.hasOwnProperty.call(newProps, key)) {
            newProps[key] = newRenderDashComponent(newProps[key], null, [...basePath, "props", key]);
        }
    }
    return newProps;
};

/** Apply persistence settings based on React version */
export const setPersistence = <P>(
    Component: React.ComponentType<P> & { defaultProps?: unknown; dashPersistence?: unknown },
    props: string[] = ["value"]
): void => {
    const persistence = { persisted_props: props, persistence_type: "local" };

    if (parseFloat(React.version.substring(0, React.version.lastIndexOf("."))) < 18.3) {
        (Component as unknown as { defaultProps?: typeof persistence }).defaultProps = persistence;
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

/** Get whether the current component or any component below it has a pending callback. */
export const getLoadingStateTree = (loading_state?: DashBaseProps["loading_state"]): boolean => {
    if (!isDash3()) {
        return loading_state?.is_loading ?? false;
    }

    const context = (window as unknown as WindowWithDash).dash_component_api.useDashContext();
    if (!context.useSelector) {
        return context.useLoading();
    }

    const ownPath = JSON.stringify(context.componentPath);
    const pathPrefix = ownPath === "[]" ? "[" : ownPath.slice(0, -1) + ",";
    return context.useSelector((state) =>
        Object.entries(state.loading || {}).some(
            ([path, pendingCallbacks]) =>
                (path === ownPath || path.startsWith(pathPrefix)) &&
                Array.isArray(pendingCallbacks) &&
                pendingCallbacks.length > 0
        )
    );
};

/** Get layout information for a child component */
export const getChildLayout = (child: {
    props?: { componentPath?: unknown; _dashprivate_layout?: { type: unknown; props: unknown } };
}): { type: unknown; props: unknown; namespace?: string } => {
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

/** Get the serialized props for the component at the current Dash layout path. */
export const getLayoutProps = (
    componentPath: unknown[],
    legacyLayout?: { props?: Record<string, unknown> }
): Record<string, unknown> => {
    if (isDash3()) {
        const layout = (window as unknown as WindowWithDash).dash_component_api.getLayout(componentPath);
        return (layout?.props as Record<string, unknown>) || {};
    }
    return legacyLayout?.props || {};
};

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
