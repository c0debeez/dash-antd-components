import React from "react";
import { IconProps } from "props/general/Icon";
import { getLoadingState } from "utils/dash3";
import { useDebounceFn } from "ahooks";

export type ResolvedIconProps = {
    twoToneColor?: string | [string, string];
    spin?: boolean;
    "aria-label"?: string;
    "data-dash-is-loading"?: boolean;
    style?: React.CSSProperties;
    [key: string]: unknown;
};

type IconMap = Record<string, React.ComponentType<ResolvedIconProps>>;

const createIconRenderer = (resolveIcon: (icon: string) => React.ComponentType<ResolvedIconProps> | undefined) => {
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
        let SelectedIcon: React.ComponentType<ResolvedIconProps> | undefined;
        try {
            SelectedIcon = icon ? resolveIcon(icon) : undefined;
            if (!SelectedIcon) {
                throw new Error(`Unknown icon: ${icon}`);
            }
        } catch {
            return (
                <span
                    aria-label={ariaLabel}
                    data-dac-missing-icon={icon || ""}
                    onClick={onClick}
                    className={["dac-icon", others.className].filter(Boolean).join(" ")}
                    style={{
                        display: "inline-block",
                        width: "1em",
                        height: "1em",
                        verticalAlign: "-0.125em",
                        ...(others.style as React.CSSProperties | undefined),
                    }}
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
                className={["dac-icon", others.className].filter(Boolean).join(" ")}
                style={others.style as React.CSSProperties | undefined}
            />
        );
    };

    return IconVariant;
};

export const createIconMapVariant = (icons: IconMap) => createIconRenderer((icon) => icons[icon]);
