import React from "react";
import { IconProps } from "props/icon";
import { getLoadingState } from "utils/dash3";
import { useDebounceFn } from "ahooks";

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
    const IconVariant = ({
        spin = false,
        icon,
        twoToneColor,
        ariaLabel,
        n_clicks = 0,
        debounce = false,
        loading_state,
        setProps,
        ...others
    }: IconProps) => {
        const debounceWait = debounce === true ? 300 : typeof debounce === "number" ? debounce : 0;
        const { run: onClick } = useDebounceFn(() => setProps?.({ n_clicks: n_clicks + 1 }), {
            wait: debounceWait,
            leading: false,
        });
        let SelectedIcon: React.ComponentType<ResolvedIconProps>;
        try {
            SelectedIcon = icons(`./${icon}.js`).default;
        } catch {
            return (
                <span
                    aria-label={ariaLabel}
                    data-dac-missing-icon={icon}
                    onClick={onClick}
                    style={{ display: "inline-block", width: "1em", height: "1em", verticalAlign: "-0.125em" }}
                />
            );
        }

        return (
            <SelectedIcon
                twoToneColor={twoToneColor as string | [string, string] | undefined}
                spin={spin}
                aria-label={ariaLabel}
                onClick={onClick}
                data-dash-is-loading={getLoadingState(loading_state) || undefined}
                {...others}
            />
        );
    };

    return IconVariant;
};
