/* eslint-disable @typescript-eslint/no-explicit-any */
import React from "react";
import { ButtonConfigProps, FunctionProps } from "props/general/Button";
import {
    AccessibleAllowClearConfig,
    AllowClearConfig,
    CommonProps,
    DashNode,
    PickerComponents,
    SemanticDOMProps,
} from "props/shared/common";
import { DashBaseProps, DebounceProps, PersistenceProps } from "props/shared/dash";

type JSONValue = any;
type Size = "small" | "medium" | "middle" | "large";
type Placement =
    | "top"
    | "left"
    | "right"
    | "bottom"
    | "topLeft"
    | "topRight"
    | "bottomLeft"
    | "bottomRight"
    | "leftTop"
    | "leftBottom"
    | "rightTop"
    | "rightBottom";

export interface AntdComponentProps extends DashBaseProps, CommonProps {
    /** The children of this component. */
    children?: any;
    /** Whether the component is disabled. */
    disabled?: boolean;
}

export interface ControlledValueProps extends PersistenceProps {
    /** Current value of the component. */
    value?: JSONValue;
}

export interface OpenStateProps extends PersistenceProps {
    /** Whether the component is open. */
    open?: boolean;
}

export interface OptionsProps {
    /** Data options used by option-based components. */
    options?: any;
}

export interface ItemsProps {
    /** Item definitions used by item-based components. */
    items?: any;
}

export interface ClosableConfig extends React.AriaAttributes {
    /** Custom close icon. */
    closeIcon?: React.ReactNode;
    /** Whether the close button is disabled. */
    disabled?: boolean;
}

export interface DrawerClosableConfig extends ClosableConfig {
    /** Placement of the close button. */
    placement?: "start" | "end";
}

export interface MaskConfig {
    /** Whether the mask is rendered. */
    enabled?: boolean;
    /** Whether the mask uses the blur treatment. */
    blur?: boolean;
    /** Whether clicking the mask closes the overlay. */
    closable?: boolean;
}

export interface FocusableConfig {
    /** Whether focus is trapped inside the overlay. */
    trap?: boolean;
    /** Whether focus returns to the trigger after the overlay closes. */
    focusTriggerAfterClose?: boolean;
}

export interface AffixProps extends AntdComponentProps {
    /** Offset from top of viewport in pixels. */
    offsetTop?: number;
    /** Offset from bottom of viewport in pixels. */
    offsetBottom?: number;
    /** CSS selector for the scroll container. */
    target?: string;
    /** Whether the content is currently affixed. */
    affixed?: boolean;
}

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
    styles?: Record<string, React.CSSProperties> | FunctionProps;
}

export interface AppProps extends AntdComponentProps {
    /** Host element name, or false to omit the root element. With false, root styles, class names, and DOM attributes cannot be applied. */
    component?: string | false;
    /** Message instance configuration shared by all descendant Message components. Python typing is supplied by dash_prop_typing.py. */
    message?: any;
    /** Notification instance configuration shared by descendant Notification components. Python typing is supplied by dash_prop_typing.py. */
    notification?: AppNotificationConfig;
}

export interface AutoCompleteProps
    extends AntdComponentProps, ControlledValueProps, DebounceProps, OptionsProps, SemanticDOMProps {
    /** Current input value. */
    value?: string;
    /** Placeholder text. */
    placeholder?: React.ReactNode;
    /** Whether the dropdown is open. */
    open?: boolean;
    /**
     * Whether the popup matches the input width, or the fixed popup width.
     * Setting this to false also disables virtual scrolling.
     */
    popupMatchSelectWidth?: boolean | number;
    /** Initial value used when the component is uncontrolled. */
    defaultValue?: string;
    /** Whether the first option is automatically active. */
    defaultActiveFirstOption?: boolean;
    /**
     * Search configuration. `filterOption` accepts a boolean or a named Dash
     * function reference; search events update `searchValue`.
     */
    showSearch?:
        | true
        | {
              filterOption?: any;
          };
    /** Whether the input may be cleared. */
    allowClear?: boolean | AllowClearConfig;
    /** Custom suffix content or a named state-based render function. */
    suffix?: DashNode | FunctionProps;
    /** Whether keyboard selection backfills the input value. */
    backfill?: boolean;
    /** Initial open state of the suggestion popup. */
    defaultOpen?: boolean;
    /** Named Dash function reference used to render popup content. */
    popupRender?: FunctionProps;
    /** Named Dash function reference that returns the popup container element. */
    getPopupContainer?: FunctionProps;
    /** Text shown while no options match. */
    notFoundContent?: React.ReactNode;
    /** Input status. */
    status?: "error" | "warning";
    /** Input size. */
    size?: "small" | "medium" | "large";
    /** Variant of the input. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
    /** Whether virtual scrolling is enabled. */
    virtual?: boolean;
    /** Current search text, updated whenever the user types in the input. */
    searchValue?: string;
    /** Value of the most recently selected option. */
    selectedValue?: string;
}

