import React, { useMemo } from "react";
import { createFromIconfontCN } from "@ant-design/icons";
import { resolveDebounceWait, useDebouncedCallback } from "hooks/useTiming";
import { IconFontProps } from "props/general/Icon";
import { getLoadingState } from "utils/dash3";
import { omit } from "utils/object";

const DASH_META_PROPS = [
    "key",
    "setProps",
    "loading_state",
    "componentPath",
    "_dashprivate_layout",
    "persistence",
    "persisted_props",
    "persistence_type",
] as const;

const EMPTY_PROPS = {};

/** IconFont */
const IconFont = ({
    scriptUrl,
    extraCommonProps = EMPTY_PROPS,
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
    const debounceWait = resolveDebounceWait(debounce);
    const domProps = omit(DASH_META_PROPS, others);
    const { run: onClick } = useDebouncedCallback(() => setProps?.({ n_clicks: n_clicks + 1 }), {
        wait: debounceWait,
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
            {...domProps}
            style={{ cursor: "default", ...(domProps.style as React.CSSProperties | undefined) }}
        />
    );
};

export default IconFont;
