import React, { useCallback } from "react";
import { FloatButton as AntdFloatButton } from "antd";
import { CloseOutlined } from "@ant-design/icons";
import { FloatButtonGroupProps } from "props/button";

/**
 * FloatButtonGroup
 */
const FloatButtonGroup = (props: FloatButtonGroupProps) => {
    const { children, shape, open, closeIcon, placement, n_clicks, loading_state, setProps, ...others } = props;
    const onClick = useCallback(() => {
        setProps({ n_clicks: n_clicks + 1 });
    }, [n_clicks]); // eslint-disable-line react-hooks/exhaustive-deps
    const onOpenChange = useCallback((open: boolean) => {
        setProps({ open: open });
    }, []); // eslint-disable-line react-hooks/exhaustive-deps

    return (
        <AntdFloatButton.Group
            onClick={onClick}
            shape={shape}
            open={open}
            closeIcon={closeIcon}
            placement={placement}
            onOpenChange={onOpenChange}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...others}
        >
            {children}
        </AntdFloatButton.Group>
    );
};

FloatButtonGroup.defaultProps = {
    shape: "circle",
    placement: "top",
    closeIcon: <CloseOutlined />,
    n_clicks: 0,
};

export default FloatButtonGroup;
