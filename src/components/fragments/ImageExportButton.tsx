import CameraOutlined from "@ant-design/icons/CameraOutlined";
import Button from "antd/es/button";
import ConfigProvider from "antd/es/config-provider";
import React, { useContext } from "react";
import { getExtensionLocale } from "locales/extensionLocale";

interface ImageExportButtonProps {
    label?: string;
    loading: boolean;
    onClick: () => void;
}

/** Shared overlay control for browser-side image exports. */
const ImageExportButton = ({ label, loading, onClick }: ImageExportButtonProps) => {
    const { locale } = useContext(ConfigProvider.ConfigContext);
    const downloadLabel = label ?? getExtensionLocale(locale?.locale).downloadImage;

    return (
        <Button
            aria-label={downloadLabel}
            className="dac-image-export-button"
            icon={<CameraOutlined />}
            loading={loading}
            onClick={onClick}
            shape="circle"
            size="small"
            title={downloadLabel}
            type="text"
            style={{
                position: "absolute",
                insetBlockStart: 8,
                insetInlineEnd: 8,
                zIndex: 10,
                pointerEvents: "auto",
            }}
        />
    );
};

export default ImageExportButton;
