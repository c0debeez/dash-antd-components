/* eslint-disable @typescript-eslint/no-explicit-any */
import React from "react";
import { ButtonConfigProps, FunctionProps } from "props/general/Button";
import { ChildrenProps, DashNode } from "props/shared/common";
import { DashBaseProps, DashStyle, PersistenceProps } from "props/shared/dash";
import { AntdComponentProps, JSONValue } from "props/shared/antd";

export interface AffixProps extends AntdComponentProps, ChildrenProps {
    /** Offset from top of viewport in pixels. */
    offsetTop?: number;
    /** Offset from bottom of viewport in pixels. */
    offsetBottom?: number;
    /** CSS selector for the scroll container. */
    target?: string;
    /** Whether the content is currently affixed. */
    affixed?: boolean;
}

export interface AppNotificationConfig {
    top?: number;
    bottom?: number;
    duration?: number | false;
    showProgress?: boolean;
    pauseOnHover?: boolean;
    prefixCls?: string;
    getContainer?: string | FunctionProps;
    placement?: "top" | "topLeft" | "topRight" | "bottom" | "bottomLeft" | "bottomRight";
    maxCount?: number;
    rtl?: boolean;
    stack?: boolean | { threshold?: number };
    classNames?: Record<string, string> | FunctionProps;
    styles?: Record<string, DashStyle> | FunctionProps;
}

export interface AppProps extends AntdComponentProps, ChildrenProps {
    /** Host element name, or false to omit the root element. With false, root styles, class names, and DOM attributes cannot be applied. */
    component?: string | false;
    /** Message instance configuration shared by all descendant Message components. Python typing is supplied by dash_prop_typing.py. */
    message?: any;
    /** Notification instance configuration shared by descendant Notification components. Python typing is supplied by dash_prop_typing.py. */
    notification?: AppNotificationConfig;
}

export interface BorderBeamProps extends DashBaseProps {
    /** Content decorated by the border beam. */
    children?: React.ReactNode;
    /** Prefix used for Ant Design CSS classes. */
    prefixCls?: string;
    /** Time in seconds for one full loop. Default: 6. */
    duration?: number;
    /** Number of evenly distributed beams rendered around the border. Default: 1 */
    count?: number;
    /** Per-beam settings. When supplied, the array length determines the beam count. */
    items?: Array<{
        color?: string | Array<{ color: string; percent: number }>;
        lineWidth?: number | string;
        outset?: number | string;
        size?: number | string;
    }>;
    /** A solid color or gradient stops with percent values from 0 to 100. */
    color?: string | Array<{ color: string; percent: number }>;
    /** Width of the animated line. Default: 1px. */
    lineWidth?: number | string;
    /** Distance between the beam layer and the container edge; use 0 for clipped containers. */
    outset?: number | string;
    /** Size of the visible beam segment. Default: 100px. */
    size?: number | string;
}

export interface WaveConfigProps {
    /** Whether to disable the interaction wave effect. Default: false */
    disabled?: boolean;
    /** Named JavaScript function reference used to render a custom wave effect. */
    showEffect?: FunctionProps;
    /** DOM event that triggers the wave effect. Default: click */
    triggerType?: "click" | "pointerdown" | "pointerup" | "mousedown" | "mouseup";
}

export interface ThemeConfigProps {
    /** Seed and alias Design Token overrides. */
    token?: any;
    /** Component Token and component-level alias token overrides. */
    components?: any;
    /** Theme algorithm name, or an array of algorithm names. Supports "default", "dark", and "compact". */
    algorithm?: "default" | "dark" | "compact" | Array<"default" | "dark" | "compact">;
    /** Whether to inherit the theme from an outer ConfigProvider. Default: true */
    inherit?: boolean;
    /** Whether to enable hashed CSS class names. Default: true */
    hashed?: boolean;
    /** CSS variable mode configuration. */
    cssVar?: {
        /** CSS variable prefix. Default: ant */
        prefix?: string;
        /** Unique theme key. */
        key?: string;
    };
    /** Whether to use zero-runtime styles. Default: false */
    zeroRuntime?: boolean;
}

