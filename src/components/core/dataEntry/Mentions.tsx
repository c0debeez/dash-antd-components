import React from "react";
import { MentionsProps } from "props/dataEntry/Mentions";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyMentions = React.lazy(
    () => import(/* webpackChunkName: "async-mentions" */ "../../fragments/async/dataEntry/Mentions")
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
