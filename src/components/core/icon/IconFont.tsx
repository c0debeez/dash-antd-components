import React, { useEffect } from "react";
import { IconFontProps } from "../../../props/icon";
import { createFromIconfontCN } from "@ant-design/icons";
import { omit } from "ramda";
import { getLoadingState } from "../../../utils/dash3";


/** IconFont */
const IconFont = ({ scriptUrl, extraCommonProps = {}, loading_state, ...others }: IconFontProps) => {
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

    const AntdIconfont = createFromIconfontCN({ extraCommonProps });
    const loadingProps: Record<string, unknown> = {};
    const loadingState = getLoadingState(loading_state);
    if (loadingState) { loadingProps["data-dash-is-loading"] = loadingState;}

    return (
        <AntdIconfont
            {...loadingProps}
            {...omit(["setProps"], others)}
        />
    );
};

export default IconFont;
