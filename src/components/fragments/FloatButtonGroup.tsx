import { CloseOutlined } from "@ant-design/icons";
import AntdFloatButton from "antd/es/float-button";
import React from "react";
import { FloatButtonGroupProps } from "props/general/Button";
import { getLoadingState } from "utils/dash3";
import { renderDashSlot } from "utils/antd";
import { resolveProp } from "utils/funcs";
import { useDebounceFn } from "ahooks";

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
    const isOpenControlledRef = React.useRef(open !== undefined);
    const functionContext = { component: "FloatButtonGroup", id };
    const resolvedClassNames = resolveProp(classNames, functionContext) as typeof classNames;
    const resolvedStyles = resolveProp(styles, functionContext) as typeof styles;
    const debounceWait = debounce === true ? 300 : typeof debounce === "number" ? debounce : 0;
    const { run } = useDebounceFn(() => setProps?.({ n_clicks: n_clicks + 1 }), { wait: debounceWait, leading: false });
    const onClick = () => {
        if (setProps) {
            run();
        }
    };
    const onOpenChange = (nextOpen: boolean) => {
        if (!isOpenControlledRef.current) {
            setProps?.({ open: nextOpen });
        }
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
            {...others}
        >
            {renderDashSlot(children)}
        </AntdFloatButton.Group>
    );
};

export default FloatButtonGroup;
