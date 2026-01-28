import { CloseOutlined } from "@ant-design/icons";
import { FloatButton as AntdFloatButton } from "antd";
import React from "react";
import { FloatButtonGroupProps } from "../../../props/button";
import { getLoadingState } from "../../../utils/dash3";

/** FloatButtonGroup */
const FloatButtonGroup = ({
    children,
    shape = "circle",
    open,
    closeIcon = <CloseOutlined />,
    placement = "top",
    n_clicks = 0,
    loading_state,
    setProps,
    ...others
}: FloatButtonGroupProps) => {
    const onClick = () => {
        setProps({ n_clicks: n_clicks + 1 });
    };
    const onOpenChange = (open: boolean) => {
        setProps({ open: open });
    };

    return (
        <AntdFloatButton.Group
            onClick={onClick}
            shape={shape}
            open={open}
            closeIcon={closeIcon}
            placement={placement}
            onOpenChange={onOpenChange}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        >
            {children}
        </AntdFloatButton.Group>
    );
};

export default FloatButtonGroup;
