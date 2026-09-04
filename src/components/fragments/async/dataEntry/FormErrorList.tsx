import React from "react";
import AntdForm from "antd/es/form";
import { FormErrorListProps } from "props/shared/compound";
import { resolveAntdProps } from "utils/antd";

/** Form.ErrorList */
const FormErrorList = (props: FormErrorListProps) => (
    <AntdForm.ErrorList
        {...resolveAntdProps(props as unknown as Record<string, unknown>)}
        onVisibleChanged={(visible) => props.setProps?.({ visible })}
    />
);

export default FormErrorList;
