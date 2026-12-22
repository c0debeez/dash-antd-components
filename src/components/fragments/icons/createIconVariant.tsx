import React from "react";
import { resolveDebounceWait, useDebouncedCallback } from "hooks/useTiming";
import { IconProps } from "props/general/Icon";
import { getLoadingState } from "utils/dash3";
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
        const debounceWait = resolveDebounceWait(debounce);
        const domProps = omit(DASH_META_PROPS, others);
        const { run: onClick } = useDebouncedCallback(() => setProps?.({ n_clicks: n_clicks + 1 }), {
            wait: debounceWait,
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
                {...domProps}
                className={["dac-icon", domProps.className].filter(Boolean).join(" ")}
                style={domProps.style as React.CSSProperties | undefined}
            />
        );
    };

    return IconVariant;
};

export const createIconMapVariant = (icons: IconMap) => createIconRenderer((icon) => icons[icon]);
