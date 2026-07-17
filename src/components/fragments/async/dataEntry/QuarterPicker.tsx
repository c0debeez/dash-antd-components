import React from "react";
import AntdDatePicker from "antd/es/date-picker";
import { QuarterPickerProps } from "props/compound";
import { PickerAdapter } from "../../Compound";
/** DatePicker.QuarterPicker */
const QuarterPicker = (props: QuarterPickerProps) => (
    <PickerAdapter component={AntdDatePicker.QuarterPicker} dashProps={props} />
);
export default QuarterPicker;
