// src/components/core/other/ConfigProvider.tsx
import React, { useMemo } from "react";
import { ConfigProvider as AntdConfigProvider } from "antd";
import { ConfigProviderProps } from "../../../props/provider";
import { getLoadingState } from "../../../utils/dash3";

/** ConfigProvider */
const ConfigProvider = ({
    children,
    componentDisabled,
    componentSize,
    csp,
    direction = "ltr",
    iconPrefixCls = "anticon",
    prefixCls = "ant",
    popupContainerSelector,
    popupMatchSelectWidth,
    popupOverflow = "viewport",
    variant,
    virtual,
    warning,
    loading_state,
    ...others
}: ConfigProviderProps) => {
    const getPopupContainer = useMemo(() => {
        if (!popupContainerSelector) {
            return undefined;
        }
        return () => {
            const container = document.querySelector(popupContainerSelector);
            return (container as HTMLElement) || document.body;
        };
    }, [popupContainerSelector]);

    return (
        <AntdConfigProvider
            componentDisabled={componentDisabled}
            componentSize={componentSize}
            csp={csp}
            direction={direction}
            iconPrefixCls={iconPrefixCls}
            prefixCls={prefixCls}
            getPopupContainer={getPopupContainer}
            popupMatchSelectWidth={popupMatchSelectWidth as boolean}
            popupOverflow={popupOverflow}
            variant={variant}
            virtual={virtual}
            warning={warning}
            {...others}
        >
            <div data-dash-is-loading={getLoadingState(loading_state) || undefined}>{children}</div>
        </AntdConfigProvider>
    );
};

export default ConfigProvider;
