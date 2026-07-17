import React from "react";
import AntdTimePicker from "antd/es/time-picker";
import { TimeRangePickerProps } from "props/compound";
import { PickerAdapter } from "../../Compound";
/** TimePicker.RangePicker */
const TimeRangePicker = (props: TimeRangePickerProps) => (
    <PickerAdapter component={AntdTimePicker.RangePicker} dashProps={props} formatFallback="HH:mm:ss" />
);
export default TimeRangePicker;
