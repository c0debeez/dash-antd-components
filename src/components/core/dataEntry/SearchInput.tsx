import React from "react";
import { SearchInputProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazySearchInput = React.lazy(
    () => import(/* webpackChunkName: "async-form-controls" */ "../../fragments/async/dataEntry/SearchInput")
);

/** Input.Search */
const SearchInput = (props: SearchInputProps) => (
    <AsyncBoundary
        componentName="SearchInput"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySearchInput {...props} />
    </AsyncBoundary>
);

export default SearchInput;
