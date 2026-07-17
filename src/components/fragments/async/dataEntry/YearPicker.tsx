import React from "react";
import AntdDatePicker from "antd/es/date-picker";
import { YearPickerProps } from "props/compound";
import { PickerAdapter } from "../../Compound";
/** DatePicker.YearPicker */
const YearPicker = (props: YearPickerProps) => (
    <PickerAdapter component={AntdDatePicker.YearPicker} dashProps={props} />
);
export default YearPicker;
