import React from "react";

// Dependencies must create elements with Dash's runtime React, including its ref semantics.
export const jsx = (type: React.ElementType, props: Record<string, unknown> | null, key?: React.Key) =>
    React.createElement(type, key === undefined ? props : { ...props, key });

export const jsxs = jsx;
export const jsxDEV = jsx;
export const Fragment = React.Fragment;
