import React from "react";
import AntdForm from "antd/es/form";
import { FormErrorListProps } from "props/compound";
import { resolveAntdProps } from "utils/antd";
/** Form.ErrorList */
const FormErrorList = (props: FormErrorListProps) => (
    <AntdForm.ErrorList
        {...resolveAntdProps(props as unknown as Record<string, unknown>)}
        onVisibleChanged={(visible) =>
            props.setProps?.({ visible, n_visible_changes: (props.n_visible_changes || 0) + 1 })
        }
    />
);
export default FormErrorList;
