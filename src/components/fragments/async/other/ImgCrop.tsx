import React from "react";
import AntdImgCrop from "antd-img-crop";
import { ImgCropProps } from "props/other";
import { renderDashSlot, resolveAntdProps, withDefaultConfigProvider } from "utils/antd";
import { getContextPath } from "utils/dash3";

/** ImgCrop runtime implementation loaded with the form and upload component family. */
const ImgCrop = ({ children, n_modal_cancel, n_modal_ok, setProps, ...props }: ImgCropProps) => {
    const componentPath = getContextPath();
    const resolved = resolveAntdProps(props as Record<string, unknown>, componentPath);

    return withDefaultConfigProvider(
        <AntdImgCrop
            {...resolved}
            onModalCancel={() => setProps?.({ n_modal_cancel: (n_modal_cancel || 0) + 1 })}
            onModalOk={() => setProps?.({ n_modal_ok: (n_modal_ok || 0) + 1 })}
        >
            {renderDashSlot(children) as React.ReactElement}
        </AntdImgCrop>
    );
};

export default ImgCrop;
