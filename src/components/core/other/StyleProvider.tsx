import React from "react";
import {
    autoPrefixTransformer,
    legacyLogicalPropertiesTransformer,
    px2remTransformer,
    StyleProvider as AntdStyleProvider,
} from "@ant-design/cssinjs";
import type { Transformer } from "@ant-design/cssinjs";
import { StyleProviderProps } from "props/other";

const normalizeTransformers = (
    transformers: StyleProviderProps["transformers"],
    px2rem: StyleProviderProps["px2rem"]
): Transformer[] | undefined => {
    if (!Array.isArray(transformers)) {
        return undefined;
    }

    const resolved: Transformer[] = [];
    for (const transformer of transformers) {
        if (transformer === "legacyLogicalProperties") {
            resolved.push(legacyLogicalPropertiesTransformer);
        } else if (transformer === "autoPrefix") {
            resolved.push(autoPrefixTransformer);
        } else if (transformer === "px2rem") {
            resolved.push(px2remTransformer(px2rem));
        }
    }
    return resolved;
};

/** StyleProvider */
const StyleProvider = (props: StyleProviderProps) => {
    const { children, layer, hashPriority, ssrInline, transformers, px2rem } = props;

    return (
        <AntdStyleProvider
            layer={layer}
            hashPriority={hashPriority}
            ssrInline={ssrInline}
            transformers={normalizeTransformers(transformers, px2rem)}
        >
            {children}
        </AntdStyleProvider>
    );
};

export default StyleProvider;
