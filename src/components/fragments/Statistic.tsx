import React from "react";
import AntdStatistic from "antd/es/statistic";
import { StatisticProps } from "props/dataDisplay/Statistic";
import { getLoadingState } from "utils/dash3";
import { renderDashSlot, resolveAntdProps } from "utils/antd";

/** Statistic */
const Statistic = (props: StatisticProps) => {
    const { loading_state, prefix, suffix, title, value } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const renderedValue = renderDashSlot(value);
    const hasValueNode = React.isValidElement(renderedValue) || Array.isArray(renderedValue);

    return (
        <AntdStatistic
            {...(resolved as React.ComponentProps<typeof AntdStatistic>)}
            title={renderDashSlot(title)}
            prefix={renderDashSlot(prefix)}
            suffix={renderDashSlot(suffix)}
            value={hasValueNode ? 0 : (renderedValue as string | number)}
            formatter={
                hasValueNode
                    ? () => renderedValue
                    : (resolved.formatter as React.ComponentProps<typeof AntdStatistic>["formatter"])
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Statistic;
