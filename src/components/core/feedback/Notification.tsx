import React from "react";
import { NotificationProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyNotification = React.lazy(
    () => import(/* webpackChunkName: "async-overlay" */ "../../fragments/Notification")
);

/** Notification */
const Notification = (props: NotificationProps) => (
    <AsyncBoundary
        componentName="Notification"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyNotification {...props} />
    </AsyncBoundary>
);

export default Notification;
