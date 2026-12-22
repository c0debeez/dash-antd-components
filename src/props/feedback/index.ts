/* eslint-disable @typescript-eslint/no-explicit-any */
import React from "react";
import { ChildrenProps, DisabledProps, FunctionProps, SemanticDOMProps } from "props/shared/common";
import { DashBaseProps, DashStyle } from "props/shared/dash";
import {
    AntdComponentProps,
    ClosableConfig,
    DrawerClosableConfig,
    FocusableConfig,
    JSONValue,
    MaskConfig,
    OpenStateProps,
    Placement,
} from "props/shared/antd";

export interface AlertProps extends AntdComponentProps, SemanticDOMProps {
    /** Alert title. */
    title?: React.ReactNode;
    /** Alert description. */
    description?: React.ReactNode;
    /** Alert type. */
    type?: "success" | "info" | "warning" | "error";
    /** Alert visual variant. */
    variant?: "outlined" | "filled";
    /** Whether the alert can be closed, or its JSON-safe close configuration. */
    closable?: boolean | ClosableConfig;
    /** Whether to show the icon. */
    showIcon?: boolean;
    /** Alert action. */
    action?: React.ReactNode;
    /** Alert banner mode. */
    banner?: boolean;
    /** Custom status icon. */
    icon?: React.ReactNode;
    /** ARIA role of the alert. */
    role?: string;
    /** Number of close actions. */
    n_close?: number;
    /** Number of completed close animations. */
    n_after_close?: number;
}

export interface DrawerProps extends AntdComponentProps, ChildrenProps, OpenStateProps, SemanticDOMProps {
    /** Drawer title. */
    title?: React.ReactNode;
    /** Drawer size. */
    size?: "default" | "large" | string | number;
    /** Maximum resizable size. */
    maxSize?: number;
    /** Initial uncontrolled size. */
    defaultSize?: string | number;
    /** Whether the drawer is resizable. The completed size is emitted through drawerSize. */
    resizable?: boolean;
    /** Whether the drawer can be closed, or its JSON-safe close configuration. */
    closable?: boolean | DrawerClosableConfig;
    /** Whether to show the mask, or its JSON-safe configuration. */
    mask?: boolean | MaskConfig;
    /** Extra content. */
    extra?: React.ReactNode;
    /** Footer content. */
    footer?: React.ReactNode;
    /** Drawer placement. */
    placement?: "top" | "right" | "bottom" | "left";
    /** Whether to render a loading skeleton. */
    loading?: boolean;
    /** Whether to destroy content after hiding. */
    destroyOnHidden?: boolean;
    /** Render hidden drawer content eagerly. */
    forceRender?: boolean;
    /** Push behavior for nested drawers. */
    push?: boolean | { distance?: string | number };
    /** Focus management configuration. */
    focusable?: FocusableConfig;
    /** Whether to focus the drawer after opening. */
    autoFocus?: boolean;
    /** Close when pressing Escape. */
    keyboard?: boolean;
    /** Drawer mount selector, false, or named function reference. */
    getContainer?: string | false | FunctionProps;
    /** Named function reference used to render the drawer node. */
    drawerRender?: FunctionProps;
    /** Root inline style. */
    rootStyle?: DashStyle;
    /** Drawer z-index. Defaults to 1300 so overlays remain above fixed application headers. */
    zIndex?: number;
    /** Custom close icon. */
    closeIcon?: React.ReactNode;
    /** Last completed drawer size, synchronized when resizing ends. */
    drawerSize?: number;
    /** Number of close actions. */
    n_close?: number;
    /** Number of resize-start actions. */
    n_resize_start?: number;
    /** Number of completed resize actions. */
    n_resize_end?: number;
}

