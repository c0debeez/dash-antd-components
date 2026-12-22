import React from "react";
import AntdAlert from "antd/es/alert";
import { AlertProps } from "props/feedback";
import { renderDashSlotAtPath, resolveAntdProps } from "utils/antd";
import { isPlainObject } from "utils/funcs";
import { getContextPath, getLoadingState } from "utils/dash3";

/** Alert */
const Alert = (props: AlertProps) => {
    const { action, description, icon, loading_state, n_after_close, n_close, setProps, title } = props;
    const componentPath = getContextPath();
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>, componentPath);
    const resolvedClosable = resolved.closable;
    const closeConfig = isPlainObject(resolvedClosable) ? resolvedClosable : {};
    const Component = AntdAlert as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolved}
            title={renderDashSlotAtPath(title, [...componentPath, "props", "title"])}
            description={renderDashSlotAtPath(description, [...componentPath, "props", "description"])}
            action={renderDashSlotAtPath(action, [...componentPath, "props", "action"])}
            icon={renderDashSlotAtPath(icon, [...componentPath, "props", "icon"])}
            closable={
                isPlainObject(resolvedClosable)
                    ? {
                          ...closeConfig,
                          closeIcon: renderDashSlotAtPath(closeConfig.closeIcon as React.ReactNode, [
                              ...componentPath,
                              "props",
                              "closable",
                              "closeIcon",
                          ]),
                          onClose: () => setProps?.({ n_close: (n_close || 0) + 1 }),
                          afterClose: () => setProps?.({ n_after_close: (n_after_close || 0) + 1 }),
                      }
                    : resolvedClosable
                      ? {
                            onClose: () => setProps?.({ n_close: (n_close || 0) + 1 }),
                            afterClose: () => setProps?.({ n_after_close: (n_after_close || 0) + 1 }),
                        }
                      : false
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Alert;
