import React, { useCallback, useEffect, useRef, useState } from "react";
import AntdUpload from "antd/es/upload";
import DashSortable from "../extensions/Sortable";
import { UploadProps } from "props/antd";
import {
    normalizeUploadFileList,
    renderDashSlot,
    renderDashSlotAtPath,
    resolveAntdProps,
    sanitizeForDash,
    withDefaultConfigProvider,
} from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

type UploadRuntimeProps = UploadProps & {
    changedFile?: Record<string, unknown>;
    changeEvent?: Record<string, unknown>;
    downloadFile?: Record<string, unknown>;
    dropFiles?: Array<Record<string, unknown>>;
    n_downloads?: number;
    n_drops?: number;
    n_previews?: number;
    n_removes?: number;
    previewedFile?: Record<string, unknown>;
    removedFile?: Record<string, unknown>;
};

interface UploadAdapterProps {
    component: React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    dashProps: UploadRuntimeProps;
}

const UPLOAD_RUNTIME_ONLY_PROPS = [
    "changedFile",
    "changeEvent",
    "children",
    "downloadFile",
    "dropFiles",
    "fileList",
    "n_changes",
    "n_downloads",
    "n_drops",
    "n_previews",
    "n_removes",
    "previewedFile",
    "removedFile",
] as const;

const normalizeUploadFile = (file: unknown): Record<string, unknown> | undefined => {
    const normalized = normalizeUploadFileList(file == null ? [] : [file]);
    const first = normalized[0];
    return first && typeof first === "object" ? (first as Record<string, unknown>) : undefined;
};

const normalizeDroppedFiles = (files: FileList | null): Array<Record<string, unknown>> =>
    normalizeUploadFileList(files ? Array.from(files) : []) as Array<Record<string, unknown>>;

const readUploadThumbnail = (file: unknown): Promise<string | undefined> => {
    if (!file || typeof file !== "object") {
        return Promise.resolve(undefined);
    }
    const source = file as Record<string, unknown>;
    const blob = source.originFileObj instanceof Blob ? source.originFileObj : file instanceof Blob ? file : undefined;
    if (!blob) {
        return Promise.resolve(undefined);
    }
    return new Promise((resolve) => {
        const reader = new FileReader();
        reader.addEventListener("load", () => resolve(typeof reader.result === "string" ? reader.result : undefined));
        reader.addEventListener("error", () => resolve(undefined));
        reader.readAsDataURL(blob);
    });
};

