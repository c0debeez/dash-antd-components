import React, { useMemo } from "react";
import { IconFontProps } from "props/general/Icon";
import { createFromIconfontCN } from "@ant-design/icons";
import { getLoadingState } from "utils/dash3";
import { useDebounceFn } from "ahooks";

/** IconFont */
const IconFont = ({
    scriptUrl,
    extraCommonProps = {},
    n_clicks = 0,
    debounce = false,
    loading_state,
    setProps,
    ...others
}: IconFontProps) => {
    const AntdIconfont = useMemo(
        () => createFromIconfontCN({ scriptUrl, extraCommonProps }),
        [extraCommonProps, scriptUrl]
    );
    const debounceWait = debounce === true ? 300 : typeof debounce === "number" ? debounce : 0;
    const { run: onClick } = useDebounceFn(() => setProps?.({ n_clicks: n_clicks + 1 }), {
        wait: debounceWait,
        leading: false,
    });
    const loadingProps: Record<string, unknown> = {};
    const loadingState = getLoadingState(loading_state);
    if (loadingState) {
        loadingProps["data-dash-is-loading"] = loadingState;
    }
    return (
        <AntdIconfont
            onClick={onClick}
            {...loadingProps}
            {...others}
            style={{ cursor: "default", ...(others.style as React.CSSProperties | undefined) }}
        />
    );
};

export default IconFont;
