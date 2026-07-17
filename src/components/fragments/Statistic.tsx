import React from "react";
import AntdStatistic from "antd/es/statistic";
import { StatisticProps } from "props/dataDisplay";
import { getLoadingState } from "utils/dash3";
import { renderDashSlot, resolveAntdProps } from "utils/antd";

/** Statistic */
const Statistic = (props: StatisticProps) => {
    const { loading_state, prefix, suffix, title } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    return (
        <AntdStatistic
            {...(resolved as React.ComponentProps<typeof AntdStatistic>)}
            title={renderDashSlot(title)}
            prefix={renderDashSlot(prefix)}
            suffix={renderDashSlot(suffix)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Statistic;
