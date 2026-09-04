import React from "react";
import { MessageProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyMessage = React.lazy(() => import(/* webpackChunkName: "async-feedback" */ "../../fragments/Message"));

/** Global feedback message backed by the nearest Ant Design App message instance. */
const Message = (props: MessageProps) => (
    <AsyncBoundary
        componentName="Message"
        group="feedback"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyMessage {...props} />
    </AsyncBoundary>
);

export default Message;
