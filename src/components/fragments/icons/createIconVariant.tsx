import React from "react";
import { IconProps } from "props/icon";
import { omit } from "ramda";
import { getLoadingState } from "utils/dash3";

type ResolvedIconProps = {
    twoToneColor?: string | [string, string];
    spin?: boolean;
    "aria-label"?: string;
    "data-dash-is-loading"?: boolean;
    [key: string]: unknown;
};

type IconModule = {
    default: React.ComponentType<ResolvedIconProps>;
};

export type IconContext = (request: string) => IconModule;

export const createIconVariant = (icons: IconContext) => {
    const IconVariant = ({ spin = false, icon, twoToneColor, ariaLabel, loading_state, ...others }: IconProps) => {
        let SelectedIcon: React.ComponentType<ResolvedIconProps>;
        try {
            SelectedIcon = icons(`./${icon}.js`).default;
        } catch {
            return (
                <span
                    aria-label={ariaLabel}
                    data-dac-missing-icon={icon}
                    style={{ display: "inline-block", width: "1em", height: "1em", verticalAlign: "-0.125em" }}
                />
            );
        }

        return (
            <SelectedIcon
                twoToneColor={twoToneColor as string | [string, string] | undefined}
                spin={spin}
                aria-label={ariaLabel}
                data-dash-is-loading={getLoadingState(loading_state) || undefined}
                {...omit(["setProps"], others)}
            />
        );
    };

    return IconVariant;
};
