import React from "react";
import { ConfigProviderProps } from "props/antd";
import ConfigProviderComponent from "../../fragments/ConfigProvider";
import { setPersistence } from "utils/dash3";

/** ConfigProvider */
const ConfigProvider = (props: ConfigProviderProps) => <ConfigProviderComponent {...props} />;

setPersistence(ConfigProvider as React.ComponentType<unknown>, ["theme"]);

export default ConfigProvider;
