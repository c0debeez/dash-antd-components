import React, { useCallback } from "react";
import AntdSteps from "antd/es/steps";
import AntdTooltip from "antd/es/tooltip";
import { StepsProps } from "props/navigation";
import { cleanAntdProps, normalizeItemSlots, renderDashSlotAtPath } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

/** Steps */
const Steps = (props: StepsProps) => {
    const {
        clickable = false,
        items,
        iconRender,
        progressDot,
        classNames,
        styles,
        loading_state,
        n_changes,
        setProps,
        ...antdProps
    } = props;
    const componentPath = getContextPath();
    const normalizedItems = normalizeItemSlots(
        items,
        ["title", "description", "content", "icon", "subTitle"],
        [...componentPath, "props", "items"]
    );
    const Component = AntdSteps as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const functionContext = {
        component: "Steps",
        id: antdProps.id,
        props: antdProps,
        components: {
            Tooltip: AntdTooltip,
        },
    };
    const resolvedIconRender = resolveProp(iconRender, functionContext) as React.ComponentProps<
        typeof AntdSteps
    >["iconRender"];
    const resolvedProgressDot = resolveProp(progressDot, functionContext) as React.ComponentProps<
        typeof AntdSteps
    >["progressDot"];
    const resolvedClassNames = resolveProp(classNames, functionContext) as React.ComponentProps<
        typeof AntdSteps
    >["classNames"];
    const resolvedStyles = resolveProp(styles, functionContext) as React.ComponentProps<typeof AntdSteps>["styles"];
    const onChange = useCallback(
        (current: number) => setProps?.({ current, n_changes: (n_changes || 0) + 1 }),
        [n_changes, setProps]
    );

    return (
        <Component
            {...cleanAntdProps(antdProps as unknown as Record<string, unknown>)}
            items={normalizedItems}
            iconRender={
                resolvedIconRender
                    ? (index, info) => renderDashSlotAtPath(resolvedIconRender(index, info), ["iconRender", index])
                    : undefined
            }
            progressDot={
                typeof resolvedProgressDot === "function"
                    ? (iconDot, info) =>
                          renderDashSlotAtPath(resolvedProgressDot(iconDot, info), ["progressDot", info.index])
                    : resolvedProgressDot
            }
            classNames={resolvedClassNames}
            styles={resolvedStyles}
            onChange={clickable ? onChange : undefined}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Steps;
