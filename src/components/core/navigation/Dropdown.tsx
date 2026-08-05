import React from "react";
import { DropdownProps } from "props/dropdown";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyDropdown = React.lazy(() => import(/* webpackChunkName: "async-menu" */ "../../fragments/Dropdown"));

/** Dropdown */
const Dropdown = (props: DropdownProps) => (
    <AsyncBoundary
        componentName="Dropdown"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyDropdown {...props} />
    </AsyncBoundary>
);

export default Dropdown;
