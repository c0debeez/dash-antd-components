import React from "react";
import { IconProps } from "props/general/Icon";
import { getLoadingState } from "utils/dash3";
import { useDebounceFn } from "ahooks";

type ResolvedIconProps = {
    twoToneColor?: string | [string, string];
    spin?: boolean;
    "aria-label"?: string;
    "data-dash-is-loading"?: boolean;
    style?: React.CSSProperties;
    [key: string]: unknown;
};

type IconModule = {
    default: React.ComponentType<ResolvedIconProps>;
};

export type IconContext = {
    (request: string): IconModule;
    keys(): string[];
};

const toKebabCase = (name: string) =>
    name
        .replace(/([A-Z]+)([A-Z][a-z])/g, "$1-$2")
        .replace(/([a-z0-9])([A-Z])/g, "$1-$2")
        .toLowerCase();

const ICON_SUFFIXES = {
    Outlined: "outlined",
    Filled: "filled",
    TwoTone: "twotone",
} as const;

const iconNameFromRequest = (request: string) => {
    const exportName = request.replace(/^\.\//, "").replace(/\.js$/, "");
    const suffix = Object.keys(ICON_SUFFIXES).find((candidate) => exportName.endsWith(candidate)) as
        keyof typeof ICON_SUFFIXES | undefined;
    if (!suffix) return toKebabCase(exportName);
    return `${toKebabCase(exportName.slice(0, -suffix.length))}-${ICON_SUFFIXES[suffix]}`;
};

export const createIconVariant = (icons: IconContext) => {
    const iconRequests = new Map(icons.keys().map((request) => [iconNameFromRequest(request), request]));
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
            const request = icon ? iconRequests.get(icon) : undefined;
            if (!request) {
                throw new Error(`Unknown icon: ${icon}`);
            }
            SelectedIcon = icons(request).default;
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
