import React, { useMemo } from "react";
import { IconFontProps } from "props/icon";
import { createFromIconfontCN } from "@ant-design/icons";
import { omit } from "ramda";
import { getLoadingState } from "utils/dash3";

/** IconFont */
const IconFont = ({ scriptUrl, extraCommonProps = {}, loading_state, ...others }: IconFontProps) => {
    const AntdIconfont = useMemo(
        () => createFromIconfontCN({ scriptUrl, extraCommonProps }),
        [extraCommonProps, scriptUrl]
    );
    const loadingProps: Record<string, unknown> = {};
    const loadingState = getLoadingState(loading_state);
    if (loadingState) {
        loadingProps["data-dash-is-loading"] = loadingState;
    }
    return <AntdIconfont {...loadingProps} {...omit(["setProps"], others)} />;
};

export default IconFont;
