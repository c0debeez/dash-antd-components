import React from "react";
import { MentionsOptionProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyMentionsOption = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/MentionsOption")
);

/** Mentions.Option */
const MentionsOption = (props: MentionsOptionProps) => (
    <AsyncBoundary
        componentName="MentionsOption"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyMentionsOption {...props} />
    </AsyncBoundary>
);

export default MentionsOption;
