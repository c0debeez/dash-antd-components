import React from "react";
import { Meta as AntdListItemMeta } from "antd/es/list/Item";
import { ListItemMetaProps } from "props/list";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const ListItemMeta = (props: ListItemMetaProps) => {
    const { avatar, children, description, loading_state, title } = props;

    return (
        <AntdListItemMeta
            {...(resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
                typeof AntdListItemMeta
            >)}
            avatar={renderDashSlot(avatar)}
            description={renderDashSlot(description)}
            title={renderDashSlot(title)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </AntdListItemMeta>
    );
};

export default ListItemMeta;
