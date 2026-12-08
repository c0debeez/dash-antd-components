import React, { useLayoutEffect, useRef } from "react";
import AntdTooltip, { type TooltipRef } from "antd/es/tooltip";
import { TooltipProps } from "props/dataDisplay/Tooltip";
import { getLoadingState } from "utils/dash3";
import { renderDashSlot, renderRefableChild, resolveAntdProps } from "utils/antd";

/** Tooltip */
const Tooltip = (props: TooltipProps) => {
    const { children, forceAlign, loading_state, open, setProps, title } = props;
    const ref = useRef<TooltipRef>(null);
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    delete resolved.forceAlign;
    useLayoutEffect(() => {
        if (forceAlign !== undefined) ref.current?.forceAlign();
    }, [forceAlign]);
    return (
        <AntdTooltip
            {...(resolved as React.ComponentProps<typeof AntdTooltip>)}
            ref={ref}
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