export interface ConfigProviderProps extends PersistenceProps {
    /** Components configured by this provider. */
    children?: React.ReactNode;
    /** Unique ID used to identify the component in Dash callbacks. */
    id?: string;
    /** Unique React list key. */
    key?: React.Key;
    /** Update props to trigger Dash callbacks. */
    setProps?: DashBaseProps["setProps"];
    /** Dash loading state. */
    loading_state?: DashBaseProps["loading_state"];
    /** Global CSS class prefix. Default: ant */
    prefixCls?: string;
    /** Icon CSS class prefix. Default: anticon */
    iconPrefixCls?: string;
    /**
     * Built-in Ant Design locale name or a custom locale configuration.
     * Official names use the language_REGION format, for example "zh_CN" and "en_US".
     * The common aliases "zh-cn", "en-us", "zh", and "en" are also accepted.
     * Simplified Chinese and English load synchronously; other built-in locales and
     * their matching Day.js data load on demand and are cached.
     * Defaults to Simplified Chinese.
     */
    locale?: string | object;
    /** Component direction. Default: ltr */
    direction?: "ltr" | "rtl";
    /** Theme configuration using Design Tokens, component tokens, and named preset algorithms. */
    theme?: ThemeConfigProps;
    /** Whether child components are disabled. */
    componentDisabled?: boolean;
    /** Global component variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
    /** Global component size. */
    componentSize?: "small" | "medium" | "large";
    /** Whether virtual scrolling is enabled. */
    virtual?: boolean;
    /** Match the trigger width or specify a popup width in pixels. */
    popupMatchSelectWidth?: boolean | number;
    /** Popup overflow boundary. */
    popupOverflow?: "viewport" | "scroll";
    /** Content Security Policy configuration. */
    csp?: { nonce?: string };
    /** Named function reference returning the global target container. */
    getTargetContainer?: FunctionProps;
    /** Named function reference returning the popup container. */
    getPopupContainer?: FunctionProps;
    /** Fixed empty-state content or a named render function reference. */
    renderEmpty?: DashNode | FunctionProps;
    /** Development warning configuration. */
    warning?: { strict?: boolean };
    /** Alert global configuration. */
    alert?: any;
    /** AutoComplete global configuration, including allowClear. */
    autoComplete?: any;
    /** Affix global configuration. */
    affix?: any;
    /** Anchor global configuration. */
    anchor?: any;
    /** App global configuration. */
    app?: any;
    /** Avatar global configuration. */
    avatar?: any;
    /** Badge global configuration. */
    badge?: any;
    /** BorderBeam global configuration. */
    borderBeam?: any;
    /** Breadcrumb global configuration. */
    breadcrumb?: any;
    /** Button global configuration. */
    button?: ButtonConfigProps;
    /** Calendar global configuration. */
    calendar?: any;
    /** Card global configuration. */
    card?: any;
    /** Card.Meta global configuration. */
    cardMeta?: any;
    /** Carousel global configuration. */
    carousel?: any;
    /** Cascader global configuration. */
    cascader?: any;
    /** Checkbox global configuration. */
    checkbox?: any;
    /** Collapse global configuration. */
    collapse?: any;
    /** ColorPicker global configuration. */
    colorPicker?: any;
    /** DatePicker global configuration. */
    datePicker?: any;
    /** Descriptions global configuration. */
    descriptions?: any;
    /** Divider global configuration. */
    divider?: any;
    /** Drawer global configuration. */
    drawer?: any;
    /** Dropdown global configuration. */
    dropdown?: any;
    /** Empty global configuration. */
    empty?: any;
    /** Flex global configuration. */
    flex?: any;
    /** FloatButton global configuration. */
    floatButton?: any;
    /** FloatButton.Group global configuration. */
    floatButtonGroup?: any;
    /** Form global configuration. */
    form?: any;
    /** Image global configuration. */
    image?: any;
    /** Input global configuration. */
    input?: any;
    /** InputNumber global configuration. */
    inputNumber?: any;
    /** Input.Password global configuration. */
    inputPassword?: any;
    /** Input.Search global configuration. */
    inputSearch?: any;
    /** Input.OTP global configuration. */
    otp?: any;
    /** Layout global configuration. */
    layout?: any;
    /** List global configuration. */
    list?: any;
    /** Listy global configuration. */
    listy?: any;
    /** Masonry global configuration. */
    masonry?: any;
    /** Mentions global configuration. */
    mentions?: any;
    /** Menu global configuration. */
    menu?: any;
    /** Message global configuration. */
    message?: any;
    /** Modal global configuration. */
    modal?: any;
    /** Notification global configuration. */
    notification?: any;
    /** Pagination global configuration. */
    pagination?: any;
    /** Popconfirm global configuration. */
    popconfirm?: any;
    /** Popover global configuration. */
    popover?: any;
    /** Progress global configuration. */
    progress?: any;
    /** QRCode global configuration. */
    qrcode?: any;
    /** Radio global configuration. */
    radio?: any;
    /** RangePicker global configuration. */
    rangePicker?: any;
    /** Rate global configuration. */
    rate?: any;
    /** Result global configuration. */
    result?: any;
    /** Ribbon global configuration. */
    ribbon?: any;
    /** Segmented global configuration. */
    segmented?: any;
    /** Select global configuration. */
    select?: any;
    /** Skeleton global configuration. */
    skeleton?: any;
    /** Slider global configuration. */
    slider?: any;
    /** Space global configuration. */
    space?: any;
    /** Spin global configuration. */
    spin?: any;
    /** Splitter global configuration. */
    splitter?: any;
    /** Statistic global configuration. */
    statistic?: any;
    /** Steps global configuration. */
    steps?: any;
    /** Switch global configuration. */
    switch?: any;
    /** Table global configuration. */
    table?: any;
    /** Tabs global configuration. */
    tabs?: any;
    /** Tag global configuration. */
    tag?: any;
    /** TextArea global configuration. */
    textArea?: any;
    /** TimePicker global configuration. */
    timePicker?: any;
    /** Timeline global configuration. */
    timeline?: any;
    /** Tooltip global configuration. */
    tooltip?: any;
    /** Tour global configuration. */
    tour?: any;
    /** Transfer global configuration. */
    transfer?: any;
    /** Tree global configuration. */
    tree?: any;
    /** TreeSelect global configuration. */
    treeSelect?: any;
    /** Typography global configuration. */
    typography?: any;
    /** Upload global configuration. */
    upload?: any;
    /** Watermark global configuration. */
    watermark?: any;
    /** Global wave-effect configuration. */
    wave?: WaveConfigProps;
}

