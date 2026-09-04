import React from "react";
import AntdApp from "antd/es/app";
import { AppProps } from "props/other";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** App */
const App = (props: AppProps) => {
    const { children, loading_state } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const message = resolved.message as Record<string, unknown> | undefined;
    if (typeof message?.getContainer === "string") {
        const selector = message.getContainer;
        resolved.message = {
            ...message,
            getContainer: () => document.querySelector<HTMLElement>(selector) ?? document.body,
        };
    }
    const Component = AntdApp as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component {...resolved} data-dash-is-loading={getLoadingState(loading_state) || undefined}>
            {renderDashSlot(children)}
        </Component>
    );
};

export default App;