export interface ModalProps extends AntdComponentProps, ChildrenProps, OpenStateProps, SemanticDOMProps {
    /** Modal title. */
    title?: React.ReactNode;
    /** Whether to show the close button, or its JSON-safe configuration. */
    closable?: boolean | ClosableConfig;
    /** Whether to show the mask, or its JSON-safe configuration. */
    mask?: boolean | MaskConfig;
    /** Modal width. */
    width?: string | number | any;
    /** Confirm button text. */
    okText?: React.ReactNode;
    /** Cancel button text. */
    cancelText?: React.ReactNode;
    /** Footer content or a named footer render function. */
    footer?: React.ReactNode | FunctionProps;
    /** Whether the OK button is loading. */
    confirmLoading?: boolean;
    /** Whether the whole modal displays a loading skeleton. */
    loading?: boolean;
    /** Whether the modal is vertically centered. */
    centered?: boolean;
    /** Type of the OK button. */
    okType?: "primary" | "default" | "dashed" | "link" | "text";
    /** Props passed to the OK button. */
    okButtonProps?: any;
    /** Props passed to the cancel button. */
    cancelButtonProps?: any;
    /** Destroy child content after hiding. */
    destroyOnHidden?: boolean;
    /** Render hidden modal content eagerly. */
    forceRender?: boolean;
    /** Close when pressing Escape. */
    keyboard?: boolean;
    /** Lock body scrolling while open. */
    scrollLock?: boolean;
    /** Popup mount selector, false, or named function reference. */
    getContainer?: string | false | any;
    /** Root inline style. */
    rootStyle?: DashStyle;
    /** Wrapper class name. */
    wrapClassName?: string;
    /** Modal z-index. */
    zIndex?: number;
    /** Custom close icon. */
    closeIcon?: React.ReactNode;
    /** Focus management configuration. */
    focusable?: FocusableConfig;
    /** Named function reference used to render the modal node. */
    modalRender?: FunctionProps;
    /** Number of confirmation actions. */
    n_confirm?: number;
    /** Number of cancel or close actions. */
    n_cancel?: number;
    /** Number of completed close animations. */
    n_after_close?: number;
}

export interface ModalConfirmProps extends AntdComponentProps, SemanticDOMProps {
    /** Set true to open the functional modal. Reset to false after opening. */
    open?: boolean;
    /** Functional modal type. */
    type?: "info" | "success" | "error" | "warning" | "confirm";
    /** Modal title. */
    title?: React.ReactNode;
    /** Modal content. */
    content?: React.ReactNode;
    /** Custom status icon. */
    icon?: React.ReactNode;
    /** Last confirmation result. */
    confirmed?: boolean;
    /** Modal width. */
    width?: string | number | Record<string, string | number>;
    /** Confirm button text. */
    okText?: React.ReactNode;
    /** Cancel button text. */
    cancelText?: React.ReactNode;
    /** Whether to show the cancel button. */
    okCancel?: boolean;
    /** Whether the modal is centered. */
    centered?: boolean;
    /** Props passed to the OK button. */
    okButtonProps?: any;
    /** Props passed to the cancel button. */
    cancelButtonProps?: any;
    /** Whether to show the mask, or its JSON-safe configuration. */
    mask?: boolean | MaskConfig;
    /** Close when pressing Escape. */
    keyboard?: boolean;
    /** Whether the modal can be closed, or its JSON-safe configuration. */
    closable?: boolean | ClosableConfig;
    /** Custom close icon. */
    closeIcon?: React.ReactNode;
    /** Type of the OK button. */
    okType?: "primary" | "default" | "dashed" | "link" | "text";
    /** Modal z-index. */
    zIndex?: number;
    /** Number of confirmation actions. */
    n_confirm?: number;
    /** Number of cancel actions. */
    n_cancel?: number;
}

export interface PopconfirmProps
    extends AntdComponentProps, ChildrenProps, OpenStateProps, DisabledProps, SemanticDOMProps {
    /** Close on confirmation. Set false to keep the popup open until a Dash callback closes it. Defaults to true. */
    closeOnConfirm?: boolean;
    /** Popconfirm title. */
    title?: React.ReactNode | FunctionProps;
    /** Popconfirm description. */
    description?: React.ReactNode | FunctionProps;
    /** Confirm button text. */
    okText?: React.ReactNode;
    /** Cancel button text. */
    cancelText?: React.ReactNode;
    /** Placement of popup. */
    placement?: Placement;
    /** Custom confirmation icon. */
    icon?: React.ReactNode;
    /** Props passed to the OK button. */
    okButtonProps?: any;
    /** Props passed to the cancel button. */
    cancelButtonProps?: any;
    /** OK button type. */
    okType?: "primary" | "default" | "dashed" | "link" | "text";
    /** Whether to display the cancel button. */
    showCancel?: boolean;
    /** Popup trigger actions. */
    trigger?: any;
    /** Whether to display an arrow. */
    arrow?: boolean | { pointAtCenter?: boolean };
    /** Initial uncontrolled popup state. */
    defaultOpen?: boolean;
    /** Delay before opening on hover, in seconds. */
    mouseEnterDelay?: number;
    /** Delay before closing on hover, in seconds. */
    mouseLeaveDelay?: number;
    /** Popup mount selector or named function reference. */
    getPopupContainer?: string | FunctionProps;
    /** Destroy popup content after hiding. */
    destroyOnHidden?: boolean;
    /** Always refresh popup content while hidden. */
    fresh?: boolean;
    /** Popup color. */
    color?: string;
    /** Popup z-index. */
    zIndex?: number;
    /** Whether placement adjusts when outside the viewport. */
    autoAdjustOverflow?: boolean;
    /** Popup alignment configuration. */
    align?: any;
    /** Number of confirmations. Read-only; incremented by onConfirm. */
    n_confirm?: number;
    /** Number of cancellations. Read-only; incremented by onCancel. */
    n_cancel?: number;
}

