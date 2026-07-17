import React from "react";
import { InputSearchProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyInputSearch = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/InputSearch")
);

/** Input.Search */
const InputSearch = (props: InputSearchProps) => (
    <AsyncBoundary
        componentName="InputSearch"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyInputSearch {...props} />
    </AsyncBoundary>
);

export default InputSearch;
