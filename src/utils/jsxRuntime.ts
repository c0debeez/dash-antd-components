import React from "react";

// Dependencies must create elements with Dash's runtime React, including its ref semantics.
export const jsx = (type: React.ElementType, props: Record<string, unknown> | null, key?: React.Key) =>
    React.createElement(type, key === undefined ? props : { ...props, key });

export const jsxs = (type: React.ElementType, props: Record<string, unknown> | null, key?: React.Key) => {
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
