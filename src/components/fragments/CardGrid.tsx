import React from "react";
import AntdCard from "antd/es/card";
import { CardGridProps } from "props/dataDisplay/CardGrid";
import { cleanAntdProps, renderDashSlot } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const CardGrid = (props: CardGridProps) => (
    <AntdCard.Grid
        {...(cleanAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<typeof AntdCard.Grid>)}
        data-dash-is-loading={getLoadingState(props.loading_state) || undefined}
    >
        {renderDashSlot(props.children)}
    </AntdCard.Grid>
);
export default CardGrid;
