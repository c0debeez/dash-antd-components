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
    const hostAttributes = Object.fromEntries(
        Object.entries(props).filter(([name]) => name.startsWith("data-") || name.startsWith("aria-"))
    );

    return (
        <Component {...resolved}>
            <div
                {...hostAttributes}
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
                {renderDashSlot(children)}
            </div>
        </Component>
    );
};

export default BorderBeam;
