import React from "react";
import { AutoCompleteProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyAutoComplete = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/AutoComplete")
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
