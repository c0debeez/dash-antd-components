import React from "react";
import { NotificationProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyNotification = React.lazy(
    () => import(/* webpackChunkName: "async-feedback" */ "../../fragments/Notification")
);

/** Notification */
const Notification = (props: NotificationProps) => (
    <AsyncBoundary
        componentName="Notification"
        group="feedback"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyNotification {...props} />
    </AsyncBoundary>
);

export default Notification;
