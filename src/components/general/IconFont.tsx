import React, { useEffect } from "react";
import { IconFontProps } from "props/icon";
import { createFromIconfontCN } from "@ant-design/icons";
import { omit } from "ramda";

/**
 * IconFont
 */
const IconFont = (props: IconFontProps) => {
    const { scriptUrl, extraCommonProps, loading_state, ...others } = props;
    useEffect(() => {
        const parent = document.querySelector("footer") || document.body;
        const script = document.createElement("script");
        if (typeof scriptUrl === "string") {
            script.src = scriptUrl;
            script.async = true;
            script.setAttribute("data-namespace", scriptUrl);
        }
        parent.appendChild(script);
        return () => {
            parent.removeChild(script);
        };
    }, [scriptUrl]);
    const AntdIconfont = createFromIconfontCN({ extraCommonProps: extraCommonProps });
    return (
        <AntdIconfont
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...omit(["setProps"], others)}
        />
    );
};

export default IconFont;

IconFont.defaultProps = {
    extraCommonProps: {},
};
