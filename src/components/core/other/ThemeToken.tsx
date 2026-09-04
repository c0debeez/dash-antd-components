import React from "react";
import { ThemeTokenProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyThemeToken = React.lazy(() => import(/* webpackChunkName: "async-other" */ "../../fragments/ThemeToken"));

/** Exposes theme.useToken as Dash state. */
const ThemeToken = (props: ThemeTokenProps) => (
    <AsyncBoundary
        componentName="ThemeToken"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyThemeToken {...props} />
    </AsyncBoundary>
);

export default ThemeToken;
