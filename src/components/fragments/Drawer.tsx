import React, { useEffect, useRef } from "react";
import AntdDrawer from "antd/es/drawer";
import { DrawerProps } from "props/feedback";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { isPlainObject } from "utils/funcs";
import { getLoadingState } from "utils/dash3";

/** Drawer */
const Drawer = (props: DrawerProps) => {
    const {
        children,
        closeIcon,
        drawerSize,
        extra,
        footer,
        loading_state,
        n_close,
        n_resize_end,
        n_resize_start,
        open,
        setProps,
        title,
    } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const resolvedClosable = resolved.closable;
    const resolvedResizable = resolved.resizable;
    const closeConfig = isPlainObject(resolvedClosable) ? resolvedClosable : {};
    const pendingSizeRef = useRef<number | undefined>(drawerSize);
    const Component = AntdDrawer as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    useEffect(() => {
        pendingSizeRef.current = drawerSize;
    }, [drawerSize]);

    const normalizedResizable = resolvedResizable
        ? {
              onResize: (nextSize: number) => {
                  pendingSizeRef.current = nextSize;
              },
              onResizeStart: () => {
                  setProps?.({ n_resize_start: (n_resize_start || 0) + 1 });
              },
              onResizeEnd: () => {
                  const nextSize = pendingSizeRef.current;
                  setProps?.({
                      ...(typeof nextSize === "number" && nextSize !== drawerSize ? { drawerSize: nextSize } : {}),
                      n_resize_end: (n_resize_end || 0) + 1,
                  });
              },
          }
        : false;

    return (
        <Component
            {...resolved}
            zIndex={resolved.zIndex ?? 1300}
            open={open}
            title={renderDashSlot(title)}
            extra={renderDashSlot(extra)}
            footer={renderDashSlot(footer)}
            closeIcon={renderDashSlot(closeIcon)}
            closable={
                isPlainObject(resolvedClosable)
                    ? {
                          ...closeConfig,
                          closeIcon: renderDashSlot(closeConfig.closeIcon as React.ReactNode),
                      }
                    : resolvedClosable
            }
            resizable={normalizedResizable}
            onClose={() => {
                setProps?.({ open: false, n_close: (n_close || 0) + 1 });
            }}
            afterOpenChange={(nextOpen: boolean) => {
                if (nextOpen !== open) setProps?.({ open: nextOpen });
            }}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default Drawer;
