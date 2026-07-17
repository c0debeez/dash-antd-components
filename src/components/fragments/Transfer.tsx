import React, { useCallback, useMemo } from "react";
import AntdTransfer from "antd/es/transfer";
import { TransferProps } from "props/antd";
import { cleanAntdProps, getOptionLabel, normalizeTransferDataSource, withDefaultConfigProvider } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Transfer */
const Transfer = (props: TransferProps) => {
    const { children, dataSource, loading_state, n_changes, setProps } = props;
    const Component = AntdTransfer as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const normalizedDataSource = useMemo(() => normalizeTransferDataSource(dataSource), [dataSource]);
    const onChange = useCallback(
        (targetKeys: unknown, direction: "left" | "right", moveKeys: unknown[]) =>
            setProps?.({ targetKeys, direction, moveKeys, n_changes: (n_changes || 0) + 1 }),
        [n_changes, setProps]
    );
    const onSelectChange = useCallback(
        (sourceSelectedKeys: unknown[], targetSelectedKeys: unknown[]) =>
            setProps?.({ selectedKeys: [...sourceSelectedKeys, ...targetSelectedKeys] }),
        [setProps]
    );

    return withDefaultConfigProvider(
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            dataSource={normalizedDataSource}
            render={(item: Record<string, unknown>) => getOptionLabel(item)}
            onChange={onChange}
            onSelectChange={onSelectChange}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>,
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default Transfer;
