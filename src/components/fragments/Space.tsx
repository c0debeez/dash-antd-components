import React from "react";
import AntdSpace from "antd/es/space";
import type { SpaceProps as AntdSpaceProps } from "antd/es/space";
import { omit } from "utils/object";
import { SpaceProps } from "props/layout";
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
            classNames={resolveProp(classNames, propInfo)}
            styles={resolveProp(styles, propInfo)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...omit(["setProps"], others)}
        >
            {children}
        </AntdSpace>
    );
};

export default Space;
