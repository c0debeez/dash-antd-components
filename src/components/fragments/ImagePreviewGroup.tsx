import React from "react";
import AntdImage from "antd/es/image";
import { ImagePreviewGroupProps } from "props/dataDisplay";
import { cleanAntdProps, renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const ImagePreviewGroup = (props: ImagePreviewGroupProps) => {
    const { children, current, loading_state, n_changes, n_open_changes, open, preview, setProps } = props;
    const resolvedPreview =
        typeof preview === "object" && preview !== null
            ? (resolveAntdProps({ preview } as Record<string, unknown>).preview as Record<string, unknown>)
            : {};
    const previewConfig =
        preview === false
            ? false
            : {
                  ...resolvedPreview,
                  current,
                  open,
                  onChange: (nextCurrent: number) =>
                      setProps?.({ current: nextCurrent, n_changes: (n_changes || 0) + 1 }),
                  onOpenChange: (nextOpen: boolean) =>
                      setProps?.({ open: nextOpen, n_open_changes: (n_open_changes || 0) + 1 }),
              };
    return (
        <AntdImage.PreviewGroup
            {...(cleanAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
                typeof AntdImage.PreviewGroup
            >)}
            preview={previewConfig}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </AntdImage.PreviewGroup>
    );
};
export default ImagePreviewGroup;
