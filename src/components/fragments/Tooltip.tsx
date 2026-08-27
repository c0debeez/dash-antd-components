import React from "react";
import AntdTooltip from "antd/es/tooltip";
import { TooltipProps } from "props/dataDisplay/Tooltip";
import { getLoadingState } from "utils/dash3";
import { renderDashSlot, renderRefableChild, resolveAntdProps } from "utils/antd";

/** Tooltip */
const Tooltip = (props: TooltipProps) => {
    const { children, loading_state, open, setProps, title } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    return (
        <AntdTooltip
            {...(resolved as React.ComponentProps<typeof AntdTooltip>)}
            title={renderDashSlot(title)}
            open={open}
            onOpenChange={(nextOpen) => setProps?.({ open: nextOpen })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderRefableChild(children)}
        </AntdTooltip>
    );
};

export default Tooltip;
