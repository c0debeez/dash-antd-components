import React from "react";
import AntdCascader from "antd/es/cascader";
import type { DefaultOptionType } from "antd/es/cascader";
import { CascaderPanelProps } from "props/shared/compound";
import { resolveAntdProps, sanitizeForDash } from "utils/antd";

type CascaderPanelAntdProps = React.ComponentProps<typeof AntdCascader.Panel>;
type CascaderPanelValue = (string | number | null)[] | (string | number | null)[][];
type CascaderPanelSelectedOptions = DefaultOptionType[] | DefaultOptionType[][];

/** Cascader.Panel */
const CascaderPanel = (props: CascaderPanelProps) => {
    const onChange = (value: CascaderPanelValue, selectedOptions: CascaderPanelSelectedOptions) => {
        props.setProps?.({
            value,
            selectedOptions: sanitizeForDash(selectedOptions),
        });
    };

    return (
        <AntdCascader.Panel
            {...(resolveAntdProps(props as unknown as Record<string, unknown>) as CascaderPanelAntdProps)}
            onChange={onChange}
        />
    );
};

export default CascaderPanel;
