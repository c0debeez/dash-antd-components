import React, { useState } from "react";
import { BorderBeamProps } from "props/other";
import { renderDashSlot } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyBorderBeam = React.lazy(
    () => import(/* webpackChunkName: "async-form-controls" */ "../../fragments/async/dataEntry/BorderBeam")
);

/** BorderBeam */
const BorderBeam = (props: BorderBeamProps) => {
    const [host, setHost] = useState<HTMLDivElement | null>(null);
    const isLoading = getLoadingState(props.loading_state) || undefined;
    const hostAttributes = Object.fromEntries(
        Object.entries(props).filter(([name]) => name.startsWith("data-") || name.startsWith("aria-"))
    );

    // Keep Dash children mounted while the decorative runtime loads.
    return (
        <div
            {...hostAttributes}
            ref={setHost}
            id={props.id}
            className="group"
            data-dac-border-beam-host
            data-dash-is-loading={isLoading}
            role={props.role}
            dir={props.dir}
            lang={props.lang}
            tabIndex={props.tabIndex}
            hidden={props.hidden}
            style={{ position: "relative" }}
        >
            {renderDashSlot(props.children)}
            {host && (
                <AsyncBoundary componentName="BorderBeam" group="other" fallback={null}>
                    <LazyBorderBeam {...props} host={host} />
                </AsyncBoundary>
            )}
        </div>
    );
};

export default BorderBeam;
