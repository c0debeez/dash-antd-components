import React, { useCallback } from "react";
import AntdIcon from "@ant-design/icons";
import type { CustomIconComponentProps } from "@ant-design/icons/es/components/Icon";
import { resolveDebounceWait, useDebouncedCallback } from "hooks/useTiming";
import { IconProps } from "props/general/Icon";
import { renderDashSlotAtPath } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { omit } from "utils/object";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";
import { resolveIcon } from "../../fragments/icons/generated/registry";
import "./Icon.css";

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
    const debounceWait = resolveDebounceWait(debounce);
    const domProps = omit(DASH_META_PROPS, others);
    const { run: onClick } = useDebouncedCallback(() => setProps?.({ n_clicks: n_clicks + 1 }), {
        wait: debounceWait,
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
            {...domProps}
            className={mergeClassNames("dac-icon", domProps.className)}
            style={domProps.style as React.CSSProperties | undefined}
        />
    );
};

/** Ant Design built-in or custom SVG icon. */
const Icon = ({ children, icon, twoToneColor, ...props }: IconProps) => {
    if (children !== undefined && children !== null) {
        return <CustomComponentIcon {...props}>{children}</CustomComponentIcon>;
    }

    const VariantIcon = resolveIcon(icon);
    return (
        <AsyncBoundary componentName="Icon" group="data-display" componentProps={props} fallback={placeholder}>
            <VariantIcon {...props} icon={icon} twoToneColor={twoToneColor} />
        </AsyncBoundary>
    );
};

export default Icon;
