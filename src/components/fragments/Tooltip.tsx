import React from "react";
import AntdTooltip from "antd/es/tooltip";
import { TooltipProps } from "props/dataDisplay";
import { getLoadingState } from "utils/dash3";
import { renderDashSlot, renderRefableChild, resolveAntdProps } from "utils/antd";

/** Tooltip */
const Tooltip = (props: TooltipProps) => {
    const { children, loading_state, n_open_changes, open, setProps, title } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    return (
        <AntdTooltip
            {...(resolved as React.ComponentProps<typeof AntdTooltip>)}
            title={renderDashSlot(title)}
            open={open}
            onOpenChange={(nextOpen) => setProps?.({ open: nextOpen, n_open_changes: (n_open_changes || 0) + 1 })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderRefableChild(children)}
        </AntdTooltip>
    );
};

export default Tooltip;
