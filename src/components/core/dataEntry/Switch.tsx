import React from "react";
import { SwitchProps } from "props/dataEntry/Switch";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazySwitch = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/Switch")
);

/** Switch */
const Switch = (props: SwitchProps) => (
    <AsyncBoundary
        componentName="Switch"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySwitch {...props} />
    </AsyncBoundary>
);

export default Switch;
