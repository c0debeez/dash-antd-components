import React from "react";
import AntdSpace from "antd/es/space";
import type { SpaceProps as AntdSpaceProps } from "antd/es/space";
import { SpaceProps } from "props/layout";
import { stripDashMetaProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

/** Space */
const Space = ({
    children,
    size = "small",
    wrap = false,
    classNames,
    styles,
    loading_state,
    ...others
}: SpaceProps) => {
    const propInfo = { props: { ...others, size, wrap } };

    return (
        <AntdSpace
            size={size as AntdSpaceProps["size"]}
            wrap={wrap}
            classNames={resolveProp(classNames, propInfo) as AntdSpaceProps["classNames"]}
            styles={resolveProp(styles, propInfo) as AntdSpaceProps["styles"]}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...stripDashMetaProps(others)}
        >
            {children}
        </AntdSpace>
    );
};

export default Space;
