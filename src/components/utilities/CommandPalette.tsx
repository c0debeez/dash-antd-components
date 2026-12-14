import React from "react";
import type { CommandPaletteProps } from "props/utilities/CommandPalette";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyCommandPalette = React.lazy(
    () => import(/* webpackChunkName: "async-utilities" */ "../fragments/CommandPalette")
);

/** Search and select commands with an inline input or modal dialog. */
const CommandPalette = (props: CommandPaletteProps) => (
    <AsyncBoundary
        componentName="CommandPalette"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyCommandPalette {...props} />
    </AsyncBoundary>
);

export default CommandPalette;
