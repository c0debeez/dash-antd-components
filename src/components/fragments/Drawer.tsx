import React from "react";
import AntdDrawer from "antd/es/drawer";
import { DrawerProps } from "props/antd";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { isPlainObject } from "utils/funcs";
import { getLoadingState } from "utils/dash3";

/** Drawer */
const Drawer = (props: DrawerProps) => {
    const {
        children,
        closeIcon,
        extra,
        footer,
        loading_state,
        n_closes,
        n_open_changes,
        n_resize_ends,
        n_resize_starts,
        n_resizes,
        open,
        resizable,
        setProps,
        title,
    } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const resizeConfig = isPlainObject(resizable) ? resizable : {};
    const Component = AntdDrawer as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolved}
            open={open}
            title={renderDashSlot(title)}
            extra={renderDashSlot(extra)}
            footer={renderDashSlot(footer)}
            closeIcon={renderDashSlot(closeIcon)}
            resizable={
                isPlainObject(resizable)
                    ? {
                          ...resizeConfig,
                          onResize: (drawerSize: number) => setProps?.({ drawerSize, n_resizes: (n_resizes || 0) + 1 }),
                          onResizeStart: () => setProps?.({ n_resize_starts: (n_resize_starts || 0) + 1 }),
                          onResizeEnd: () => setProps?.({ n_resize_ends: (n_resize_ends || 0) + 1 }),
                      }
                    : resizable
                      ? {
                            onResize: (drawerSize: number) =>
                                setProps?.({ drawerSize, n_resizes: (n_resizes || 0) + 1 }),
                            onResizeStart: () => setProps?.({ n_resize_starts: (n_resize_starts || 0) + 1 }),
                            onResizeEnd: () => setProps?.({ n_resize_ends: (n_resize_ends || 0) + 1 }),
                        }
                      : false
            }
            onClose={() =>
                setProps?.({ open: false, n_closes: (n_closes || 0) + 1, n_open_changes: (n_open_changes || 0) + 1 })
            }
            afterOpenChange={(nextOpen: boolean) => {
                if (nextOpen !== open) setProps?.({ open: nextOpen, n_open_changes: (n_open_changes || 0) + 1 });
            }}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default Drawer;
