import React from "react";
import AntdInput from "antd/es/input";
import { TextAreaInputProps } from "props/compound";
import { Compound } from "../../Compound";
/** Input.TextArea */
const TextAreaInput = (props: TextAreaInputProps) => <Compound component={AntdInput.TextArea} dashProps={props} />;
export default TextAreaInput;
