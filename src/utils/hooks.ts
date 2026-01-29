import { ConfigProvider } from "antd";
import type { SizeType } from "antd/es/config-provider/SizeContext";
import type { DirectionType } from "antd/es/config-provider";

export const useConfig = () => {
    return ConfigProvider.useConfig();
};

export const useComponentDisabled = (disabled?: boolean): boolean => {
    const { componentDisabled } = ConfigProvider.useConfig();
    return componentDisabled ?? disabled ?? false;
};

export const useComponentSize = (size?: SizeType): SizeType => {
    const { componentSize } = ConfigProvider.useConfig();
    return componentSize ?? size ?? "middle";
};

export const useComponentConfig = (options?: { disabled?: boolean; size?: SizeType; direction?: DirectionType }) => {
    const config = ConfigProvider.useConfig();
    return {
        disabled: config.componentDisabled ?? options?.disabled ?? false,
        size: config.componentSize ?? options?.size ?? "middle",
    };
};