export interface ImgCropProps extends DashBaseProps {
    /** The Upload component whose selected image is cropped before upload. */
    children: React.ReactNode;
    /** Cropped image quality from 0 to 1. Default: 0.4 */
    quality?: number;
    /** Fill color used when the cropped image is smaller than the canvas. Default: white */
    fillColor?: string;
    /** Whether to show the zoom slider. Default: true */
    zoomSlider?: boolean;
    /** Whether to show the rotation slider. Default: false */
    rotationSlider?: boolean;
    /** Whether to show the crop aspect slider. Default: false */
    aspectSlider?: boolean;
    /** Whether to show a reset button for zoom, rotation, and aspect. Default: false */
    showReset?: boolean;
    /** Reset button text. */
    resetText?: string;
    /** Crop area aspect ratio expressed as width divided by height. Default: 1 */
    aspect?: number;
    /** Minimum zoom factor. Default: 1 */
    minZoom?: number;
    /** Maximum zoom factor. Default: 3 */
    maxZoom?: number;
    /** Minimum crop aspect ratio. Default: 0.5 */
    minAspect?: number;
    /** Maximum crop aspect ratio. Default: 2 */
    maxAspect?: number;
    /** Shape of the crop area. Default: rect */
    cropShape?: "rect" | "round";
    /** Whether to show a thirds grid over the crop area. Default: false */
    showGrid?: boolean;
    /** Additional JSON-safe react-easy-crop props. Existing managed props cannot be overridden. */
    cropperProps?: any;
    /** Class name applied to the crop modal. */
    modalClassName?: string;
    /** Crop modal title. Default: Edit image */
    modalTitle?: string;
    /** Crop modal width. */
    modalWidth?: number | string;
    /** Crop modal confirm button text. */
    modalOk?: string;
    /** Crop modal cancel button text. */
    modalCancel?: string;
    /** Additional JSON-safe Ant Design Modal props. Managed modal props cannot be overridden. */
    modalProps?: Record<string, JSONValue>;
    /** Named function reference invoked before the crop modal opens. Return false to skip cropping. */
    beforeCrop?: FunctionProps;
    /** Number of crop modal cancel actions. */
    n_modal_cancel?: number;
    /** Number of crop modal confirm actions. */
    n_modal_ok?: number;
}

export interface StyleProviderProps {
    /** Unique ID to identify this component in Dash callbacks. */
    id?: string;
    /** A unique identifier for the component, used to improve performance by React.js while rendering components. */
    key?: React.Key;
    /** Update props to trigger callbacks. */
    setProps?: DashBaseProps["setProps"];
    /** Object that holds the loading state object coming from dash-renderer. */
    loading_state?: DashBaseProps["loading_state"];
    /** Components whose Ant Design CSS-in-JS style behavior is configured by this provider. */
    children?: React.ReactNode;
    /** Whether to wrap antd styles in a CSS cascade layer to lower antd style priority. */
    layer?: boolean;
    /** Hash selector priority. Set to "high" to remove the default :where priority lowering. */
    hashPriority?: "low" | "high";
    /** Whether to render inline style for SSR fallback. */
    ssrInline?: boolean;
    /** CSS-in-JS transformers to apply. Supported values: "legacyLogicalProperties", "autoPrefix", "px2rem". */
    transformers?: Array<"legacyLogicalProperties" | "autoPrefix" | "px2rem">;
    /** Options passed to the px2rem transformer when "px2rem" is enabled. */
    px2rem?: {
        rootValue?: number;
        precision?: number;
        mediaQuery?: boolean;
    };
}
