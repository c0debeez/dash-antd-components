import React from "react";
import AntdRate from "antd/es/rate";
import { omit } from "utils/object";
import { RateProps } from "props/dataEntry/Rate";
import { cleanAntdProps, useAntdDashEventProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

type RateDashProps = RateProps & {
    hoverValue?: number;
    n_blur?: number;
};

/** Rate */
const Rate = (props: RateProps) => {
    const { loading_state, setProps } = props;
    const cleanedProps = cleanAntdProps(props as unknown as RateDashProps & Record<string, unknown>);
    const antdProps = omit(["children", "hoverValue"], cleanedProps);
    const dashProps = props as RateDashProps;
    const functionContext = { component: "Rate", props };
    const resolvedProps = resolveProp(antdProps, functionContext) as React.ComponentProps<typeof AntdRate>;
    const eventProps = useAntdDashEventProps({
        ...(props as unknown as Record<string, unknown>),
        value: props.value,
    });

    return (
        <AntdRate
            {...resolvedProps}
            {...eventProps}
            onHoverChange={(hoverValue) => setProps?.({ hoverValue })}
            onBlur={() => setProps?.({ n_blur: (dashProps.n_blur || 0) + 1 })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Rate;
