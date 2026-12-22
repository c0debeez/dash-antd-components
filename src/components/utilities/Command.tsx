import React from "react";
import type { CommandProps } from "props/utilities/Command";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyCommand = React.lazy(() => import(/* webpackChunkName: "async-utilities" */ "../fragments/Command"));

/** Search and select commands with an inline input or modal dialog. */
const Command = (props: CommandProps) => (
    <AsyncBoundary
        componentName="Command"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyCommand {...props} />
    </AsyncBoundary>
);

export default Command;
