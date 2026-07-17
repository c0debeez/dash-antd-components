import React from "react";
import AntdCard from "antd/es/card";
import { CardMetaProps } from "props/dataDisplay";
import { cleanAntdProps, renderDashSlot } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const CardMeta = (props: CardMetaProps) => (
    <AntdCard.Meta
        {...(cleanAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<typeof AntdCard.Meta>)}
        avatar={renderDashSlot(props.avatar)}
        title={renderDashSlot(props.title)}
        description={renderDashSlot(props.description)}
        data-dash-is-loading={getLoadingState(props.loading_state) || undefined}
    />
);
export default CardMeta;
