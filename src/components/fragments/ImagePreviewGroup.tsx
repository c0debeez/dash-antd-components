import React from "react";
import AntdImage from "antd/es/image";
import { ImagePreviewGroupProps } from "props/dataDisplay/ImagePreviewGroup";
import { cleanAntdProps, renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { ImagePreviewContext } from "./imagePreviewContext";

const ImagePreviewGroup = (props: ImagePreviewGroupProps) => {
    const { children, current, loading_state, open, preview, setProps } = props;
    const group = React.useMemo<NonNullable<React.ContextType<typeof ImagePreviewContext>>>(
        () => ({ thumbnails: new Map() }),
        []
    );
    const onOpenChange = (nextOpen: boolean) => {
        // rc-image reports the previous index on thumbnail open and skips onChange.
        const id = group.active;
        group.active = undefined;
        const thumbnail = id && group.thumbnails.get(id);
        if (!nextOpen || !thumbnail || !thumbnail.enabled) {
            setProps?.({ open: nextOpen });
            return;
        }
        const index = props.items
            ? props.items.findIndex((item) => (typeof item === "string" ? item : item.src) === thumbnail.src)
            : Array.from(group.thumbnails)
                  .filter(([, item]) => item.enabled)
                  .findIndex(([key]) => key === id);
        setProps?.({ open: true, current: Math.max(0, index) });
    };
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
                  onOpenChange,
              };
    return (
        <AntdImage.PreviewGroup
            {...(antdProps as React.ComponentProps<typeof AntdImage.PreviewGroup>)}
            preview={previewConfig}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            <ImagePreviewContext.Provider value={group}>{renderDashSlot(children)}</ImagePreviewContext.Provider>
        </AntdImage.PreviewGroup>
    );
};
export default ImagePreviewGroup;
