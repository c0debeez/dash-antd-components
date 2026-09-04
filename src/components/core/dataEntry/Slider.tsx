import React from "react";
import { SliderProps } from "props/dataEntry/Slider";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazySlider = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/Slider")
);

/** Slider */
const Slider = (props: SliderProps) => (
    <AsyncBoundary
        componentName="Slider"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySlider {...props} />
    </AsyncBoundary>
);

export default Slider;
