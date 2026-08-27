import React from "react";
import AntdPopover from "antd/es/popover";
import { PopoverProps } from "props/dataDisplay/Popover";
import { getLoadingState } from "utils/dash3";
import { renderDashSlot, renderRefableChild, resolveAntdProps } from "utils/antd";

/** Popover */
const Popover = (props: PopoverProps) => {
    const { children, content, loading_state, open, setProps, title } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    return (
        <AntdPopover
            {...(resolved as React.ComponentProps<typeof AntdPopover>)}
            title={renderDashSlot(title)}
            content={renderDashSlot(content)}
            open={open}
            onOpenChange={(nextOpen) => setProps?.({ open: nextOpen })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderRefableChild(children)}
        </AntdPopover>
    );
};

export default Popover;
