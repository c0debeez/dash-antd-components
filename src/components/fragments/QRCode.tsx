import React from "react";
import AntdQRCode from "antd/es/qr-code";
import { QRCodeProps } from "props/dataDisplay";
import { getLoadingState } from "utils/dash3";
import { resolveAntdProps } from "utils/antd";

/** QRCode */
const QRCode = (props: QRCodeProps) => {
    const { loading_state, n_refreshes, setProps } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    return (
        <AntdQRCode
            {...(resolved as unknown as React.ComponentProps<typeof AntdQRCode>)}
            onRefresh={() => setProps?.({ n_refreshes: (n_refreshes || 0) + 1 })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default QRCode;
