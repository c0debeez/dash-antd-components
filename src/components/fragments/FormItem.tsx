import React from "react";
import AntdForm from "antd/es/form";
import { FormItemProps } from "props/dataEntry/FormItem";
import { resolveAntdProps, withDefaultConfigProvider } from "utils/antd";
import { getLoadingState, getChildLayout } from "utils/dash3";
import { CaptchaFormField } from "utils/sliderCaptchaForm";

/** A named Ant Design form field that binds its child to a Form value. */
const FormItem = (props: FormItemProps) => {
    const { children, loading_state } = props;
    const Component = AntdForm.Item as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const captcha =
        props.name !== undefined &&
        React.isValidElement<{ componentPath?: unknown; _dashprivate_layout?: { type: unknown; props: unknown } }>(
            children
        ) &&
        (children.props.componentPath !== undefined || children.props._dashprivate_layout !== undefined) &&
        getChildLayout(children)?.type === "SliderCaptcha";

    return withDefaultConfigProvider(
        <Component
            {...resolveAntdProps(props as unknown as Record<string, unknown>)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {captcha ? <CaptchaFormField>{children}</CaptchaFormField> : children}
        </Component>,
        props as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default FormItem;
