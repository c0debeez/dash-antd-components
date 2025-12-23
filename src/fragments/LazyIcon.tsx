import React from "react";
import { IconProps } from "props/icon";
import * as Icons from "@ant-design/icons";
import { omit } from "ramda";

const LazyIcon = ({ spin = false, icon, twoToneColor, loading_state, ...others }: IconProps) => {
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
