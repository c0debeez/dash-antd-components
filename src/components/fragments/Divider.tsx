import React from "react";
import AntdDivider from "antd/es/divider";
import { DividerProps } from "props/layout";
import { stripDashMetaProps } from "utils/antd";
import { omit } from "utils/object";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

/** Divider */
const Divider = ({
    children,
    dashed = false,
    variant,
    orientation,
    plain = false,
    classNames,
    styles,
    loading_state,
    ...others
}: DividerProps) => {
    const functionContext = { component: "Divider", id: others.id };
    const resolvedClassNames = resolveProp(classNames, functionContext) as React.ComponentProps<
        typeof AntdDivider
    >["classNames"];
    const resolvedStyles = resolveProp(styles, functionContext) as React.ComponentProps<typeof AntdDivider>["styles"];

    return (
        <AntdDivider
            dashed={dashed}
            variant={variant}
            orientation={orientation}
            plain={plain}
            classNames={resolvedClassNames}
            styles={resolvedStyles}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...stripDashMetaProps(omit(["type", "orientationMargin"], others))}
        >
            {children}
        </AntdDivider>
    );
};

export default Divider;
