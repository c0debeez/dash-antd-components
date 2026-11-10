import React, { useContext, useEffect } from "react";
import { SliderCaptchaProps } from "props/extensions/SliderCaptcha";
import { CaptchaFormContext } from "utils/sliderCaptchaForm";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazySliderCaptcha = React.lazy(
    () => import(/* webpackChunkName: "async-form-controls" */ "../fragments/async/dataEntry/SliderCaptcha")
);

/** Slide-to-confirm control with Form support; not a security CAPTCHA. */
const SliderCaptcha = (props: SliderCaptchaProps) => {
    const control = useContext(CaptchaFormContext);
    const formValue = control?.value;
    const { value, setProps } = props;
    useEffect(() => {
        // Form changes cross DashWrapper through context; publish only actual differences.
        if (formValue !== undefined && formValue !== value) setProps?.({ value: formValue });
    }, [formValue, value, setProps]);
    return (
        <AsyncBoundary
            componentName="SliderCaptcha"
            group="data-entry"
            componentProps={props as unknown as Record<string, unknown>}
        >
            <LazySliderCaptcha {...props} {...control} id={props.id ?? control?.id} />
        </AsyncBoundary>
    );
};

export default SliderCaptcha;
