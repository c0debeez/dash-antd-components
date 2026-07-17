import React from "react";
import AntdDatePicker from "antd/es/date-picker";
import { WeekPickerProps } from "props/compound";
import { PickerAdapter } from "../../Compound";
/** DatePicker.WeekPicker */
const WeekPicker = (props: WeekPickerProps) => (
    <PickerAdapter component={AntdDatePicker.WeekPicker} dashProps={props} />
);
export default WeekPicker;
