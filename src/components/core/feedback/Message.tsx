import React from "react";
import { MessageProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyMessage = React.lazy(() => import(/* webpackChunkName: "async-overlay" */ "../../fragments/Message"));

/** Message */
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
