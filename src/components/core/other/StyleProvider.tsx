import React from "react";
import {
    autoPrefixTransformer,
    legacyLogicalPropertiesTransformer,
    px2remTransformer,
    StyleProvider as AntdStyleProvider,
} from "@ant-design/cssinjs";
import { StyleProviderProps } from "props/other";
import { cleanAntdProps, getAntdDashEventProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const normalizeTransformers = (
    transformers: StyleProviderProps["transformers"],
    px2rem: StyleProviderProps["px2rem"]
) => {
    if (!Array.isArray(transformers)) {
        return undefined;
    }

    return transformers
        .map((transformer) => {
            if (transformer === "legacyLogicalProperties") {
                return legacyLogicalPropertiesTransformer;
            }
            if (transformer === "autoPrefix") {
                return autoPrefixTransformer;
            }
            if (transformer === "px2rem") {
                return px2remTransformer(px2rem);
            }
            return undefined;
        })
        .filter(Boolean);
};

/** StyleProvider */
const StyleProvider = (props: StyleProviderProps) => {
    const { children, loading_state, transformers, px2rem, ...restProps } = props;
    const Component = AntdStyleProvider as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...cleanAntdProps(restProps as unknown as Record<string, unknown>)}
            transformers={normalizeTransformers(transformers, px2rem)}
            {...getAntdDashEventProps(restProps as unknown as Record<string, unknown>)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default StyleProvider;
