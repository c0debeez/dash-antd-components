import React from "react";
import AntdAlert from "antd/es/alert";
import { AlertErrorBoundaryProps } from "props/feedback";
import { renderDashSlot } from "utils/antd";

/** Alert error boundary */
const AlertErrorBoundary = (props: AlertErrorBoundaryProps) => {
    const { children, description, id, title } = props;
    const Component = AntdAlert.ErrorBoundary as unknown as React.ComponentType<AlertErrorBoundaryProps>;
    return (
        <Component id={id} title={renderDashSlot(title)} description={renderDashSlot(description)}>
            {renderDashSlot(children)}
        </Component>
    );
};

export default AlertErrorBoundary;
