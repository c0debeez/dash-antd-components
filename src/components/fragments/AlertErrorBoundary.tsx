import React from "react";
import AntdAlert from "antd/es/alert";
import { AlertErrorBoundaryProps } from "props/feedback";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Alert error boundary */
const AlertErrorBoundary = (props: AlertErrorBoundaryProps) => {
    const { children, description, loading_state, title } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const Component = AntdAlert.ErrorBoundary as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    return (
        <Component
            {...resolved}
            title={renderDashSlot(title)}
            description={renderDashSlot(description)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default AlertErrorBoundary;
