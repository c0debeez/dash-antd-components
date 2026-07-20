import React, { useMemo } from "react";
import AntdImage from "antd/es/image";
import { ImageProps } from "props/dataDisplay";
import { cleanAntdProps, renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Image */
const Image = (props: ImageProps) => {
    const { loading_state, n_errors, n_loads, n_open_changes, open, placeholder, preview, setProps } = props;
    const previewConfig = useMemo(() => {
        if (typeof preview !== "object" || preview === null) return preview;
        const resolved = resolveAntdProps({ preview } as Record<string, unknown>).preview as Record<string, unknown>;
        return {
            ...resolved,
            open,
            onOpenChange: (nextOpen: boolean) =>
                setProps?.({ open: nextOpen, n_open_changes: (n_open_changes || 0) + 1 }),
        };
    }, [n_open_changes, open, preview, setProps]);
    return (
        <AntdImage
            {...(cleanAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<typeof AntdImage>)}
            preview={
                preview === true && open !== undefined
                    ? {
                          open,
                          onOpenChange: (nextOpen) =>
                              setProps?.({ open: nextOpen, n_open_changes: (n_open_changes || 0) + 1 }),
                      }
                    : previewConfig
            }
            placeholder={
                renderDashSlot(placeholder as React.ReactNode) as React.ComponentProps<typeof AntdImage>["placeholder"]
            }
            onError={() => setProps?.({ n_errors: (n_errors || 0) + 1 })}
            onLoad={() => setProps?.({ n_loads: (n_loads || 0) + 1 })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Image;
