/* eslint-disable @typescript-eslint/no-explicit-any */
import { ChildrenProps, DisabledProps, FunctionProps, SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { AntdComponentProps, JSONValue } from "props/shared/antd";

export interface UploadProps
    extends AntdComponentProps, ChildrenProps, DisabledProps, PersistenceProps, SemanticDOMProps {
    /** Use a drag-and-drop upload area. Default: false */
    drag?: boolean;
    /** Native title of the upload area. */
    title?: string;
    /** Upload name. */
    name?: string;
    /** Upload target URL. */
    action?: string | FunctionProps;
    /** Controlled upload file list. */
    fileList?: Array<Record<string, JSONValue>>;
    /** Accepted file types. */
    accept?: string | { format?: string; filter?: string };
    /** Whether multiple files are allowed. */
    multiple?: boolean;
    /** Whether upload is disabled. */
    disabled?: boolean;
    /** Upload list type. */
    listType?: "text" | "picture" | "picture-card" | "picture-circle";
    /** Named function reference invoked before each upload. */
    beforeUpload?: FunctionProps;
    /** Named function reference implementing a custom upload request. */
    customRequest?: FunctionProps;
    /** Additional request data or named function reference. */
    data?: Record<string, JSONValue> | FunctionProps;
    /** Initial uncontrolled upload file list. */
    defaultFileList?: any[];
    /** Whether directory selection is enabled. */
    directory?: boolean;
    /** Capture files from the specified device source. */
    capture?: boolean | "user" | "environment";
    /** Whether the component renders its own interactive control. */
    hasControlInside?: boolean;
    /** HTTP request headers sent with uploads. */
    headers?: Record<string, string>;
    /** Named function reference used to render file icons. */
    iconRender?: any;
    /** Named function used to determine whether a file is an image. */
    isImageUrl?: FunctionProps;
    /** Named function reference used to render upload list items. */
    itemRender?: any;
    /** Maximum number of files in the upload list. */
    maxCount?: number;
    /** HTTP method used for uploads. */
    method?: "POST" | "PUT" | "PATCH" | "post" | "put" | "patch";
    /** Whether clicking the upload area opens the file dialog. */
    openFileDialogOnClick?: boolean;
    /** Upload progress indicator configuration. */
    progress?: any;
    /** Named function used to generate a local preview. */
    previewFile?: FunctionProps;
    /** Whether files can be pasted from the clipboard. */
    pastable?: boolean;
    /** Whether and how the upload list is displayed. */
    showUploadList?: boolean | Record<string, JSONValue>;
    /** Whether upload requests include credentials. */
    withCredentials?: boolean;
    /** File emitted by the latest change event. */
    changedFile?: Record<string, JSONValue>;
    /** JSON-safe details from the latest change event. */
    changeEvent?: Record<string, JSONValue>;
    /** File emitted by the latest preview event. */
    previewedFile?: Record<string, JSONValue>;
    /** File emitted by the latest download event. */
    downloadFile?: Record<string, JSONValue>;
    /** File emitted by the latest remove event. */
    removedFile?: Record<string, JSONValue>;
    /** Files emitted by the latest drop event. */
    dropFiles?: Array<Record<string, JSONValue>>;
}
