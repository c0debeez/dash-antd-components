import React from "react";
import { BadgeProps } from "props/dataDisplay/Badge";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyBadge = React.lazy(() => import(/* webpackChunkName: "async-display" */ "../../fragments/Badge"));

/** Badge */
const Badge = (props: BadgeProps) => (
    <AsyncBoundary
        componentName="Badge"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyBadge {...props} />
    </AsyncBoundary>
);

export default Badge;
