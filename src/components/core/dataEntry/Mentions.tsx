import React from "react";
import { MentionsProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyMentions = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/Mentions")
);

/** Mentions */
const Mentions = (props: MentionsProps) => (
    <AsyncBoundary
        componentName="Mentions"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyMentions {...props} />
    </AsyncBoundary>
);

export default Mentions;
