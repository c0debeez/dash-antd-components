import React from "react";
import AntdRadio from "antd/es/radio";
import { RadioButtonProps } from "props/shared/compound";
import { Compound } from "../../Compound";

/** Radio.Button */
const RadioButton = (props: RadioButtonProps) => <Compound component={AntdRadio.Button} dashProps={props} />;

export default RadioButton;
