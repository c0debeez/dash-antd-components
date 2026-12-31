import React from "react";
import AntdProgress from "antd/es/progress";
import { ProgressProps } from "props/feedback";
import { resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Progress */
const Progress = (props: ProgressProps) => {
    const { loading_state } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const { format, percent, rounding, steps, ...progressProps } = resolved;
    const Component = AntdProgress as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    // AntD 6.7 forwards rounding to the DOM. Adapt the painted steps only, not the completion state.
    const stepCount = typeof steps === "number" ? steps : Number((steps as Record<string, unknown> | undefined)?.count);
    let displayPercent = percent;
    let displayFormat = format;
    if (typeof rounding === "function" && typeof percent === "number" && Number.isFinite(stepCount) && stepCount > 0) {
        const rawSteps = Number.isInteger(percent) ? (stepCount * percent) / 100 : stepCount * (percent / 100);
        const rounded = rounding(rawSteps);
        if (Number.isFinite(rounded)) {
            displayPercent = (rounded / stepCount) * 100;
            const successPercent = props.success?.percent;
            progressProps.status ??= (successPercent ?? percent) >= 100 ? "success" : "normal";
            progressProps["aria-valuenow"] = percent;
            displayFormat = typeof format === "function" ? () => format(percent, successPercent) : () => `${percent}%`;
        }
    }

    return (
        <Component
            {...progressProps}
            percent={displayPercent}
            steps={steps}
            format={displayFormat}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Progress;
