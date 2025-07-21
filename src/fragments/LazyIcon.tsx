import React from "react";
import { IconProps } from "props/icon";
import * as Icons from "@ant-design/icons";
import { omit } from "ramda";

const LazyIcon = (props: IconProps) => {
    const { spin, icon, twoToneColor, loading_state, ...others } = props;
    const SelectedIcon = Icons[icon];
    return (
        <SelectedIcon
            twoToneColor={twoToneColor}
            spin={spin}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...omit(["setProps"], others)}
        />
    );
};

export default LazyIcon;

LazyIcon.defaultProps = {
    spin: false,
};
