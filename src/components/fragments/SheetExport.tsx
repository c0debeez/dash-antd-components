import { Export } from "@antv/s2-react-components/esm/components/export/export";
import "@antv/s2-react-components/dist/s2-react-components.min.css";
import ConfigProvider from "antd/es/config-provider";
import React, { useContext, useMemo } from "react";
import { getExtensionLocale } from "locales/extensionLocale";
import type { SheetExportProps } from "props/extensions/SheetExport";
import { getLoadingState } from "utils/dash3";
import SheetContext from "./sheet/context";

/** Export menu connected to the nearest parent S2 table. */
const SheetExport = (props: SheetExportProps) => {
    const sheetInstance = useContext(SheetContext);
    const { locale } = useContext(ConfigProvider.ConfigContext);
    const labels = useMemo(() => getExtensionLocale(locale?.locale).s2Export, [locale?.locale]);
    const {
        id,
        className,
        style,
        children,
        copyOriginalText = labels.copyOriginalText,
        copyFormatText = labels.copyFormatText,
        downloadOriginalText = labels.downloadOriginalText,
        downloadFormatText = labels.downloadFormatText,
        fileName,
        asyncExport,
        dropdown,
        loading_state,
        setProps: _setProps,
        tabIndex,
        role,
        dir,
        lang,
        hidden,
        ...otherProps
    } = props;
    void _setProps;

    const forwardedAttributes = Object.fromEntries(
        Object.entries(otherProps).filter(
            ([name, value]) => (name.startsWith("data-") || name.startsWith("aria-")) && value != null
        )
    );

    return (
        <span
            {...forwardedAttributes}
            id={id}
            className={className}
            style={style}
            tabIndex={tabIndex}
            role={role}
            dir={dir}
            lang={lang}
            hidden={hidden}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {sheetInstance ? (
                <Export
                    sheetInstance={sheetInstance as never}
                    copyOriginalText={copyOriginalText}
                    copyFormatText={copyFormatText}
                    downloadOriginalText={downloadOriginalText}
                    downloadFormatText={downloadFormatText}
                    fileName={fileName}
                    async={asyncExport}
                    dropdown={dropdown}
                >
                    {children}
                </Export>
            ) : (
                children
            )}
        </span>
    );
};

export default SheetExport;
