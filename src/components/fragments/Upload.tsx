import React, { useCallback } from "react";
import AntdUpload from "antd/es/upload";
import { UploadProps } from "props/antd";
import { normalizeUploadFileList, resolveAntdProps, withDefaultConfigProvider } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Upload */
const Upload = (props: UploadProps) => {
    const { children, fileList, loading_state, n_changes, setProps } = props;
    const Component = AntdUpload as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const onChange = useCallback(
        (info: { fileList?: unknown[] }) =>
            setProps?.({ fileList: normalizeUploadFileList(info.fileList), n_changes: (n_changes || 0) + 1 }),
        [n_changes, setProps]
    );

    return withDefaultConfigProvider(
        <Component
            {...resolveAntdProps(props as unknown as Record<string, unknown>)}
            fileList={fileList}
            onChange={onChange}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>,
        props as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default Upload;
