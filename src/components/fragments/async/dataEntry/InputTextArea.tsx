import React from "react";
import AntdInput from "antd/es/input";
import { InputTextAreaProps } from "props/compound";
import { Compound } from "../../Compound";
/** Input.TextArea */
const InputTextArea = (props: InputTextAreaProps) => <Compound component={AntdInput.TextArea} dashProps={props} />;
export default InputTextArea;
