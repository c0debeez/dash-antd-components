import React from "react";
import type { ImgCropProps as AntdImgCropProps } from "antd-img-crop";
import { ImgCropProps } from "props/other";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getContextPath } from "utils/dash3";

// Wrap the native Upload after Dash has checked its JSON props and resolved
// named callbacks. antd-img-crop injects a live beforeUpload into its child.
export const UploadCropContext = React.createContext<Omit<AntdImgCropProps, "children"> | null>(null);

const ImgCrop = ({ children, n_modal_cancel, n_modal_ok, setProps, ...props }: ImgCropProps) => {
    const componentPath = getContextPath();
    const resolved = resolveAntdProps(props as Record<string, unknown>, componentPath);
    const crop = {
        ...resolved,
        onModalCancel: () => setProps?.({ n_modal_cancel: (n_modal_cancel || 0) + 1 }),
        onModalOk: () => setProps?.({ n_modal_ok: (n_modal_ok || 0) + 1 }),
    };

    return <UploadCropContext.Provider value={crop}>{renderDashSlot(children)}</UploadCropContext.Provider>;
};

export default ImgCrop;