export interface AvatarProps extends AntdComponentProps {
    /** Avatar image source. */
    src?: string;
    /** Alternative text for the image. */
    alt?: string;
    /** Avatar shape. */
    shape?: "circle" | "square";
    /** Gap between letters and avatar edge. */
    gap?: number;
    /** Avatar icon. */
    icon?: React.ReactNode;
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

export interface BreadcrumbProps extends AntdComponentProps, ItemsProps, SemanticDOMProps {
    /** Breadcrumb separator. */
    separator?: React.ReactNode;
}

export interface CalendarProps extends AntdComponentProps, ControlledValueProps, SemanticDOMProps {
    /** Calendar display mode. */
    mode?: "month" | "year";
    /** Whether to display fullscreen calendar. */
    fullscreen?: boolean;
    /** Whether to show week number. */
    showWeek?: boolean;
}

export interface CardProps extends DashBaseProps {
    /** The children of this component. */
    children?: any;
    /** CSS style. */
    style?: any;
    /** CSS class name. */
    className?: string;
    /** Card title. */
    title?: any;
    /** Card extra content. */
    extra?: any;
    /** Whether card is loading. */
    loading?: boolean;
    /** Whether card has hoverable style. */
    hoverable?: boolean;
    /** Card cover. */
    cover?: any;
    /** Card type. */
    type?: string;
}

export interface CarouselProps extends AntdComponentProps {
    /** Whether to autoplay. */
    autoplay?: boolean;
    /** Effect type. */
    effect?: "scrollx" | "fade";
    /** Whether to show arrows. */
    arrows?: boolean;
    /** Whether to loop slides. */
    infinite?: boolean;
}

export interface CascaderProps
    extends AntdComponentProps, ControlledValueProps, DebounceProps, OpenStateProps, OptionsProps, SemanticDOMProps {
    /** Placeholder text. */
    placeholder?: string;
    /** Initial selected path or paths. */
    defaultValue?: JSONValue;
    /** Whether the current selection may be cleared, or its clear-icon configuration. */
    allowClear?: boolean | AllowClearConfig;
    /** Select parents and children independently in multiple mode. */
    checkStrictly?: boolean;
    /** Custom suffix content or a named state-based render function. */
    suffix?: DashNode | FunctionProps;
    /** Whether the popup is initially open. */
    defaultOpen?: boolean;
    /** Whether multiple selection is enabled. */
    multiple?: boolean;
    /** Search configuration. Named function references are supported for filter, render, and sort. */
    showSearch?:
        | boolean
        | {
              autoClearSearchValue?: boolean;
              filter?: FunctionProps;
              limit?: number | false;
              matchInputWidth?: boolean;
              render?: FunctionProps;
              searchIcon?: React.ReactNode;
              searchValue?: string;
              sort?: FunctionProps;
          };
    /** Whether selecting an intermediate option immediately updates the value. */
    changeOnSelect?: boolean;
    /** Named function reference used to render the selected path. */
    displayRender?: FunctionProps;
    /** Named function reference used to render selected tags in multiple mode. */
    tagRender?: FunctionProps;
    /** Named function reference used to render the popup content. */
    popupRender?: FunctionProps;
    /** Action that expands a submenu. */
    expandTrigger?: "click" | "hover";
    /** Mapping between custom option fields and Cascader fields. */
    fieldNames?: { label?: string; value?: string; children?: string };
    /** Enable Dash async-load events, or provide a named browser loader for synchronous Ant Design integration. */
    loadData?: boolean | FunctionProps;
    /** Named function reference that returns the popup container element. */
    getPopupContainer?: FunctionProps;
    /** Custom submenu expansion icon. */
    expandIcon?: React.ReactNode;
    /** Custom lazy-loading icon. */
    loadingIcon?: React.ReactNode;
    /** Maximum number of selected tags to display. */
    maxTagCount?: number | "responsive";
    /** Content or named function rendered for omitted selected tags. */
    maxTagPlaceholder?: React.ReactNode | FunctionProps;
    /** Maximum displayed text length for each selected tag. */
    maxTagTextLength?: number;
    /** Content displayed when no options match. */
    notFoundContent?: React.ReactNode;
    /** Popup placement. */
    placement?: "bottomLeft" | "bottomRight" | "topLeft" | "topRight";
    /** Custom selector prefix. */
    prefix?: React.ReactNode;
    /** Custom selector suffix icon. */
    suffixIcon?: React.ReactNode;
    /** Custom multiple-selection remove icon. */
    removeIcon?: React.ReactNode;
    /** Strategy used to display checked tree nodes. */
    showCheckedStrategy?: "SHOW_PARENT" | "SHOW_CHILD";
    /** Named function reference used to render popup options. */
    optionRender?: FunctionProps;
    /** Selected option paths emitted after a value change. Multiple mode returns one option-object array per path. */
    selectedOptions?: Array<Record<string, JSONValue>> | Array<Array<Record<string, JSONValue>>>;
    /** Current search text emitted by the search input (read-only Dash output). */
    searchValue?: string;
    /** Option path that most recently requested asynchronous children. */
    loadedOptions?: Array<Record<string, JSONValue>>;
    /** Validation status. */
    status?: "error" | "warning";
    /** Input size. */
    size?: "small" | "medium" | "large";
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
}

export interface CheckboxProps extends AntdComponentProps, PersistenceProps {
    /** Whether the checkbox is checked. */
    checked?: boolean;
    /** Initial checked state when the component is uncontrolled. */
    defaultChecked?: boolean;
    /** Whether the checkbox is indeterminate. */
    indeterminate?: boolean;
    /** Semantic DOM class names or a named function reference. */
    classNames?: Record<string, JSONValue> | FunctionProps;
    /** Semantic DOM styles or a named function reference. */
    styles?: Record<string, JSONValue> | FunctionProps;
    /** Option identity used when the checkbox is nested in CheckboxGroup. */
    value?: string | number | boolean;
    /** Native input name. */
    name?: string;
    /** Native title text. */
    title?: string;
    /** Whether the native checkbox is required. */
    required?: boolean;
    /** An integer that represents the number of times this component lost focus. */
    n_blur?: number;
}

export interface CollapseProps extends AntdComponentProps, ItemsProps, PersistenceProps, SemanticDOMProps {
    /** Key of the active panel. */
    activeKey?: any;
    /** Accordion mode. */
    accordion?: boolean;
    /** Collapse size. */
    size?: Size;
    /** Whether to destroy inactive panels. */
    destroyOnHidden?: boolean;
}

export interface ColorPickerProps extends AntdComponentProps, ControlledValueProps, OpenStateProps {
    /** Custom color picker trigger. */
    children?: React.ReactNode;
    /** Current color. Color objects are represented as CSS strings in Dash; gradients use an array of color and percent objects. */
    value?: any;
    /** Initial uncontrolled color value. */
    defaultValue?: any;
    /** Initial uncontrolled color format. */
    defaultFormat?: "rgb" | "hex" | "hsb";
    /** Current color format. */
    format?: "rgb" | "hex" | "hsb";
    /** Color picker mode, or the modes available to switch between. */
    mode?: "single" | "gradient" | Array<"single" | "gradient">;
    /** Whether to show the color text, or a named function reference used to render it. */
    showText?: boolean | FunctionProps;
    /** Whether the selected color can be cleared. */
    allowClear?: boolean | Record<string, JSONValue>;
    /** Whether to show the popup arrow, or its pointAtCenter configuration. */
    arrow?: boolean | { pointAtCenter?: boolean };
    /** Whether alpha is disabled. */
    disabledAlpha?: boolean;
    /** Whether users are prevented from changing the color format. */
    disabledFormat?: boolean;
    /** Whether the popup is destroyed when hidden. */
    destroyOnHidden?: boolean;
    /** Placement of the color picker popup. */
    placement?: Placement;
    /** Preset color groups displayed in the picker. */
    presets?: Array<{
        /** Preset group label. */
        label: React.ReactNode;
        /** Whether the preset group is expanded initially. */
        defaultOpen?: boolean;
        /** Stable preset group key. */
        key?: React.Key;
        /** Colors contained in the preset group. */
        colors: any[];
    }>;
    /** Named function reference used to customize the color panel. */
    panelRender?: FunctionProps;
    /** Semantic DOM class names or a named function reference. */
    classNames?: Record<string, JSONValue> | FunctionProps;
    /** Semantic DOM styles or a named function reference. */
    styles?: Record<string, JSONValue> | FunctionProps;
    /** Size of the color picker trigger. */
    size?: "small" | "medium" | "large";
    /** Action that opens the color picker popup. */
    trigger?: "click" | "hover";
    /** CSS color string emitted when the latest color interaction completed. */
    completeValue?: string;
    /** Event used to synchronize value with Dash. "change" coalesces continuous updates; "changeComplete" updates only after the interaction completes. Default: change */
    valueUpdateMode?: "change" | "changeComplete";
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
    setProps: DashBaseProps["setProps"];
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

export interface HappyProviderProps extends DashBaseProps {
    /** Buttons and other Ant Design controls receiving the happy-work wave effect. */
    children?: React.ReactNode;
    /** Whether to disable the happy-work interaction effect. Default: false */
    disabled?: boolean;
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

export interface StyleProviderProps extends AntdComponentProps {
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

export interface DatePickerProps
    extends AntdComponentProps, ControlledValueProps, DebounceProps, OpenStateProps, SemanticDOMProps {
    /** Placeholder text. */
    placeholder?: any;
    /** Picker type. */
    picker?: "date" | "week" | "month" | "quarter" | "year";
    /** Date display and parsing format: a string, format list, mask configuration, or named function reference. */
    format?: any;
    /** Additional picker footer content or a named render function reference. */
    renderExtraFooter?: DashNode | FunctionProps;
    /** Whether to show time picker. */
    showTime?: any;
    /** Whether the selected date can be cleared. */
    allowClear?: boolean | AccessibleAllowClearConfig;
    /** Custom suffix content. Prefer this to suffixIcon. */
    suffix?: React.ReactNode;
    /** Whether the picker popup is initially open. */
    defaultOpen?: boolean;
    /** Named function reference returning the popup container element. */
    getPopupContainer?: FunctionProps;
    /** Component-level picker locale configuration. */
    locale?: Record<string, JSONValue>;
    /** Whether the input receives focus when mounted. */
    autoFocus?: boolean;
    /** Named function reference used to determine disabled dates. */
    disabledDate?: any;
    /** Named function reference used to determine disabled times. */
    disabledTime?: any;
    /** Whether direct text entry is disabled. */
    inputReadOnly?: boolean;
    /** Earliest selectable date, serialized as a date string. */
    minDate?: string;
    /** Latest selectable date, serialized as a date string. */
    maxDate?: string;
    /** Whether multiple dates can be selected. */
    multiple?: boolean;
    /** Whether selection requires explicit confirmation. */
    needConfirm?: boolean;
    /** Whether multiple selected dates are ordered automatically. */
    order?: boolean;
    /** Initial uncontrolled selected value. */
    defaultValue?: JSONValue;
    /** Initial calendar panel value. */
    defaultPickerValue?: JSONValue;
    /** Controlled calendar panel value. */
    pickerValue?: JSONValue;
    /** Keep invalid input text when the field loses focus. */
    preserveInvalidOnBlur?: boolean;
    /** Controlled panel mode. */
    mode?: "time" | "date" | "week" | "month" | "quarter" | "year" | "decade";
    /** Preview value displayed while navigating the panel. */
    previewValue?: JSONValue;
    /** Content rendered before the date input. */
    prefix?: React.ReactNode;
    /** Custom suffix icon. */
    suffixIcon?: React.ReactNode;
    /** Custom previous-year icon. */
    superPrevIcon?: React.ReactNode;
    /** Custom previous-panel icon. */
    prevIcon?: React.ReactNode;
    /** Custom next-panel icon. */
    nextIcon?: React.ReactNode;
    /** Custom next-year icon. */
    superNextIcon?: React.ReactNode;
    /** Named cell rendering function. */
    cellRender?: FunctionProps;
    /** Named panel rendering function. */
    panelRender?: FunctionProps;
    /** Named tag rendering function used by multiple selection. */
    tagRender?: FunctionProps;
    /** Named component factories for picker panels and footer buttons. */
    components?: PickerComponents;
    /** Placement of the picker popup. */
    placement?: Placement;
    /** Preset date definitions. Values may be serialized dates or named functions that return a date. */
    presets?: Array<{
        /** Preset label. */
        label: React.ReactNode;
        /** Preset date value or a named function that returns it. */
        value: JSONValue | FunctionProps;
    }>;
    /** Whether to show the Now shortcut. */
    showNow?: boolean;
    /** Whether to display week numbers. */
    showWeek?: boolean;
    /** Size of the date input. */
    size?: Size;
    /** Validation status. */
    status?: "error" | "warning";
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
}

export interface DescriptionsProps extends AntdComponentProps, ItemsProps, SemanticDOMProps {
    /** Descriptions title. */
    title?: React.ReactNode;
    /** Extra content. */
    extra?: React.ReactNode;
    /** Whether descriptions are bordered. */
    bordered?: boolean;
    /** Column count. */
    column?: any;
    /** Layout mode. */
    layout?: "horizontal" | "vertical";
}

export interface DrawerProps extends AntdComponentProps, OpenStateProps, SemanticDOMProps {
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
    rootStyle?: React.CSSProperties;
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

export interface EmptyProps extends AntdComponentProps, SemanticDOMProps {
    /** Empty state image. */
    image?: React.ReactNode;
    /** Empty state description. */
    description?: React.ReactNode;
}

export interface FormProps extends AntdComponentProps, SemanticDOMProps {
    /** Number of successful form submissions. */
    n_submit?: number;
    /** Number of failed form submissions. */
    n_finish_failed?: number;
    /** Form layout. */
    layout?: "horizontal" | "vertical" | "inline";
    /** Form name. */
    name?: string;
    /** Whether fields are disabled. */
    disabled?: boolean;
    /** Label column layout. */
    labelCol?: any;
    /** Wrapper column layout. */
    wrapperCol?: any;
    /** Initial form field values. */
    initialValues?: Record<string, JSONValue>;
    /** Controlled field definitions. */
    fields?: Array<Record<string, JSONValue>>;
    /** Keep field values after fields are removed. */
    preserve?: boolean;
    /** Latest successfully submitted values. */
    values?: Record<string, JSONValue>;
    /** Latest validation errors, as JSON-safe error field objects. */
    errorFields?: any[];
    /** Browser autocomplete behavior for form controls. */
    autoComplete?: string;
    /** Whether labels display a trailing colon. */
    colon?: boolean;
    /** Root element type, or false to render no root element. */
    component?: false | string;
    /** Whether form values are cleared when the form is destroyed. */
    clearOnDestroy?: boolean;
    /** Custom validation feedback icons. */
    feedbackIcons?: any;
    /** Alignment of form item labels. */
    labelAlign?: "start" | "end" | "left" | "right";
    /** Whether long labels can wrap. */
    labelWrap?: boolean;
    /** Form-level label tooltip configuration. */
    tooltip?: React.ReactNode | Record<string, JSONValue>;
    /** Style used to mark required fields. */
    requiredMark?: boolean | "optional" | FunctionProps;
    /** Whether and how to scroll to the first validation error. */
    scrollToFirstError?: boolean | any;
    /** Default size of form controls. */
    size?: Size;
    /** Validation message templates. */
    validateMessages?: any;
    /** Event names that trigger validation. */
    validateTrigger?: string | string[];
    /** Default appearance variant of form controls. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
}

export interface FormItemProps extends AntdComponentProps {
    /** Field name or nested name path. */
    name?: string | number | Array<string | number>;
    /** Field label. */
    label?: React.ReactNode;
    /** Validation rule definitions. */
    rules?: any[];
    /** Whether the field is required. */
    required?: boolean;
    /** Validation help content. */
    help?: React.ReactNode;
    /** Validation status. */
    validateStatus?: "success" | "warning" | "error" | "validating";
    /** Display feedback icon. */
    hasFeedback?: boolean | { icons?: any };
    /** Dependent field name paths. */
    dependencies?: Array<string | Array<string | number>>;
    /** Initial value for this field. */
    initialValue?: JSONValue;
    /** Child prop receiving the field value. */
    valuePropName?: string;
    /** Skip Form.Item layout wrapper. */
    noStyle?: boolean;
    /** Keep field hidden while participating in validation. */
    hidden?: boolean;
    /** Preserve value when unmounted. */
    preserve?: boolean;
    /** Tooltip for field label. */
    tooltip?: React.ReactNode | any;
    /** Label column layout for this form item. */
    labelCol?: any;
    /** Control column layout for this form item. */
    wrapperCol?: any;
    /** Additional content displayed below the control. */
    extra?: React.ReactNode;
    /** Variables available to validation message templates. */
    messageVariables?: Record<string, unknown>;
    /** Named function reference used to normalize field values. */
    normalize?: any;
    /** Whether labels display a trailing colon. */
    colon?: boolean;
    /** Named function used to derive a value from the child change event. */
    getValueFromEvent?: FunctionProps;
    /** Named function used to map a field value to child props. */
    getValueProps?: FunctionProps;
    /** Native label target id. */
    htmlFor?: string;
    /** Alignment of this form item's label. */
    labelAlign?: "start" | "end" | "left" | "right";
    /** Layout override for this form item. */
    layout?: "horizontal" | "vertical";
    /** Whether or when the item rerenders after form updates. */
    shouldUpdate?: boolean | any;
    /** Child event name used to collect the field value. */
    trigger?: string;
    /** Delay in milliseconds before validation starts. */
    validateDebounce?: number;
    /** Whether validation stops at the first failure or runs in parallel. */
    validateFirst?: boolean | "parallel";
    /** Event names that trigger validation for this field. */
    validateTrigger?: string | string[];
}

export interface ImageProps extends AntdComponentProps, SemanticDOMProps {
    /** Image source. */
    src?: string;
    /** Image width. */
    width?: string | number;
    /** Image height. */
    height?: string | number;
    /** Alternative text. */
    alt?: string;
    /** Whether preview is enabled. */
    preview?: any;
    /** Fallback image source. */
    fallback?: string;
}

export interface InputProps extends AntdComponentProps, ControlledValueProps, DebounceProps, SemanticDOMProps {
    /** Placeholder text. */
    placeholder?: string;
    /** Whether to allow clearing. */
    allowClear?: boolean | AccessibleAllowClearConfig;
    /** Maximum character count. */
    maxLength?: number;
    /** Whether to show character count. */
    showCount?: boolean | Record<string, JSONValue>;
    /** Character-count configuration. */
    count?: Record<string, JSONValue>;
    /** Input prefix. */
    prefix?: React.ReactNode;
    /** Input suffix. */
    suffix?: React.ReactNode;
    /** Browser autocomplete behavior. */
    autoComplete?: string;
    /** Whether the input receives focus when mounted. */
    autoFocus?: boolean;
    /** Initial uncontrolled input value. */
    defaultValue?: string;
    /** Whether the input value is read-only. */
    readOnly?: boolean;
    /** Input size. */
    size?: Size;
    /** Validation status. */
    status?: "error" | "warning";
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
    /** Native HTML input type. */
    type?: string;
}

export interface InputNumberProps extends AntdComponentProps, ControlledValueProps, DebounceProps, SemanticDOMProps {
    /** Show a clear button, with optional icon and accessibility settings. */
    allowClear?: boolean | AccessibleAllowClearConfig;
    /** Number of clear-button activations. Read-only. */
    n_clear?: number;
    /** Placeholder text. */
    placeholder?: string;
    /** Minimum value. */
    min?: number | string;
    /** Maximum value. */
    max?: number | string;
    /** Step value. */
    step?: number | string;
    /** Whether to show controls. */
    controls?: boolean | { upIcon?: React.ReactNode; downIcon?: React.ReactNode };
    /** Input presentation mode. */
    mode?: "input" | "spinner";
    /** Change value on wheel. */
    changeOnWheel?: boolean;
    /** Whether the input receives focus when mounted. */
    autoFocus?: boolean;
    /** Whether a pending value is committed when focus is lost. */
    changeOnBlur?: boolean;
    /** Character used as the decimal separator. */
    decimalSeparator?: string;
    /** Initial uncontrolled numeric value. */
    defaultValue?: number | string;
    /** Named function reference used to format the displayed value. */
    formatter?: any;
    /** Whether keyboard controls are enabled. */
    keyboard?: boolean;
    /** Named function reference used to parse displayed text. */
    parser?: any;
    /** Number of decimal places retained. */
    precision?: number;
    /** Content displayed before the input value. */
    prefix?: React.ReactNode;
    /** Whether the input value is read-only. */
    readOnly?: boolean;
    /** Input size. */
    size?: Size;
    /** Validation status. */
    status?: "error" | "warning";
    /** Whether values are represented as strings for high precision. */
    stringMode?: boolean;
    /** Content displayed after the input value. */
    suffix?: React.ReactNode;
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
    /** Value emitted by the most recent step action. */
    stepValue?: number | string | null;
    /** Metadata emitted by the most recent step action. */
    stepInfo?: {
        offset: number | string;
        type: "up" | "down";
        emitter: "handler" | "keyboard" | "keydown" | "wheel";
    };
}

export interface MasonryProps extends AntdComponentProps, SemanticDOMProps {
    /** Masonry item definitions. */
    items?: any;
    /** Column count. */
    columns?: any;
    /** Gap between masonry items. */
    gap?: number | string;
}

export interface MentionsProps
    extends AntdComponentProps, ControlledValueProps, DebounceProps, OptionsProps, SemanticDOMProps {
    /** Placeholder text. */
    placeholder?: string;
    /** Mention prefix. */
    prefix?: string | string[];
    /** Split text. */
    split?: string;
    /** Whether to allow clearing. */
    allowClear?: boolean | AccessibleAllowClearConfig;
    /** Automatically resize the textarea. */
    autoSize?: boolean | { minRows?: number; maxRows?: number };
    /** Whether the input receives focus when mounted. */
    autoFocus?: boolean;
    /** Initial uncontrolled mentions value. */
    defaultValue?: string;
    /** Whether or how mention options are filtered. */
    filterOption?: boolean | any;
    /** Named function reference returning the popup container. */
    getPopupContainer?: any;
    /** Placement of the suggestions popup. */
    placement?: "top" | "bottom";
    /** Whether suggestions are loading. */
    loading?: boolean;
    /** Content displayed when no suggestion matches. */
    notFoundContent?: React.ReactNode;
    /** Named function reference used to render the suggestions popup. */
    popupRender?: FunctionProps;
    /** Whether the mentions input is read-only. */
    readOnly?: boolean;
    /** Visible number of text rows. */
    rows?: number;
    /** Validation status. */
    status?: "error" | "warning" | "success" | "validating";
    /** Mentions input size. */
    size?: Size;
    /** Named function used to validate search text. */
    validateSearch?: FunctionProps;
    /** Current search text. */
    searchValue?: string;
    /** Prefix associated with the current search. */
    searchPrefix?: string;
    /** Most recently selected option. */
    selectedOption?: Record<string, JSONValue>;
    /** Prefix associated with the selected option. */
    selectedPrefix?: string;
    /** Latest resize dimensions. */
    resizeInfo?: { width?: number; height?: number };
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
}

export interface MenuProps extends AntdComponentProps, ItemsProps, SemanticDOMProps {
    /** Key of the active menu item. */
    activeKey?: string;
    /** Selected menu item keys. */
    selectedKeys?: any;
    /** Open submenu keys. */
    openKeys?: any;
    /** Menu mode. */
    mode?: "vertical" | "horizontal" | "inline";
    /** Menu theme. */
    theme?: "light" | "dark";
    /** Whether multiple selection is enabled. */
    multiple?: boolean;
    /** Whether menu items are selectable. */
    selectable?: boolean;
    /** An integer that represents the number of times a menu item was clicked. */
    n_clicks?: number;
}

export interface ModalProps extends AntdComponentProps, OpenStateProps, SemanticDOMProps {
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
    rootStyle?: React.CSSProperties;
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

export interface PaginationProps extends AntdComponentProps, PersistenceProps, SemanticDOMProps {
    /** Current page number. */
    current?: number;
    /** Number of data items per page. */
    pageSize?: number;
    /** Total number of data items. */
    total?: number;
    /** Whether to show size changer. */
    showSizeChanger?: boolean;
    /** Whether to show quick jumper. */
    showQuickJumper?: boolean;
}

export interface PopconfirmProps extends AntdComponentProps, OpenStateProps, SemanticDOMProps {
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

export interface PopoverProps extends AntdComponentProps, OpenStateProps, SemanticDOMProps {
    /** Popover title. */
    title?: React.ReactNode;
    /** Popover content. */
    content?: React.ReactNode;
    /** Popup placement. */
    placement?: Placement;
    /** Trigger actions. */
    trigger?: any;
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

export interface QRCodeProps extends AntdComponentProps, SemanticDOMProps {
    /** QR code value. */
    value: string;
    /** QR code size. */
    size?: number;
    /** Error correction level. */
    errorLevel?: "L" | "M" | "Q" | "H";
    /** QR code status. */
    status?: "active" | "expired" | "loading" | "scanned";
    /** Icon URL. */
    icon?: string;
}

export interface RadioProps extends AntdComponentProps, ControlledValueProps, SemanticDOMProps {
    /** Whether the radio is checked. */
    checked?: boolean;
    /** Initial uncontrolled checked state. */
    defaultChecked?: boolean;
    /** Native name shared by radio inputs in the group. */
    name?: string;
    /** Number of blur events. */
    n_blur?: number;
}

export interface RateProps extends AntdComponentProps, ControlledValueProps {
    /** Star count. */
    count?: number;
    /** Whether half star selection is allowed. */
    allowHalf?: boolean;
    /** Whether clearing is allowed. */
    allowClear?: boolean;
    /** Custom character. */
    character?: React.ReactNode;
    /** Whether the rate control receives focus when mounted. */
    autoFocus?: boolean;
    /** Named function reference used to render each character. */
    characterRender?: any;
    /** Initial uncontrolled rating value. */
    defaultValue?: number;
    /** Whether keyboard interaction is enabled. */
    keyboard?: boolean;
    /** Tooltip text for each rating character. */
    tooltips?: Array<string | Record<string, JSONValue>>;
    /** Rate control size. */
    size?: "small" | "medium" | "large";
    /** Value currently hovered by the pointer. */
    hoverValue?: number;
    /** Number of blur events. */
    n_blur?: number;
}

export interface ResultProps extends AntdComponentProps, SemanticDOMProps {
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

export interface SegmentedProps extends AntdComponentProps, ControlledValueProps, OptionsProps, SemanticDOMProps {
    /** Whether block layout is enabled. */
    block?: boolean;
}

export interface SelectProps
    extends AntdComponentProps, ControlledValueProps, DebounceProps, OpenStateProps, OptionsProps, SemanticDOMProps {
    /** Placeholder text. */
    placeholder?: React.ReactNode;
    /** Select mode. */
    mode?: "multiple" | "tags";
    /** Whether to allow clearing. */
    allowClear?: boolean | AllowClearConfig;
    /** Browser autocomplete behavior for the search input. */
    autoComplete?: string;
    /** Custom suffix content or a named state-based render function. */
    suffix?: DashNode | FunctionProps;
    /** Whether search is enabled. */
    showSearch?:
        | boolean
        | {
              autoClearSearchValue?: boolean;
              defaultOpen?: boolean;
              filterOption?: boolean | FunctionProps;
              filterSort?: FunctionProps;
              optionFilterProp?: string | string[];
              searchValue?: string;
              searchIcon?: React.ReactNode;
          };
    /** Whether value is returned as an object containing value and label. */
    labelInValue?: boolean;
    /** Which option field is used as the selected display label. Defaults to label. */
    optionLabelProp?: string;
    /** Maximum selected tag count. */
    maxTagCount?: number | "responsive";
    /** Whether the first matching option is active by default. */
    defaultActiveFirstOption?: boolean;
    /** Initial uncontrolled popup visibility. */
    defaultOpen?: boolean;
    /** Initial uncontrolled selected value. */
    defaultValue?: JSONValue;
    /** Mapping between custom option field names and Select fields. */
    fieldNames?: Record<string, string>;
    /** Named function returning the popup container. */
    getPopupContainer?: FunctionProps;
    /** Whether to display a loading indicator. */
    loading?: boolean;
    /** Height of the virtualized option list. */
    listHeight?: number;
    /** Custom loading icon. */
    loadingIcon?: React.ReactNode;
    /** Maximum number of values that can be selected. */
    maxCount?: number;
    /** Content rendered for omitted selected tags. */
    maxTagPlaceholder?: React.ReactNode;
    /** Maximum text length for each displayed tag. */
    maxTagTextLength?: number;
    /** Icon displayed beside selected menu items. */
    menuItemSelectedIcon?: React.ReactNode;
    /** Content displayed when no options are available. */
    notFoundContent?: React.ReactNode;
    /** Named function reference used to render dropdown options. */
    optionRender?: any;
    /** Named function reference used to render the selected label. */
    labelRender?: FunctionProps;
    /** Named function reference used to render popup content. */
    popupRender?: any;
    /** Whether the popup matches the select width, or its fixed width. */
    popupMatchSelectWidth?: boolean | number;
    /** Content displayed before the selection. */
    prefix?: React.ReactNode;
    /** Custom remove icon in multiple or tags mode. */
    removeIcon?: React.ReactNode;
    /** Current search text emitted by the search input (read-only Dash output). */
    searchValue?: string;
    /** Popup placement. */
    placement?: "bottomLeft" | "bottomRight" | "topLeft" | "topRight";
    /** Select size. */
    size?: "small" | "medium" | "large";
    /** Validation status. */
    status?: "error" | "warning";
    /** Custom dropdown arrow icon. */
    suffixIcon?: React.ReactNode;
    /** Named function reference used to render selected tags. */
    tagRender?: any;
    /** Characters that split typed text into tags. */
    tokenSeparators?: string[] | FunctionProps;
    /** Select appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
    /** Whether virtual scrolling is enabled. */
    virtual?: boolean;
    /** Most recently selected option. */
    selectedOption?: Record<string, JSONValue>;
    /** Most recently selected value. */
    selectedValue?: JSONValue;
}

export interface SkeletonProps extends Omit<AntdComponentProps, "disabled">, SemanticDOMProps {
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

export interface SkeletonElementProps extends Omit<AntdComponentProps, "children" | "disabled">, SemanticDOMProps {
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
export interface SkeletonImageProps extends Omit<AntdComponentProps, "children" | "disabled">, SemanticDOMProps {
    /** Whether the skeleton animation is active. */
    active?: boolean;
}
export interface SkeletonNodeProps extends Omit<AntdComponentProps, "disabled">, SemanticDOMProps {
    /** Whether the skeleton animation is active. */
    active?: boolean;
}

export interface SliderProps extends Omit<AntdComponentProps, "disabled">, ControlledValueProps, SemanticDOMProps {
    /** IDs of accessible descriptions for a handle, or one ID per range handle. */
    ariaDescribedByForHandle?: string | string[];
    /** Minimum value. */
    min?: number;
    /** Maximum value. */
    max?: number;
    /** Step value. */
    step?: number | null;
    /** Whether range selection is enabled. */
    range?:
        | boolean
        | {
              draggableTrack?: boolean;
              editable?: boolean;
              minCount?: number;
              maxCount?: number;
          };
    /** Whether to show dots. */
    dots?: boolean;
    /** Marks on the slider track. */
    marks?: Record<string | number, React.ReactNode | { style?: Record<string, JSONValue>; label?: React.ReactNode }>;
    /** Whether to show tooltip. */
    tooltip?: {
        open?: boolean;
        placement?: Placement;
        formatter?: FunctionProps;
        autoAdjustOverflow?: boolean;
        getPopupContainer?: FunctionProps;
    };
    /** Initial uncontrolled slider value. */
    defaultValue?: number | number[];
    /** Whether the slider is disabled. */
    disabled?: boolean | Array<boolean>;
    /** Whether the track between values is filled. */
    included?: boolean;
    /** Whether keyboard interaction is enabled. */
    keyboard?: boolean;
    /** Slider direction. */
    orientation?: "horizontal" | "vertical";
    /** Whether the slider direction is reversed. */
    reverse?: boolean;
    /** Whether the slider is vertical. */
    vertical?: boolean;
    /** Controlled slider value. */
    value?: number | number[];
    /** Value emitted when the current drag or keyboard interaction completes. */
    completeValue?: number | number[];
}

export interface SpinProps extends AntdComponentProps, SemanticDOMProps {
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

export interface StatisticProps extends AntdComponentProps, SemanticDOMProps {
    /** Statistic title. */
    title?: React.ReactNode;
    /** Statistic value. */
    value?: string | number;
    /** Value precision. */
    precision?: number;
    /** Decimal separator. */
    decimalSeparator?: string;
    /** Group separator. */
    groupSeparator?: string;
    /** Prefix content. */
    prefix?: React.ReactNode;
    /** Suffix content. */
    suffix?: React.ReactNode;
}

export interface StepsProps extends AntdComponentProps, ItemsProps, PersistenceProps, SemanticDOMProps {
    /** Current step index. */
    current?: number;
    /** Initial step index. */
    initial?: number;
    /** Progress percent. */
    percent?: number;
}

export interface SwitchProps extends AntdComponentProps, PersistenceProps, SemanticDOMProps {
    /** Whether the switch is checked. */
    checked?: boolean;
    /** Checked content. */
    checkedChildren?: React.ReactNode;
    /** Unchecked content. */
    unCheckedChildren?: React.ReactNode;
    /** Whether loading state is active. */
    loading?: boolean;
    /** Initial uncontrolled checked state. */
    defaultChecked?: boolean;
    /** Initial uncontrolled value alias. */
    defaultValue?: boolean;
    /** Switch size. */
    size?: "small" | "medium";
    /** Alias for the controlled checked state. */
    value?: boolean;
    /** Checked state emitted by the latest click event. */
    clickedChecked?: boolean;
    /** Number of click events. */
    n_clicks?: number;
    /** Number of blur events. */
    n_blur?: number;
}

export interface TableProps extends AntdComponentProps, SemanticDOMProps {
    /** Table columns. */
    columns?: any;
    /** Table data source. */
    dataSource?: any;
    /** Row key field name. */
    rowKey?: string;
    /** Whether table is bordered. */
    bordered?: boolean;
    /** Whether table is loading. */
    loading?: boolean;
    /** Pagination config. */
    pagination?: any;
    /** Table size. */
    size?: "large" | "middle" | "small";
}

export interface TabsProps extends AntdComponentProps, ItemsProps, SemanticDOMProps {
    /** Current active tab key. */
    activeKey?: string;
    /** Tabs type. */
    type?: "line" | "card" | "editable-card";
    /** Tab position. */
    /** Whether tabs fill the container. */
    centered?: boolean;
}

export interface TagProps extends AntdComponentProps, SemanticDOMProps {
    /** Tag color. */
    color?: string;
    /** Whether tag can be closed. */
    closable?: boolean;
    /** Tag icon. */
    icon?: React.ReactNode;
}

export interface TimePickerProps
    extends AntdComponentProps, ControlledValueProps, DebounceProps, OpenStateProps, SemanticDOMProps {
    /** Placeholder text. */
    placeholder?: any;
    /** Time format. */
    format?: string;
    /** Whether to use 12-hour format. */
    use12Hours?: boolean;
    /** Whether the selected time can be cleared. */
    allowClear?: boolean | AccessibleAllowClearConfig;
    /** Custom suffix content. Prefer this to suffixIcon. */
    suffix?: React.ReactNode;
    /** Named component factories for picker panels and the nowButton/okButton footer buttons. */
    components?: PickerComponents;
    /** Named function reference returning the popup container element. */
    getPopupContainer?: FunctionProps;
    /** Initial uncontrolled selected value. */
    defaultValue?: JSONValue;
    /** Initial value shown when the time panel opens. */
    defaultOpenValue?: JSONValue;
    /** Controlled panel value. */
    pickerValue?: JSONValue;
    /** Preview value displayed while navigating the panel. */
    previewValue?: JSONValue;
    /** Preset time definitions. */
    presets?: Array<{
        /** Preset label. */
        label: React.ReactNode;
        /** Preset time value, or a named function that returns it. */
        value: JSONValue | FunctionProps;
    }>;
    /** Update the selected time while scrolling columns. */
    changeOnScroll?: boolean;
    /** Hide disabled time options. */
    hideDisabledOptions?: boolean;
    /** Disable direct text entry. */
    inputReadOnly?: boolean;
    /** Whether the input receives focus when mounted. */
    autoFocus?: boolean;
    /** Named function reference used to render picker cells. */
    cellRender?: any;
    /** Named function reference used to determine disabled times. */
    disabledTime?: any;
    /** Content rendered before the time input. */
    prefix?: React.ReactNode;
    /** Custom suffix icon. */
    suffixIcon?: React.ReactNode;
    /** Additional panel footer content or a named render function reference. */
    renderExtraFooter?: DashNode | FunctionProps;
    /** Interval between selectable hours. */
    hourStep?: number;
    /** Interval between selectable minutes. */
    minuteStep?: number;
    /** Whether selection requires explicit confirmation. */
    needConfirm?: boolean;
    /** Placement of the time picker popup. */
    placement?: Placement;
    /** Interval between selectable seconds. */
    secondStep?: number;
    /** Whether to show the Now shortcut. */
    showNow?: boolean;
    /** Size of the time input. */
    size?: "small" | "medium" | "large";
    /** Validation status. */
    status?: "error" | "warning" | "success" | "validating";
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
}

export interface TimelineProps extends AntdComponentProps, ItemsProps, SemanticDOMProps {
    /** Timeline mode. */
    mode?: "left" | "alternate" | "right";
    /** Reverse timeline order. */
    reverse?: boolean;
}

export interface TooltipProps extends AntdComponentProps, OpenStateProps, SemanticDOMProps {
    /** Tooltip title. */
    title?: React.ReactNode;
    /** Tooltip placement. */
    placement?: Placement;
    /** Trigger actions. */
    trigger?: any;
    /** Tooltip color. */
    color?: string;
}

export interface TourProps extends AntdComponentProps, OpenStateProps, SemanticDOMProps {
    /** Tour steps. */
    steps?: any;
    /** Current tour step index. */
    current?: number;
    /** Placement of the tour. */
    placement?: Placement | "center";
    /** Whether to show indicators. */
    indicatorsRender?: false;
}

export interface TransferProps extends AntdComponentProps, PersistenceProps, SemanticDOMProps {
    /** Transfer data source. */
    dataSource?: Array<Record<string, JSONValue>>;
    /** Target keys of the transfer list. */
    targetKeys?: Array<string | number>;
    /** Selected keys in both transfer lists. */
    selectedKeys?: Array<string | number>;
    /** Transfer titles. */
    titles?: React.ReactNode[];
    /** Transfer operation button content. */
    actions?: React.ReactNode[];
    /** Whether search is enabled. */
    showSearch?: boolean | { placeholder?: string; defaultValue?: string };
    /** Direction of the most recent move. */
    direction?: "left" | "right";
    /** Keys moved by the most recent operation. */
    moveKeys?: Array<string | number>;
    /** Whether both transfer lists are disabled. */
    disabled?: boolean;
    /** Named function reference used to filter transfer items. */
    filterOption?: FunctionProps;
    /** Fixed footer content or a named render function reference. */
    footer?: DashNode | FunctionProps;
    /** Transfer component locale text. */
    locale?: Record<string, JSONValue>;
    /** Whether items can only be moved to the target list. */
    oneWay?: boolean;
    /** Pagination configuration for transfer lists. */
    pagination?: boolean | Record<string, JSONValue>;
    /** Named function reference used to render transfer items. */
    render?: FunctionProps;
    /** Labels for select-all controls. */
    selectAllLabels?: Array<React.ReactNode | FunctionProps>;
    /** Named function used to derive item keys. */
    rowKey?: FunctionProps;
    /** Custom selections icon. */
    selectionsIcon?: React.ReactNode;
    /** Whether select-all controls are visible. */
    showSelectAll?: boolean;
    /** Validation status. */
    status?: "error" | "warning";
    /** Selected keys in the source list. */
    sourceSelectedKeys?: Array<string | number>;
    /** Selected keys in the target list. */
    targetSelectedKeys?: Array<string | number>;
    /** List associated with the most recent search. */
    searchDirection?: "left" | "right";
    /** Current transfer search text. */
    searchValue?: string;
    /** List associated with the most recent scroll. */
    scrollDirection?: "left" | "right";
    /** Latest list scroll coordinates. */
    scrollPosition?: { scrollLeft: number; scrollTop: number };
}

export interface TreeProps extends AntdComponentProps, SemanticDOMProps {
    /** Tree node data. */
    treeData?: any;
    /** Selected tree node keys. */
    selectedKeys?: any;
    /** Checked tree node keys. */
    checkedKeys?: any | { checked: any; halfChecked: any };
    /** Expanded tree node keys. */
    expandedKeys?: any;
    /** Whether checkboxes are shown. */
    checkable?: boolean;
    /** Whether to show tree lines. */
    showLine?: any;
    /** Whether to show icons. */
    showIcon?: boolean;
}

export interface TreeSelectProps
    extends AntdComponentProps, ControlledValueProps, DebounceProps, OpenStateProps, SemanticDOMProps {
    /** Tree node data with globally unique values. Use title, value, key, children and optional disabled, disableCheckbox, selectable, checkable, isLeaf or icon fields. */
    treeData?: any;
    /** Placeholder text. */
    placeholder?: string;
    /** Enable multiple selection. Automatically enabled by treeCheckable. Default: false. */
    multiple?: boolean;
    /** Enable search or configure filtering and controlled search text. Defaults to false for single selection and true for multiple selection. */
    showSearch?:
        | boolean
        | {
              autoClearSearchValue?: boolean;
              filterTreeNode?: boolean | FunctionProps;
              searchValue?: string;
              treeNodeFilterProp?: string;
              onSearch?: FunctionProps;
          };
    /** Tree checkable mode. */
    treeCheckable?: boolean;
    /** Whether the selected value can be cleared. */
    allowClear?: boolean | AllowClearConfig;
    /** Custom suffix content or a named state-based render function. */
    suffix?: DashNode | FunctionProps;
    /** Whether the popup is initially open. */
    defaultOpen?: boolean;
    /** Named function reference returning the popup container element. */
    getPopupContainer?: FunctionProps;
    /** Initial uncontrolled selected value. */
    defaultValue?: JSONValue;
    /** Custom label, value and children field names for treeData. */
    fieldNames?: { label?: string; value?: string; children?: string };
    /** Return {value, label, halfChecked} objects instead of raw values. Forced to true by treeCheckStrictly. Default: false. */
    labelInValue?: boolean;
    /** Set true to publish loadedNode and wait for a Dash treeData update, or provide a named async browser loader. False disables loading. Loading is not triggered while searching. */
    loadData?: boolean | FunctionProps;
    /** Maximum selected items in multiple mode. Ineffective with SHOW_PARENT, or SHOW_ALL without treeCheckStrictly. */
    maxCount?: number;
    /** Height of the virtualized popup list. */
    listHeight?: number;
    /** Maximum visible tags. The responsive mode has a rendering performance cost. */
    maxTagCount?: number | "responsive";
    /** Content rendered for omitted selected tags. */
    maxTagPlaceholder?: React.ReactNode | FunctionProps;
    /** Maximum text length for each selected tag. */
    maxTagTextLength?: number;
    /** Content displayed when no tree node matches. */
    notFoundContent?: React.ReactNode;
    /** Popup placement. */
    placement?: "bottomLeft" | "bottomRight" | "topLeft" | "topRight";
    /** Content rendered before the selector value. */
    prefix?: React.ReactNode;
    /** TreeSelect size. */
    size?: "small" | "medium" | "large";
    /** Match the selector width or set a numeric popup width. False also disables virtual scrolling. Default: true. */
    popupMatchSelectWidth?: boolean | number;
    /** Named function used to render popup content. */
    popupRender?: FunctionProps;
    /** Checked-node display strategy: SHOW_ALL includes parents, SHOW_PARENT collapses fully checked descendants, SHOW_CHILD shows leaves. Default: SHOW_CHILD. */
    showCheckedStrategy?: "SHOW_PARENT" | "SHOW_ALL" | "SHOW_CHILD";
    /** Custom selector suffix icon. */
    suffixIcon?: React.ReactNode;
    /** Custom tree switcher icon or named function receiving the tree node props. */
    switcherIcon?: React.ReactNode | FunctionProps;
    /** Named function used to render selected tags. */
    tagRender?: FunctionProps;
    /** Validation status. */
    status?: "error" | "warning";
    /** Make parent and child checks independent and force labelInValue to true. Default: false. */
    treeCheckStrictly?: boolean;
    /** Action that expands a tree node. */
    treeExpandAction?: false | "click" | "doubleClick";
    /** Controlled keys of asynchronously loaded nodes. Updated after loadData completes. */
    treeLoadedKeys?: Array<string | number>;
    /** Use flat {id, pId, value, title} treeData, optionally mapping id, pId and rootPId. Default: false. */
    treeDataSimpleMode?: boolean | { id?: string; pId?: string; rootPId?: string | number | null };
    /** Whether all tree nodes are expanded initially. */
    treeDefaultExpandAll?: boolean;
    /** Tree node keys expanded initially. */
    treeDefaultExpandedKeys?: any[];
    /** Controlled expanded tree node keys. */
    treeExpandedKeys?: any[];
    /** Show icons configured on treeData nodes. No default node icon is provided. Default: false. */
    treeIcon?: boolean;
    /** Show connecting lines, optionally configuring showLeafIcon. Default: false. */
    treeLine?: boolean | { showLeafIcon?: boolean | React.ReactNode | FunctionProps };
    /** Tree node field used as the selected label. */
    treeNodeLabelProp?: string;
    /** Named function reference used to render tree node titles. */
    treeTitleRender?: FunctionProps;
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
    /** Whether virtual scrolling is enabled. */
    virtual?: boolean;
    /** Selected labels emitted by the latest change. */
    selectedLabels?: JSONValue;
    /** Additional metadata emitted by the latest change. */
    changeExtra?: JSONValue;
    /** Value emitted by the latest select event. */
    selectedValue?: JSONValue;
    /** Node emitted by the latest select event. */
    selectedNode?: JSONValue;
    /** Additional metadata emitted by the latest select event. */
    selectExtra?: JSONValue;
    /** Latest search text published to Dash. Control search text through showSearch.searchValue instead. */
    searchValue?: string;
    /** Tree node whose expansion most recently requested asynchronous loading. */
    loadedNode?: JSONValue;
}

export interface TypographyProps extends AntdComponentProps, SemanticDOMProps {
    /** Typography content. */
    children?: React.ReactNode;
}

export interface UploadProps extends AntdComponentProps, PersistenceProps, SemanticDOMProps {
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
    /** Named function reference invoked before each upload. Runtime functions are accepted for wrapper integrations. */
    beforeUpload?: FunctionProps | ((file: unknown, fileList: unknown[]) => unknown);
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

export interface WatermarkProps extends AntdComponentProps {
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
    style?: React.CSSProperties;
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
    style?: React.CSSProperties;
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
