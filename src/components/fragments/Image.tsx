import React, { useMemo } from "react";
import AntdImage from "antd/es/image";
import { ImageProps } from "props/dataDisplay/Image";
import { cleanAntdProps, renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { ImagePreviewContext } from "./imagePreviewContext";

/** Image */
const Image = (props: ImageProps) => {
    const { loading_state, n_error, n_load, open, placeholder, preview, setProps } = props;
    const antdProps = cleanAntdProps(props as unknown as Record<string, unknown>);
    delete (antdProps as Record<string, unknown>).open;
    delete (antdProps as Record<string, unknown>).n_error;
    delete (antdProps as Record<string, unknown>).n_load;
    const resolvedPreview = useMemo(() => {
        if (preview === false) return false;

        const resolved =
            typeof preview === "object" && preview !== null
                ? (resolveAntdProps({ preview } as Record<string, unknown>).preview as Record<string, unknown>)
                : {};
        return {
            ...resolved,
            ...(open === undefined ? {} : { open }),
            onOpenChange: (nextOpen: boolean) => setProps?.({ open: nextOpen }),
        };
    }, [open, preview, setProps]);
    const group = React.useContext(ImagePreviewContext);
    const thumbnail = React.useId();
    const src = typeof preview === "object" ? (preview?.src ?? props.src) : props.src;
    React.useLayoutEffect(() => {
        if (!group) return;
        return () => {
            group.thumbnails.delete(thumbnail);
        };
    }, [group, thumbnail]);
    React.useLayoutEffect(() => {
        group?.thumbnails.set(thumbnail, { enabled: preview !== false, src });
    }, [group, thumbnail, preview, src]);
    const activate = () => {
        if (group && preview !== false) group.active = thumbnail;
    };
    return (
        <AntdImage
            {...(antdProps as React.ComponentProps<typeof AntdImage>)}
            preview={resolvedPreview as React.ComponentProps<typeof AntdImage>["preview"]}
            onClickCapture={activate}
            onKeyDownCapture={(event: React.KeyboardEvent) => {
                if (event.key === "Enter" || event.key === " ") activate();
            }}
            placeholder={
                renderDashSlot(placeholder as React.ReactNode) as React.ComponentProps<typeof AntdImage>["placeholder"]
            }
            onError={() => setProps?.({ n_error: (n_error || 0) + 1 })}
            onLoad={() => setProps?.({ n_load: (n_load || 0) + 1 })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Image;
