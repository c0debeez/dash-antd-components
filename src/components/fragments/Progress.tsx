import React, { useEffect, useRef } from "react";
import AntdProgress from "antd/es/progress";
import { ProgressProps } from "props/feedback";
import { resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Progress */
const Progress = (props: ProgressProps) => {
    const { loading_state } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const { format, percent, rounding, steps, ...progressProps } = resolved;
    const progressRef = useRef<HTMLDivElement>(null);
    const Component = AntdProgress as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    const stepCount = typeof steps === "number" ? steps : Number((steps as Record<string, unknown> | undefined)?.count);
    const usesCustomRounding =
        typeof rounding === "function" && typeof percent === "number" && Number.isFinite(stepCount) && stepCount > 0;
    const roundedPercent = usesCustomRounding
        ? (Number(rounding(stepCount * (Number(percent) / 100))) / stepCount) * 100
        : percent;
    const resolvedFormat =
        usesCustomRounding && typeof format === "function"
            ? () => format(percent, (resolved.success as Record<string, unknown> | undefined)?.percent)
            : usesCustomRounding
              ? () => `${percent}%`
              : format;

    useEffect(() => {
        if (usesCustomRounding && progressRef.current && typeof percent === "number") {
            progressRef.current.setAttribute("aria-valuenow", String(percent));
        }
    }, [percent, usesCustomRounding]);

    return (
        <Component
            {...progressProps}
            ref={progressRef}
            percent={roundedPercent}
            steps={steps}
            format={resolvedFormat}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Progress;
