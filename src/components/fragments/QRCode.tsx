import React from "react";
import AntdQRCode from "antd/es/qr-code";
import { QRCodeProps } from "props/dataDisplay/QRCode";
import { getLoadingState } from "utils/dash3";
import { resolveAntdProps } from "utils/antd";

/** QRCode */
const QRCode = (props: QRCodeProps) => {
    const { loading_state, n_refresh, setProps } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    delete resolved.n_refresh;
    const refresh = () => setProps?.({ n_refresh: (n_refresh || 0) + 1 });
    const isCustomRefresh = (target: EventTarget | null) =>
        (target as HTMLElement | null)?.closest?.(".dac-qr-code-status-refresh");

    const handleClick = (event: React.MouseEvent<HTMLDivElement>) => {
        if (isCustomRefresh(event.target)) {
            refresh();
        }
    };

    const handleKeyDown = (event: React.KeyboardEvent<HTMLDivElement>) => {
        if (isCustomRefresh(event.target) && (event.key === "Enter" || event.key === " ")) {
            event.preventDefault();
            refresh();
        }
    };

    return (
        <AntdQRCode
            {...(resolved as unknown as React.ComponentProps<typeof AntdQRCode>)}
            onClick={handleClick}
            onKeyDown={handleKeyDown}
            onRefresh={refresh}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default QRCode;
