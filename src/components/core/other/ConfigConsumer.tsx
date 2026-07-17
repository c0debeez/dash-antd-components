import { useEffect, useRef } from "react";
import AntdConfigProvider from "antd/es/config-provider";
import { ConfigConsumerProps } from "props/compound";
/** Exposes ConfigProvider.useConfig as Dash state. */
const ConfigConsumer = (props: ConfigConsumerProps) => {
    const config = AntdConfigProvider.useConfig();
    const serialized = JSON.stringify(config);
    const previous = useRef("");
    useEffect(() => {
        if (serialized !== previous.current) {
            previous.current = serialized;
            props.setProps?.({ ...config, n_changes: (props.n_changes || 0) + 1 });
        }
    }, [config, props, serialized]);
    return null;
};
export default ConfigConsumer;
