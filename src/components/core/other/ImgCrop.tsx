import React from "react";
import AntdImgCrop from "antd-img-crop";
import { ImgCropProps } from "props/antd";
import { renderDashSlot, resolveAntdProps, withDefaultConfigProvider } from "utils/antd";

/** ImgCrop */
const ImgCrop = ({ children, n_modal_cancels, n_modal_oks, setProps, ...props }: ImgCropProps) => {
    const resolved = resolveAntdProps(props as Record<string, unknown>);

    return withDefaultConfigProvider(
        <AntdImgCrop
            {...resolved}
            onModalCancel={() => setProps?.({ n_modal_cancels: (n_modal_cancels || 0) + 1 })}
            onModalOk={() => setProps?.({ n_modal_oks: (n_modal_oks || 0) + 1 })}
        >
            {renderDashSlot(children) as React.ReactElement}
        </AntdImgCrop>
    );
};

export default ImgCrop;
