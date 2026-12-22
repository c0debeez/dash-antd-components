import React from "react";
import AntdRadio from "antd/es/radio";
import { RadioGroupProps } from "props/shared/compound";
import { normalizeOptions, renderDashSlot, resolveAntdProps, useAntdDashEventProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

type AntdRadioGroupProps = React.ComponentProps<typeof AntdRadio.Group>;

/** Radio.Group */
const RadioGroup = (props: RadioGroupProps) => {
    const { children, loading_state, options } = props;
    const componentPath = getContextPath();

    return (
        <AntdRadio.Group
            {...resolveAntdProps({ ...props, options: undefined } as unknown as Record<string, unknown>, componentPath)}
            {...useAntdDashEventProps(
                { ...(props as unknown as Record<string, unknown>), value: props.value },
                "keyboard"
            )}
            {...(options === undefined
                ? {}
                : {
                      options: normalizeOptions(options, [
                          ...componentPath,
                          "props",
                          "options",
                      ]) as AntdRadioGroupProps["options"],
                  })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </AntdRadio.Group>
    );
};

export default RadioGroup;
