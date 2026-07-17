import React from "react";
import AntdStatistic from "antd/es/statistic";
import { StatisticTimerProps } from "props/dataDisplay";
import { getLoadingState } from "utils/dash3";
import { renderDashSlot, resolveAntdProps } from "utils/antd";

const StatisticTimer = (props: StatisticTimerProps) => {
    const { loading_state, n_changes, n_finishes, prefix, setProps, suffix, title } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    return (
        <AntdStatistic.Timer
            {...(resolved as unknown as React.ComponentProps<typeof AntdStatistic.Timer>)}
            title={renderDashSlot(title)}
            prefix={renderDashSlot(prefix)}
            suffix={renderDashSlot(suffix)}
            onChange={(value) => setProps?.({ value, n_changes: (n_changes || 0) + 1 })}
            onFinish={() => setProps?.({ n_finishes: (n_finishes || 0) + 1 })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};
export default StatisticTimer;
