import React, { useContext } from "react";
import { SliderCaptchaProps } from "props/extensions/SliderCaptcha";
import SliderCaptchaComponent from "../fragments/SliderCaptcha";
import { CaptchaFormContext } from "utils/sliderCaptchaForm";

/** Slide-to-confirm control with Form support; not a security CAPTCHA. */
const SliderCaptcha = (props: SliderCaptchaProps) => {
    const control = useContext(CaptchaFormContext);
    return <SliderCaptchaComponent {...props} {...control} id={props.id ?? control?.id} />;
};

export default SliderCaptcha;
