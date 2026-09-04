import React from "react";
import { HappyProvider as AntdHappyProvider } from "@ant-design/happy-work-theme";
import { HappyProviderProps } from "props/other";
import { renderDashSlot } from "utils/antd";

/** HappyProvider */
const HappyProvider = ({ children, disabled = false }: HappyProviderProps) => (
    <AntdHappyProvider disabled={disabled}>{renderDashSlot(children)}</AntdHappyProvider>
);

export default HappyProvider;
