import React from "react";
import AntdDatePicker from "antd/es/date-picker";
import { DateRangePickerProps } from "props/compound";
import { PickerAdapter } from "../../Compound";
/** DatePicker.RangePicker */
const DateRangePicker = (props: DateRangePickerProps) => (
    <PickerAdapter component={AntdDatePicker.RangePicker} dashProps={props} />
);
export default DateRangePicker;
