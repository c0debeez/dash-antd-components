import React from "react";
import AntdCard from "antd/es/card";
import { CardMetaProps } from "props/dataDisplay/CardMeta";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const CardMeta = (props: CardMetaProps) => {
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    return (
        <AntdCard.Meta
            {...(resolved as React.ComponentProps<typeof AntdCard.Meta>)}
            avatar={renderDashSlot(props.avatar)}
            title={renderDashSlot(props.title)}
            description={renderDashSlot(props.description)}
            data-dash-is-loading={getLoadingState(props.loading_state) || undefined}
        />
    );
};
export default CardMeta;