/** Shared Dash runtime for Upload and UploadDragger. */
export const UploadAdapter = ({ component: Component, dashProps }: UploadAdapterProps) => {
    const { children, fileList, loading_state, n_changes, n_downloads, n_drops, n_previews, n_removes, setProps } =
        dashProps;
    const componentProps = { ...dashProps } as Record<string, unknown>;
    const componentPath = getContextPath();
    const [runtimeFileList, setRuntimeFileList] = useState<unknown[] | undefined>(() =>
        Array.isArray(fileList) ? fileList : undefined
    );
    const emittedFileList = useRef<unknown[] | undefined>(undefined);
    const externalFileListKey = Array.isArray(fileList) ? JSON.stringify(fileList) : "";

    useEffect(() => {
        if (!Array.isArray(fileList)) {
            setRuntimeFileList(undefined);
            return;
        }

        const normalized = normalizeUploadFileList(fileList);
        if (emittedFileList.current && JSON.stringify(normalized) === JSON.stringify(emittedFileList.current)) {
            emittedFileList.current = undefined;
            return;
        }
        setRuntimeFileList(fileList);
    }, [externalFileListKey, fileList]);

    UPLOAD_RUNTIME_ONLY_PROPS.forEach((name) => delete componentProps[name]);
    const rawItemRender = componentProps.itemRender;
    delete componentProps.itemRender;
    const resolvedProps = resolveAntdProps(componentProps);
    const resolvedItemRender = resolveProp(rawItemRender, { props: componentProps }) as
        | ((
              originNode: React.ReactElement,
              file: Record<string, unknown>,
              fileList: unknown[],
              actions: unknown
          ) => React.ReactNode)
        | undefined;
    const itemRender =
        typeof resolvedItemRender === "function"
            ? (
                  originNode: React.ReactElement,
                  file: Record<string, unknown>,
                  nextFileList: unknown[],
                  actions: unknown
              ) => {
                  const fileIndex = nextFileList.findIndex(
                      (item) => item && typeof item === "object" && (item as Record<string, unknown>).uid === file.uid
                  );
                  const rendered = resolvedItemRender(originNode, file, nextFileList, actions);
                  if (rendered && typeof rendered === "object") {
                      const descriptor = rendered as {
                          namespace?: unknown;
                          type?: unknown;
                          props?: unknown;
                      };
                      if (
                          descriptor.namespace === "dash_antd_components" &&
                          descriptor.type === "Sortable" &&
                          descriptor.props &&
                          typeof descriptor.props === "object"
                      ) {
                          const RuntimeSortable = DashSortable as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
                          return (
                              <RuntimeSortable
                                  {...(descriptor.props as Record<string, unknown>)}
                                  sortableId={String(file.uid ?? fileIndex)}
                                  index={Math.max(fileIndex, 0)}
                                  data={{ uid: file.uid }}
                              >
                                  {originNode}
                              </RuntimeSortable>
                          );
                      }
                  }
                  return renderDashSlotAtPath(
                      rendered,
                      [...componentPath, "props", "itemRender", String(file.uid ?? "file")],
                      fileIndex >= 0 ? fileIndex : null
                  );
              }
            : resolvedItemRender;
    const beforeUpload = resolvedProps.beforeUpload;
    const onBeforeUpload =
        typeof beforeUpload === "function"
            ? (...args: unknown[]) => {
                  const result = beforeUpload(...args);
                  if (result instanceof Promise) {
                      return result.then((value: unknown) =>
                          value === "LIST_IGNORE" ? AntdUpload.LIST_IGNORE : value
                      );
                  }
                  return result === "LIST_IGNORE" ? AntdUpload.LIST_IGNORE : result;
              }
            : beforeUpload;
    const onChange = useCallback(
        async (info: { event?: unknown; file?: unknown; fileList?: unknown[] }) => {
            let nextRuntimeFileList = Array.isArray(info.fileList) ? info.fileList : [];
            let nextRuntimeFile = info.file;
            const runtimeFile =
                info.file && typeof info.file === "object" ? (info.file as Record<string, unknown>) : undefined;
            setRuntimeFileList(nextRuntimeFileList);

            if (runtimeFile?.status === "done" && !runtimeFile.url && !runtimeFile.thumbUrl) {
                const thumbUrl = await readUploadThumbnail(runtimeFile);
                if (thumbUrl) {
                    nextRuntimeFile = { ...runtimeFile, thumbUrl };
                    nextRuntimeFileList = nextRuntimeFileList.map((file) =>
                        file && typeof file === "object" && (file as Record<string, unknown>).uid === runtimeFile.uid
                            ? nextRuntimeFile
                            : file
                    );
                    setRuntimeFileList(nextRuntimeFileList);
                }
            }

            const normalizedFileList = normalizeUploadFileList(nextRuntimeFileList);
            emittedFileList.current = normalizedFileList;
            setProps?.({
                changedFile: normalizeUploadFile(nextRuntimeFile),
                changeEvent: sanitizeForDash(info.event) as Record<string, unknown> | undefined,
                fileList: normalizedFileList,
                n_changes: (n_changes || 0) + 1,
            });
        },
        [n_changes, setProps]
    );
    const onPreview = useCallback(
        (file: unknown) => {
            const uploadFile = file && typeof file === "object" ? (file as Record<string, unknown>) : undefined;
            const previewUrl = uploadFile?.thumbUrl ?? uploadFile?.url;
            const listType = resolvedProps.listType;
            if (
                typeof previewUrl === "string" &&
                previewUrl &&
                (listType === undefined || listType === "text" || listType === "picture")
            ) {
                window.open(previewUrl, "_blank", "noopener,noreferrer");
            }
            setProps?.({
                previewedFile: normalizeUploadFile(file),
                n_previews: (n_previews || 0) + 1,
            });
        },
        [n_previews, resolvedProps.listType, setProps]
    );
    const onDownload = useCallback(
        (file: unknown) =>
            setProps?.({
                downloadFile: normalizeUploadFile(file),
                n_downloads: (n_downloads || 0) + 1,
            }),
        [n_downloads, setProps]
    );
    const onRemove = useCallback(
        (file: unknown) => {
            setProps?.({
                removedFile: normalizeUploadFile(file),
                n_removes: (n_removes || 0) + 1,
            });
            return true;
        },
        [n_removes, setProps]
    );
    const onDrop = useCallback(
        (event: React.DragEvent<HTMLDivElement>) =>
            setProps?.({
                dropFiles: normalizeDroppedFiles(event.dataTransfer?.files ?? null),
                n_drops: (n_drops || 0) + 1,
            }),
        [n_drops, setProps]
    );
    const renderedChildren = renderDashSlot(children);
    const guardedChildren = (
        <div
            style={{ display: "contents" }}
            onClick={(event) => {
                const target = event.target as HTMLElement;
                if (target.closest("[data-dac-upload-action]")) {
                    event.stopPropagation();
                }
            }}
        >
            {renderedChildren}
        </div>
    );

    return withDefaultConfigProvider(
        <Component
            {...resolvedProps}
            beforeUpload={onBeforeUpload}
            fileList={runtimeFileList}
            itemRender={itemRender}
            onChange={onChange}
            onDownload={onDownload}
            onDrop={onDrop}
            onPreview={onPreview}
            onRemove={onRemove}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {guardedChildren}
        </Component>,
        dashProps as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

/** Upload */
const Upload = (props: UploadProps) => (
    <UploadAdapter
        component={AntdUpload as React.ComponentType<any>} // eslint-disable-line @typescript-eslint/no-explicit-any
        dashProps={props as UploadRuntimeProps}
    />
);

export default Upload;
