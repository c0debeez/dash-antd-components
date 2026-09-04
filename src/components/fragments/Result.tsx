import React from "react";
import AntdResult from "antd/es/result";
import { ResultProps } from "props/feedback";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Result */
const Result = (props: ResultProps) => {
    const { children, extra, icon, loading_state, subTitle, title } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const Component = AntdResult as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolved}
            title={renderDashSlot(title)}
            subTitle={renderDashSlot(subTitle)}
            extra={renderDashSlot(extra)}
            icon={renderDashSlot(icon)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default Result;
