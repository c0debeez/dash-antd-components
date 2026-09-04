import { Export } from "@antv/s2-react-components/esm/components/export/export";
import "@antv/s2-react-components/dist/s2-react-components.min.css";
import useLocale from "antd/es/locale/useLocale";
import React, { useContext, useMemo } from "react";
import { getExtensionLocale } from "locales/extensionLocale";
import type { S2ExportProps } from "props/extensions/S2Export";
import { getLoadingState } from "utils/dash3";
import S2SheetContext from "./s2/context";

/** Export menu connected to the nearest parent S2 table. */
const S2Export = (props: S2ExportProps) => {
    const sheetInstance = useContext(S2SheetContext);
    const [, localeCode] = useLocale("Upload");
    const labels = useMemo(() => getExtensionLocale(localeCode).s2Export, [localeCode]);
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

export default S2Export;
