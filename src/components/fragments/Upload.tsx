import React, { useCallback, useEffect, useRef, useState } from "react";
import AntdUpload from "antd/es/upload";
import DashSortable from "../extensions/Sortable";
import { UploadProps } from "props/dataEntry/Upload";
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

const downloadUploadFile = (file: unknown) => {
    if (!file || typeof file !== "object") {
        return;
    }

    const uploadFile = file as Record<string, unknown>;
    const blob =
        uploadFile.originFileObj instanceof Blob ? uploadFile.originFileObj : file instanceof Blob ? file : undefined;
    if (blob) {
        const objectUrl = URL.createObjectURL(blob);
        const anchor = document.createElement("a");
        anchor.href = objectUrl;
        anchor.download = typeof uploadFile.name === "string" ? uploadFile.name : "download";
        anchor.style.display = "none";
        document.body.append(anchor);
        anchor.click();
        anchor.remove();
        window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
        return;
    }

    if (typeof uploadFile.url === "string" && uploadFile.url) {
        window.open(uploadFile.url, "_blank", "noopener");
    }
};

/** Shared Dash runtime for Upload and UploadDragger. */
export const UploadAdapter = ({ component: Component, dashProps }: UploadAdapterProps) => {
    const { children, fileList, loading_state, setProps } = dashProps;
    const componentProps = { ...dashProps } as Record<string, unknown>;
    const componentPath = getContextPath();
    const [runtimeFileList, setRuntimeFileList] = useState<unknown[] | undefined>(() =>
        Array.isArray(fileList) ? fileList : undefined
    );
    const emittedFileList = useRef<unknown[] | undefined>(undefined);
    const externalFileListKey = Array.isArray(fileList) ? `array:${JSON.stringify(fileList)}` : "uncontrolled";
    const synchronizedFileListKey = useRef(externalFileListKey);
    const externalFileListRef = useRef(fileList);
    externalFileListRef.current = fileList;

    useEffect(() => {
        if (synchronizedFileListKey.current === externalFileListKey) {
            return;
        }
        synchronizedFileListKey.current = externalFileListKey;
        const nextExternalFileList = externalFileListRef.current;
        if (!Array.isArray(nextExternalFileList)) {
            setRuntimeFileList(undefined);
            return;
        }

        const normalized = normalizeUploadFileList(nextExternalFileList);
        const normalizedKey = JSON.stringify(normalized);
        if (emittedFileList.current && normalizedKey === JSON.stringify(emittedFileList.current)) {
            emittedFileList.current = undefined;
            setRuntimeFileList((currentFileList) =>
                normalizedKey === JSON.stringify(normalizeUploadFileList(currentFileList))
                    ? currentFileList
                    : nextExternalFileList
            );
            return;
        }
        setRuntimeFileList(nextExternalFileList);
    }, [externalFileListKey]);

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
            const listType = resolvedProps.listType;
            const usesImagePreview =
                listType === "picture" || listType === "picture-card" || listType === "picture-circle";
            setRuntimeFileList(nextRuntimeFileList);

            if (usesImagePreview && runtimeFile?.status === "done" && !runtimeFile.url && !runtimeFile.thumbUrl) {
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
            const updates: Record<string, unknown> = {
                changedFile: normalizeUploadFile(nextRuntimeFile),
                changeEvent: sanitizeForDash(info.event) as Record<string, unknown> | undefined,
                fileList: normalizedFileList,
            };
            if (runtimeFile?.status === "removed") {
                updates.removedFile = normalizeUploadFile(nextRuntimeFile);
            }
            setProps?.(updates);
        },
        [resolvedProps.listType, setProps]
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
            });
        },
        [resolvedProps.listType, setProps]
    );
    const onDownload = useCallback(
        (file: unknown) => {
            setProps?.({
                downloadFile: normalizeUploadFile(file),
            });
            downloadUploadFile(file);
        },
        [setProps]
    );
    const onRemove = useCallback(() => true, []);
    const onDrop = useCallback(
        (event: React.DragEvent<HTMLDivElement>) => {
            const files = normalizeDroppedFiles(event.dataTransfer?.files ?? null);
            setProps?.({
                dropFiles: files,
            });
        },
        [setProps]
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