export interface ProgressProps extends AntdComponentProps, SemanticDOMProps {
    /** Progress percent. */
    percent?: number;
    /** Success progress config. */
    success?: any;
    /** Progress type. */
    type?: "line" | "circle" | "dashboard";
    /** Progress status. */
    status?: "success" | "exception" | "normal" | "active";
    /** Whether to show progress info. */
    showInfo?: boolean;
    /** Stroke color. */
    strokeColor?: string | string[] | Record<string, string>;
    /** Named function reference formatting the displayed value. */
    format?: any;
    /** Stroke width. */
    strokeWidth?: number;
    /** Stroke line cap. */
    strokeLinecap?: "butt" | "square" | "round";
    /** Rail color. */
    railColor?: string;
    /** Circular gap angle. */
    gapDegree?: number;
    /** Circular gap placement. */
    gapPlacement?: "top" | "bottom" | "start" | "end";
    /** Component size. */
    size?: number | string | [number | string, number] | Record<string, JSONValue>;
    /** Step count or step configuration. */
    steps?: number | { count: number; gap: number };
    /** Percentage label placement. */
    percentPosition?: { align?: "start" | "center" | "end"; type?: "inner" | "outer" };
    /** Named function reference rounding step percentages. */
    rounding?: any;
}

export interface ResultProps extends AntdComponentProps, ChildrenProps, SemanticDOMProps {
    /** Result status. */
    status?: "success" | "error" | "info" | "warning" | "404" | "403" | "500";
    /** Result title. */
    title?: React.ReactNode;
    /** Result subtitle. */
    subTitle?: React.ReactNode;
    /** Extra content. */
    extra?: React.ReactNode;
    /** Result icon. */
    icon?: React.ReactNode;
}

export interface SkeletonProps extends AntdComponentProps, ChildrenProps, SemanticDOMProps {
    /** Whether skeleton is active. */
    active?: boolean;
    /** Whether loading state is enabled. */
    loading?: boolean;
    /** Whether to show avatar placeholder. */
    avatar?:
        | boolean
        | {
              active?: boolean;
              shape?: "circle" | "square";
              size?: "small" | "medium" | "large" | number;
          };
    /** Whether to show title placeholder. */
    title?: boolean | { width?: number | string };
    /** Whether to show paragraph placeholder. */
    paragraph?: boolean | { rows?: number; width?: number | string | Array<number | string> };
    /** Whether to render round placeholders. */
    round?: boolean;
}

export interface SkeletonElementProps extends AntdComponentProps, SemanticDOMProps {
    /** Whether the skeleton animation is active. */
    active?: boolean;
    /** Element size. */
    size?: "small" | "medium" | "large" | number;
}

export interface SkeletonAvatarProps extends SkeletonElementProps {
    /** Avatar placeholder shape. */
    shape?: "circle" | "square";
}

export interface SkeletonButtonProps extends SkeletonElementProps {
    /** Button placeholder shape. */
    shape?: "circle" | "square" | "round" | "default";
    /** Whether the placeholder fills its container width. */
    block?: boolean;
}

export interface SkeletonInputProps extends SkeletonElementProps {
    /** Whether the placeholder fills its container width. */
    block?: boolean;
}

export interface SkeletonImageProps extends AntdComponentProps, SemanticDOMProps {
    /** Whether the skeleton animation is active. */
    active?: boolean;
}

export interface SkeletonNodeProps extends AntdComponentProps, ChildrenProps, SemanticDOMProps {
    /** Whether the skeleton animation is active. */
    active?: boolean;
}

export interface SpinProps extends AntdComponentProps, ChildrenProps, SemanticDOMProps {
    /** Whether spinning is active. */
    spinning?: boolean;
    /** Delay in milliseconds. */
    delay?: number;
    /** Loading indicator. */
    indicator?: React.ReactNode;
    /** Description displayed under the indicator. */
    description?: React.ReactNode;
    /** Whether nested pattern is fullscreen. */
    fullscreen?: boolean;
    /** Spinner size. */
    size?: "small" | "medium" | "large";
    /** Determinate progress or automatic progress. */
    percent?: number | "auto";
}

