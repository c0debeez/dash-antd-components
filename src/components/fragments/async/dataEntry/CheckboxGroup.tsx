import React from "react";
import AntdCheckbox from "antd/es/checkbox";
import { CheckboxGroupProps } from "props/shared/compound";
import { Compound } from "../../Compound";

/** Checkbox.Group */
const CheckboxGroup = (props: CheckboxGroupProps) => <Compound component={AntdCheckbox.Group} dashProps={props} />;

export default CheckboxGroup;
