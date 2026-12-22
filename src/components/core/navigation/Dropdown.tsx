import React from "react";
import { DropdownProps } from "props/navigation/Dropdown";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyDropdown = React.lazy(() => import(/* webpackChunkName: "async-navigation" */ "../../fragments/Dropdown"));

/** Dropdown */
const Dropdown = (props: DropdownProps) => (
    <AsyncBoundary
        componentName="Dropdown"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={<>{props.children}</>}
    >
        <LazyDropdown {...props} />
    </AsyncBoundary>
);

export default Dropdown;
