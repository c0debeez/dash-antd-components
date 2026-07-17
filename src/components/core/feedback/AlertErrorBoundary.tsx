import React from "react";
import { AlertErrorBoundaryProps } from "props/antd";
import AlertErrorBoundaryComponent from "../../fragments/AlertErrorBoundary";

/** Ant Design Alert.ErrorBoundary adapted for Dash children. */
const AlertErrorBoundary = (props: AlertErrorBoundaryProps) => <AlertErrorBoundaryComponent {...props} />;

export default AlertErrorBoundary;
