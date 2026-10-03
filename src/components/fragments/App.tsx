import React from "react";
import AntdApp from "antd/es/app";
import { AppProps } from "props/other";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const ROOT_ATTRIBUTES = new Set(["id", "role", "dir", "lang", "hidden", "tabIndex", "autoFocus", "disabled"]);
const AppHostContext = React.createContext<{ tag: string; attributes: Record<string, unknown> }>({
    tag: "div",
    attributes: {},
});

const AppHost = React.forwardRef<HTMLElement, React.HTMLAttributes<HTMLElement>>((props, ref) => {
    const { tag, attributes } = React.useContext(AppHostContext);
    return React.createElement(tag, { ...props, ...attributes, ref });
});
AppHost.displayName = "AppHost";

/** App */
const App = (props: AppProps) => {
    const { children, loading_state } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const attributes = Object.fromEntries(
        Object.entries(props).filter(
            ([name]) => ROOT_ATTRIBUTES.has(name) || name.startsWith("data-") || name.startsWith("aria-")
        )
    );
    if (getLoadingState(loading_state)) attributes["data-dash-is-loading"] = true;
    const message = resolved.message as Record<string, unknown> | undefined;
    if (typeof message?.getContainer === "string") {
        const selector = message.getContainer;
        resolved.message = {
            ...message,
            getContainer: () => document.querySelector<HTMLElement>(selector) ?? document.body,
        };
    }
    const notification = resolved.notification as Record<string, unknown> | undefined;
    if (typeof notification?.getContainer === "string") {
        const selector = notification.getContainer;
        resolved.notification = {
            ...notification,
            getContainer: () => document.querySelector<HTMLElement>(selector) ?? document.body,
        };
    }
    for (const name of Object.keys(attributes)) delete resolved[name];
    const Component = AntdApp as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <AppHostContext.Provider
            value={{ tag: typeof props.component === "string" ? props.component : "div", attributes }}
        >
            <Component {...resolved} component={props.component === false ? false : AppHost}>
                {renderDashSlot(children)}
            </Component>
        </AppHostContext.Provider>
    );
};

export default App;
