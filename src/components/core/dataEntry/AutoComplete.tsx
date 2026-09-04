import React from "react";
import { AutoCompleteProps } from "props/dataEntry/AutoComplete";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyAutoComplete = React.lazy(
    () => import(/* webpackChunkName: "async-select" */ "../../fragments/async/dataEntry/AutoComplete")
);

/** AutoComplete */
const AutoComplete = (props: AutoCompleteProps) => (
    <AsyncBoundary
        componentName="AutoComplete"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAutoComplete {...props} />
    </AsyncBoundary>
);

export default AutoComplete;
