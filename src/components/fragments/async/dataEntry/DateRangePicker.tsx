import React from "react";
import AntdDatePicker from "antd/es/date-picker";
import { DateRangePickerProps } from "props/compound";
import { withDefaultConfigProvider } from "utils/antd";
import { PickerAdapter } from "../../Compound";
/** DatePicker.RangePicker */
const DateRangePicker = (props: DateRangePickerProps) =>
    withDefaultConfigProvider(
        <PickerAdapter component={AntdDatePicker.RangePicker} dashProps={props} />,
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
export default DateRangePicker;
