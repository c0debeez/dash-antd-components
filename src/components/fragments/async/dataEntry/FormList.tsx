import React from "react";
import AntdForm from "antd/es/form";
import { FormListProps } from "props/shared/compound";
import { resolveAntdProps } from "utils/antd";
import { resolveProp } from "utils/funcs";

/** Form.List using a named browser-side render function. */
const FormList = (props: FormListProps) => {
    const render = resolveProp(props.render, { props });
    return (
        <AntdForm.List
            {...(resolveAntdProps(props as unknown as Record<string, unknown>) as unknown as Omit<
                React.ComponentProps<typeof AntdForm.List>,
                "children"
            >)}
        >
            {render as React.ComponentProps<typeof AntdForm.List>["children"]}
        </AntdForm.List>
    );
};

export default FormList;
