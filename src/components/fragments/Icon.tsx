import React from "react";
import { IconProps } from "props/icon";
import * as Icons from "@ant-design/icons";
import { omit } from "ramda";
import { getLoadingState } from "utils/dash3";

/** Icon component */
const Icon = ({ spin = false, icon, twoToneColor, ariaLabel, loading_state, ...others }: IconProps) => {
    const SelectedIcon = Icons[icon] as React.ComponentType<{
        twoToneColor?: string | [string, string];
        spin?: boolean;
        "data-dash-is-loading"?: boolean;
        [key: string]: unknown;
    }>;
    return (
        <SelectedIcon
            twoToneColor={twoToneColor}
            spin={spin}
            aria-label={ariaLabel}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...omit(["setProps"], others)}
        />
    );
};

export default Icon;
