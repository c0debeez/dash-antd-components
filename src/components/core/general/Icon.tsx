import React, { useCallback } from "react";
import AntdIcon from "@ant-design/icons";
import type { CustomIconComponentProps } from "@ant-design/icons/es/components/Icon";
import { useDebounceFn } from "ahooks";
import { IconProps } from "props/general/Icon";
import { renderDashSlotAtPath } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";
import "./Icon.css";

const AsyncOutlinedIcon = React.lazy(
    () => import(/* webpackChunkName: "async-icon-outlined" */ "../../fragments/icons/IconOutlined")
);
const AsyncFilledIcon = React.lazy(
    () => import(/* webpackChunkName: "async-icon-filled" */ "../../fragments/icons/IconFilled")
);
const AsyncTwoToneIcon = React.lazy(
    () => import(/* webpackChunkName: "async-icon-twotone" */ "../../fragments/icons/IconTwoTone")
);

const ICON_VARIANTS = {
    outlined: AsyncOutlinedIcon,
    filled: AsyncFilledIcon,
    twotone: AsyncTwoToneIcon,
} as const;

const placeholder = (
    <span
        aria-hidden
        data-dac-async-placeholder="Icon"
        style={{ display: "inline-block", width: "1em", height: "1em", verticalAlign: "-0.125em" }}
    />
);

const mergeClassNames = (...values: unknown[]) =>
    values.filter((value): value is string => typeof value === "string" && value.length > 0).join(" ");

const asStyle = (value: unknown): React.CSSProperties =>
    value && typeof value === "object" && !Array.isArray(value) ? (value as React.CSSProperties) : {};

const isSVGElement = (value: React.ReactNode): value is React.ReactElement<Record<string, unknown>> => {
    if (!React.isValidElement(value)) return false;
    const props = value.props as Record<string, unknown>;
    const componentType = value.type as { displayName?: string; name?: string };
    return (
        value.type === "svg" ||
        componentType.displayName === "SVG" ||
        componentType.name === "SVG" ||
        ("viewBox" in props && (typeof props.children === "string" || "dangerouslySetInnerHTML" in props))
    );
};

const CustomComponentIcon = ({
    children,
    spin = false,
    rotate,
    ariaLabel,
    n_clicks = 0,
    debounce = false,
    loading_state,
    setProps,
    ...others
}: IconProps) => {
    const componentPath = getContextPath();
    const debounceWait = debounce === true ? 300 : typeof debounce === "number" ? debounce : 0;
    const { run: onClick } = useDebounceFn(() => setProps?.({ n_clicks: n_clicks + 1 }), {
        wait: debounceWait,
        leading: false,
    });
    const CustomComponent = useCallback(
        ({ className, fill, width, height, style }: CustomIconComponentProps) => {
            const slotPath = [...componentPath, "props", "children"];
            const computedProps = (props: Record<string, unknown>) => ({
                className: mergeClassNames(props.className, className),
                fill,
                width,
                height,
                style: {
                    ...asStyle(props.style),
                    ...style,
                },
            });

            if (isSVGElement(children)) {
                return React.cloneElement(children, computedProps(children.props));
            }

            return (
                <span
                    className={mergeClassNames("dac-icon-component", className)}
                    style={{
                        width,
                        height,
                        color: fill,
                        ...style,
                    }}
                >
                    {renderDashSlotAtPath(children, slotPath)}
                </span>
            );
        },
        [children, componentPath]
    );

    return (
        <AntdIcon
            component={CustomComponent}
            spin={spin}
            rotate={rotate}
            aria-label={ariaLabel}
            onClick={onClick}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
            className={mergeClassNames("dac-icon", others.className)}
            style={others.style as React.CSSProperties | undefined}
        />
    );
};

const iconVariant = (icon?: string): keyof typeof ICON_VARIANTS => {
    if (icon?.endsWith("-filled")) return "filled";
    if (icon?.endsWith("-twotone")) return "twotone";
    return "outlined";
};

/** Ant Design built-in or custom SVG icon. */
const Icon = ({ children, icon, twoToneColor, ...props }: IconProps) => {
    if (children !== undefined && children !== null) {
        return <CustomComponentIcon {...props}>{children}</CustomComponentIcon>;
    }

    const VariantIcon = ICON_VARIANTS[iconVariant(icon)];
    return (
        <AsyncBoundary componentName="Icon" group="data-display" componentProps={props} fallback={placeholder}>
            <VariantIcon {...props} icon={icon} twoToneColor={twoToneColor} />
        </AsyncBoundary>
    );
};

export default Icon;
