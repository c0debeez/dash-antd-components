import React from "react";
import { SocketIOProps } from "props/extensions/SocketIO";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazySocketIO = React.lazy(
    () => import(/* webpackChunkName: "async-socket-io" */ "../fragments/async/extensions/SocketIO")
);

/** Socket.IO client for bidirectional, event-based Dash applications. */
const SocketIO = (props: SocketIOProps) => (
    <AsyncBoundary
        componentName="SocketIO"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazySocketIO {...props} />
    </AsyncBoundary>
);

export default SocketIO;
