import React from "react";
import AntdListItem from "antd/es/list/Item";
import { ListItemProps } from "props/list";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const ListItem = (props: ListItemProps) => {
    const { actions, children, extra, loading_state, n_clicks, setProps } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);

    return (
        <AntdListItem
            {...(resolved as React.ComponentProps<typeof AntdListItem>)}
            actions={React.Children.toArray(renderDashSlot(actions))}
            extra={renderDashSlot(extra)}
            onClick={() => setProps?.({ n_clicks: (n_clicks || 0) + 1 })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </AntdListItem>
    );
};

export default ListItem;
