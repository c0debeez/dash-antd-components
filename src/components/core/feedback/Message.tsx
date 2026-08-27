import React from "react";
import { MessageProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyMessage = React.lazy(() => import(/* webpackChunkName: "async-overlay" */ "../../fragments/Message"));

/** Global feedback message backed by the nearest Ant Design App message instance. */
const Message = (props: MessageProps) => (
    <AsyncBoundary
        componentName="Message"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyMessage {...props} />
    </AsyncBoundary>
);

export default Message;
