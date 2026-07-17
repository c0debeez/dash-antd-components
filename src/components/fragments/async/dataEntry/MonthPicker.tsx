import React from "react";
import AntdDatePicker from "antd/es/date-picker";
import { MonthPickerProps } from "props/compound";
import { PickerAdapter } from "../../Compound";
/** DatePicker.MonthPicker */
const MonthPicker = (props: MonthPickerProps) => (
    <PickerAdapter component={AntdDatePicker.MonthPicker} dashProps={props} />
);
export default MonthPicker;
