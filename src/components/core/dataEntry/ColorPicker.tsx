import React from "react";
import { ColorPickerProps } from "props/dataEntry/ColorPicker";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyColorPicker = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/ColorPicker")
);

/** ColorPicker */
const ColorPicker = (props: ColorPickerProps) => (
    <AsyncBoundary
        componentName="ColorPicker"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyColorPicker {...props} />
    </AsyncBoundary>
);

export default ColorPicker;
