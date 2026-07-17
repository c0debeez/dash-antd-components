import React from "react";
import AntdRadio from "antd/es/radio";
import { RadioGroupProps } from "props/compound";
import { Compound } from "../../Compound";
/** Radio.Group */
const RadioGroup = (props: RadioGroupProps) => <Compound component={AntdRadio.Group} dashProps={props} />;
export default RadioGroup;
