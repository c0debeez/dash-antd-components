import React from "react";
import AntdWatermark from "antd/es/watermark";
import { WatermarkProps } from "props/feedback";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Watermark */
const Watermark = (props: WatermarkProps) => {
    const { children, loading_state, n_remove, setProps } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const Component = AntdWatermark as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolved}
            onRemove={() => setProps?.({ n_remove: (n_remove || 0) + 1 })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default Watermark;
