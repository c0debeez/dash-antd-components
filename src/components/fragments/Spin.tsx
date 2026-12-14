import React from "react";
import AntdSpin from "antd/es/spin";
import { SpinProps } from "props/feedback";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Spin */
const Spin = (props: SpinProps) => {
    const { children, description, indicator, loading_state } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const Component = AntdSpin as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolved}
            indicator={renderDashSlot(indicator) as React.ReactElement}
            description={renderDashSlot(description)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {/* Ant Design treats even null as nested content. */}
            {renderDashSlot(children) ?? undefined}
        </Component>
    );
};

export default Spin;
