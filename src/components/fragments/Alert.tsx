import React from "react";
import AntdAlert from "antd/es/alert";
import { AlertProps } from "props/antd";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { isPlainObject } from "utils/funcs";
import { getLoadingState } from "utils/dash3";

/** Alert */
const Alert = (props: AlertProps) => {
    const { action, description, icon, loading_state, n_after_closes, n_closes, setProps, title } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const resolvedClosable = resolved.closable;
    const closeConfig = isPlainObject(resolvedClosable) ? resolvedClosable : {};
    const Component = AntdAlert as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolved}
            title={renderDashSlot(title)}
            description={renderDashSlot(description)}
            action={renderDashSlot(action)}
            icon={renderDashSlot(icon)}
            closable={
                isPlainObject(resolvedClosable)
                    ? {
                          ...closeConfig,
                          closeIcon: renderDashSlot(closeConfig.closeIcon as React.ReactNode),
                          onClose: () => setProps?.({ n_closes: (n_closes || 0) + 1 }),
                          afterClose: () => setProps?.({ n_after_closes: (n_after_closes || 0) + 1 }),
                      }
                    : resolvedClosable
                      ? {
                            onClose: () => setProps?.({ n_closes: (n_closes || 0) + 1 }),
                            afterClose: () => setProps?.({ n_after_closes: (n_after_closes || 0) + 1 }),
                        }
                      : false
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(props.children)}
        </Component>
    );
};

export default Alert;
