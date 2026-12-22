import AntdFloatButton from "antd/es/float-button";
import React from "react";
import { resolveDebounceWait, useDebouncedCallback } from "hooks/useTiming";
import { BackTopProps } from "props/general/Button";
import { renderDashSlot } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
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

/** BackTop */
const BackTop = ({
    children,
    classNames,
    id,
    visibilityHeight = 400,
    duration = 450,
    target,
    icon,
    n_clicks = 0,
    debounce = false,
    loading_state,
    setProps,
    styles,
    ...others
}: BackTopProps) => {
    const functionContext = { component: "BackTop", id };
    const resolvedClassNames = resolveProp(classNames, functionContext) as React.ComponentProps<
        typeof AntdFloatButton.BackTop
    >["classNames"];
    const resolvedStyles = resolveProp(styles, functionContext) as React.ComponentProps<
        typeof AntdFloatButton.BackTop
    >["styles"];
    const debounceWait = resolveDebounceWait(debounce);
    const domProps = omit(DASH_META_PROPS, others);
    const { run } = useDebouncedCallback(() => setProps?.({ n_clicks: n_clicks + 1 }), { wait: debounceWait });
    const onClick = () => {
        if (typeof setProps === "function") {
            run();
        }
    };
    return (
        <AntdFloatButton.BackTop
            {...({ id } as React.ComponentProps<typeof AntdFloatButton.BackTop>)}
            onClick={onClick}
            target={() => (target ? (document.querySelector(target as string) as HTMLElement) : window)}
            visibilityHeight={visibilityHeight}
            duration={duration}
            classNames={resolvedClassNames}
            styles={resolvedStyles}
            icon={icon ? renderDashSlot(icon) : icon}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...domProps}
        >
            {children}
        </AntdFloatButton.BackTop>
    );
};

export default BackTop;
