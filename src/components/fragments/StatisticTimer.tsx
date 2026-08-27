import React from "react";
import AntdStatistic from "antd/es/statistic";
import { StatisticTimerProps } from "props/dataDisplay/StatisticTimer";
import { getLoadingState } from "utils/dash3";
import { renderDashSlot, resolveAntdProps } from "utils/antd";

const StatisticTimer = (props: StatisticTimerProps) => {
    const { loading_state, n_finish, prefix, setProps, suffix, title } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    delete resolved.n_finish;
    return (
        <AntdStatistic.Timer
            {...(resolved as unknown as React.ComponentProps<typeof AntdStatistic.Timer>)}
            title={renderDashSlot(title)}
            prefix={renderDashSlot(prefix)}
            suffix={renderDashSlot(suffix)}
            onFinish={() => setProps?.({ n_finish: (n_finish || 0) + 1 })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};
export default StatisticTimer;
