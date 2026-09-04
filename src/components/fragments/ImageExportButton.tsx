import CameraOutlined from "@ant-design/icons/CameraOutlined";
import Button from "antd/es/button";
import useLocale from "antd/es/locale/useLocale";
import React from "react";
import { getExtensionLocale } from "locales/extensionLocale";

interface ImageExportButtonProps {
    label?: string;
    loading: boolean;
    onClick: () => void;
}

/** Shared overlay control for browser-side image exports. */
const ImageExportButton = ({ label, loading, onClick }: ImageExportButtonProps) => {
    const [, localeCode] = useLocale("Upload");
    const downloadLabel = label ?? getExtensionLocale(localeCode).downloadImage;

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