export interface WatermarkProps extends AntdComponentProps, ChildrenProps {
    /** Watermark content. */
    content?: string | string[];
    /** Watermark width. */
    width?: number;
    /** Watermark height. */
    height?: number;
    /** Rotation angle. */
    rotate?: number;
    /** Watermark z-index. */
    zIndex?: number;
    /** Font options. */
    font?: {
        color?: string;
        fontFamily?: string;
        fontSize?: number;
        fontStyle?: "normal" | "italic" | "oblique";
        fontWeight?: string | number;
        textAlign?: "start" | "end" | "left" | "right" | "center";
    };
    /** Gap between watermarks. */
    gap?: [number, number];
    /** Offset of watermark. */
    offset?: [number, number];
    /** Watermark image URL. */
    image?: string;
    /** Whether to inherit the parent context. */
    inherit?: boolean;
    /** Number of times the watermark DOM was removed. */
    n_remove?: number;
}

export interface MessageProps extends DashBaseProps {
    /** Message content. Rendering this component opens the message immediately. */
    content?: React.ReactNode;
    /** Message holder configuration. When provided, this component uses a dedicated configured message instance. */
    config?: {
        /** Distance from the top of the viewport. */
        top?: string | number;
        /** Default auto-dismiss duration in seconds. */
        duration?: number;
        /** Message CSS class-name prefix. */
        prefixCls?: string;
        /** Message holder mount selector or named function reference. */
        getContainer?: string | FunctionProps;
        /** Maximum number of visible messages. */
        maxCount?: number;
        /** Whether to use right-to-left direction. */
        rtl?: boolean;
        /** Whether to stack messages after an optional threshold. */
        stack?: boolean | { threshold?: number };
    };
    /** Message type. When omitted, Ant Design renders a message without a status icon. */
    type?: "success" | "info" | "warning" | "error" | "loading";
    /** Auto-dismiss duration in seconds. Set to 0 to keep the message open. Defaults to 3. */
    duration?: number;
    /** Custom message icon. */
    icon?: React.ReactNode;
    /** Whether to pause the timer while hovering. Defaults to true. */
    pauseOnHover?: boolean;
    /** Message CSS class name. */
    className?: string;
    /** Message inline style. */
    style?: DashStyle;
    /** Message semantic DOM class names, or a named browser function. Python typing is supplied by dash_prop_typing.py. */
    classNames?: any;
    /** Message semantic DOM inline styles, or a named browser function. Python typing is supplied by dash_prop_typing.py. */
    styles?: any;
    /** Destroy the message identified by key, or all messages when key is omitted. Direct rendering opens messages and does not require an open operation. */
    operation?: string | null;
    /** Number of message clicks, corresponding to Ant Design onClick. Read-only. */
    n_clicks?: number;
    /** Number of times the message closed, corresponding to Ant Design onClose. Read-only. */
    n_close?: number;
}

export interface NotificationProps extends DashBaseProps {
    /** Notification title. Rendering this component opens the notification immediately. */
    title?: React.ReactNode;
    /** Notification description. */
    description?: React.ReactNode;
    /** Notification type. */
    type?: "success" | "info" | "warning" | "error";
    /** Unique key of the notification. The Dash component key is used when this is omitted. */
    notificationKey?: string;
    /** Auto-dismiss duration in seconds. */
    duration?: number | false;
    /** Notification placement. */
    placement?: "top" | "topLeft" | "topRight" | "bottom" | "bottomLeft" | "bottomRight";
    /** Notification actions. */
    actions?: React.ReactNode;
    /** Custom notification icon. */
    icon?: React.ReactNode;
    /** Custom close icon. */
    closeIcon?: React.ReactNode;
    /** Whether the notification is closable, or its close configuration. */
    closable?: boolean | any;
    /** Whether to show the remaining-time progress bar. */
    showProgress?: boolean;
    /** Whether to pause the timer while hovering. */
    pauseOnHover?: boolean;
    /** Accessibility role. */
    role?: "alert" | "status";
    /** Optional command for an existing notification. Omit to open on render; use destroy to close it. Open is retained for command-driven instances. Commands reset to null after handling. */
    operation?: "open" | "destroy" | null;
    /** Top offset used by the holder. */
    top?: number;
    /** Bottom offset used by the holder. */
    bottom?: number;
    /** Maximum visible notification count. */
    maxCount?: number;
    /** Right-to-left mode. */
    rtl?: boolean;
    /** Notification holder mount selector or named function reference. */
    getContainer?: string | FunctionProps;
    /** Stack configuration. */
    stack?: boolean | { threshold?: number };
    /** Notification CSS class name. */
    className?: string;
    /** Notification inline style. */
    style?: DashStyle;
    /** Notification semantic DOM class names. */
    classNames?: any;
    /** Notification semantic DOM styles. */
    styles?: any;
    /** Additional notification node attributes. */
    props?: Record<string, JSONValue>;
    /** Number of notification clicks. */
    n_clicks?: number;
    /** Number of closed notifications. */
    n_close?: number;
}
