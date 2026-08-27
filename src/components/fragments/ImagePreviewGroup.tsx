import React from "react";
import AntdImage from "antd/es/image";
import { ImagePreviewGroupProps } from "props/dataDisplay/ImagePreviewGroup";
import { cleanAntdProps, renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const ImagePreviewGroup = (props: ImagePreviewGroupProps) => {
    const { children, current, loading_state, open, preview, setProps } = props;
    const antdProps = cleanAntdProps(props as unknown as Record<string, unknown>);
    delete (antdProps as Record<string, unknown>).current;
    delete (antdProps as Record<string, unknown>).open;
    const resolvedPreview =
        typeof preview === "object" && preview !== null
            ? (resolveAntdProps({ preview } as Record<string, unknown>).preview as Record<string, unknown>)
            : {};
    const previewConfig =
        preview === false
            ? false
            : {
                  ...resolvedPreview,
                  ...(current === undefined ? {} : { current }),
                  ...(open === undefined ? {} : { open }),
                  onChange: (nextCurrent: number) => setProps?.({ current: nextCurrent }),
                  onOpenChange: (nextOpen: boolean) => setProps?.({ open: nextOpen }),
              };
    return (
        <AntdImage.PreviewGroup
            {...(antdProps as React.ComponentProps<typeof AntdImage.PreviewGroup>)}
            preview={previewConfig}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </AntdImage.PreviewGroup>
    );
};
export default ImagePreviewGroup;
