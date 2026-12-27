import React from "react";

type CreateElement = (
    type: React.ElementType,
    props: Record<string, unknown> | null,
    key?: React.Key
) => React.ReactElement;
const host =
    typeof window === "undefined"
        ? undefined
        : (window as Window & { ReactJSXRuntime?: { jsx: CreateElement; jsxs: CreateElement } }).ReactJSXRuntime;

export const jsx: CreateElement = (type, props, key) => {
    // Dash's shim spreads arrays and drops null children. Preserve dynamic lists and explicit nulls.
    if (host && !Array.isArray(props?.children) && props?.children !== null) return host.jsx(type, props, key);
    return React.createElement(type, key === undefined ? props : { ...props, key });
};

export const jsxs = (type: React.ElementType, props: Record<string, unknown> | null, key?: React.Key) => {
    if (host && Array.isArray(props?.children)) return host.jsxs(type, props, key);
    const { children, ...config } = props ?? {};
    if (key !== undefined) config.key = key;
    // Preserve dynamic child arrays while passing static JSX siblings separately.
    return Array.isArray(children)
        ? React.createElement(type, config, ...children)
        : React.createElement(type, config, children as React.ReactNode);
};

export const jsxDEV = (
    type: React.ElementType,
    props: Record<string, unknown> | null,
    key?: React.Key,
    isStaticChildren = false
) => (isStaticChildren ? jsxs : jsx)(type, props, key);
export const Fragment = React.Fragment;
