import React from "react";
import AntdBorderBeam from "antd/es/border-beam";
import { BorderBeamProps } from "props/other";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** BorderBeam */
const BorderBeam = (props: BorderBeamProps) => {
    const { children, loading_state } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const Component = AntdBorderBeam as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const isLoading = getLoadingState(loading_state) || undefined;

    return (
        <Component {...resolved}>
            <div
                className="group"
                data-dac-border-beam-host
                data-dash-is-loading={isLoading}
                style={{ position: "relative" }}
            >
                {renderDashSlot(children)}
            </div>
        </Component>
    );
};

export default BorderBeam;
