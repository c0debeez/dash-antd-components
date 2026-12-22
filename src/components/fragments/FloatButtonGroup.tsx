import { CloseOutlined } from "@ant-design/icons";
import AntdFloatButton from "antd/es/float-button";
import React from "react";
import { resolveDebounceWait, useDebouncedCallback } from "hooks/useTiming";
import { FloatButtonGroupProps } from "props/general/Button";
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

/** FloatButtonGroup */
const FloatButtonGroup = ({
    children,
    classNames,
    shape = "circle",
    open,
    closeIcon = <CloseOutlined />,
    id,
    placement = "top",
    trigger,
    n_clicks = 0,
    debounce = false,
    loading_state,
    setProps,
    styles,
    ...others
}: FloatButtonGroupProps) => {
    const functionContext = { component: "FloatButtonGroup", id };
    const resolvedClassNames = resolveProp(classNames, functionContext) as React.ComponentProps<
        typeof AntdFloatButton.Group
    >["classNames"];
    const resolvedStyles = resolveProp(styles, functionContext) as React.ComponentProps<
        typeof AntdFloatButton.Group
    >["styles"];
    const debounceWait = resolveDebounceWait(debounce);
    const domProps = omit(DASH_META_PROPS, others);
    const { run } = useDebouncedCallback(() => setProps?.({ n_clicks: n_clicks + 1 }), { wait: debounceWait });
    const onClick = () => {
        if (typeof setProps === "function") {
            run();
        }
    };
    const onOpenChange = (nextOpen: boolean) => {
        setProps?.({ open: nextOpen });
    };
    const menuProps = trigger ? { trigger, open, onOpenChange } : {};

    return (
        <AntdFloatButton.Group
            {...({ id } as unknown as React.ComponentProps<typeof AntdFloatButton.Group>)}
            onClick={onClick}
            shape={shape}
            classNames={resolvedClassNames}
            closeIcon={renderDashSlot(closeIcon)}
            placement={placement}
            styles={resolvedStyles}
            {...menuProps}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...domProps}
        >
            {renderDashSlot(children)}
        </AntdFloatButton.Group>
    );
};

export default FloatButtonGroup;
