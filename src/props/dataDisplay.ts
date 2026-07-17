import React from "react";
import { CommonProps } from "props/common";
import { DashBaseProps, PersistenceProps } from "props/dash";

export type Key = string | number;
export type JSONValue = any; // eslint-disable-line @typescript-eslint/no-explicit-any
export type FunctionReference = {
    /** Name registered below window.dashAntdFunctions. */
    function: string;
    /** Extra JSON-safe options passed to the named function. */
    options?: Record<string, JSONValue>;
};
export type SemanticClassNames = Record<string, JSONValue> | FunctionReference;
export type SemanticStyles = Record<string, JSONValue> | FunctionReference;
export type Placement =
    | "top"
    | "topLeft"
    | "topRight"
    | "bottom"
    | "bottomLeft"
    | "bottomRight"
    | "left"
    | "leftTop"
    | "leftBottom"
    | "right"
    | "rightTop"
    | "rightBottom";

export interface DataDisplayBaseProps extends DashBaseProps, CommonProps {
    /** Component content. */
    children?: React.ReactNode;
    /** JSON-safe CSS style object. */
    style?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Semantic DOM class names. */
    classNames?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Semantic DOM inline styles. */
    styles?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
}

export interface OpenStateProps extends PersistenceProps {
    /** Controlled popup or overlay state. */
    open?: boolean;
    /** Number of open-state changes. */
    n_open_changes?: number;
}

export interface AvatarProps extends DataDisplayBaseProps {
    /** Ant Design alt configuration. */
    alt?: string;
    /** Ant Design crossOrigin configuration. */
    crossOrigin?: "anonymous" | "use-credentials" | "";
    /** Ant Design draggable configuration. */
    draggable?: boolean | "true" | "false";
    /** Ant Design gap configuration. */
    gap?: number;
    /** Icon content. */
    icon?: React.ReactNode;
    /** Ant Design shape configuration. */
    shape?: "circle" | "square";
    /** Component size. */
    size?: number | "small" | "default" | "large" | Record<string, number>;
    /** Ant Design src configuration. */
    src?: string | React.ReactNode;
    /** Ant Design srcSet configuration. */
    srcSet?: string;
    /** Number of avatar clicks. */
    n_clicks?: number;
    /** Number of image loading errors. */
    n_errors?: number;
}

export interface AvatarGroupProps extends DataDisplayBaseProps {
    /** Ant Design max configuration. */
    max?: { count?: number; style?: Record<string, JSONValue>; popover?: Record<string, JSONValue> };
    /** Ant Design shape configuration. */
    shape?: "circle" | "square";
    /** Component size. */
    size?: number | "small" | "default" | "large" | Record<string, number>;
}

export interface BadgeProps extends DataDisplayBaseProps {
    /** Ant Design color configuration. */
    color?: string;
    /** Ant Design count configuration. */
    count?: React.ReactNode;
    /** Ant Design dot configuration. */
    dot?: boolean;
    /** Ant Design offset configuration. */
    offset?: Array<number | string>;
    /** Ant Design overflowCount configuration. */
    overflowCount?: number;
    /** Ant Design scrollNumberPrefixCls configuration. */
    scrollNumberPrefixCls?: string;
    /** Ant Design showZero configuration. */
    showZero?: boolean;
    /** Component size. */
    size?: "small" | "medium";
    /** Component status. */
    status?: "success" | "processing" | "default" | "error" | "warning";
    /** Ant Design text configuration. */
    text?: React.ReactNode;
    /** Title content. */
    title?: string | false | null;
}

export interface RibbonProps extends DataDisplayBaseProps {
    /** Ant Design color configuration. */
    color?: string;
    /** Popup or overlay placement. */
    placement?: "start" | "end";
    /** Ant Design text configuration. */
    text?: React.ReactNode;
}

export interface CalendarProps extends DataDisplayBaseProps, PersistenceProps {
    /** Ant Design cellRender configuration. */
    cellRender?: FunctionReference;
    /** Ant Design disabledDate configuration. */
    disabledDate?: FunctionReference;
    /** Ant Design fullCellRender configuration. */
    fullCellRender?: FunctionReference;
    /** Ant Design fullscreen configuration. */
    fullscreen?: boolean;
    /** Ant Design headerRender configuration. */
    headerRender?: FunctionReference;
    /** Ant Design locale configuration. */
    locale?: Record<string, JSONValue>;
    /** Ant Design mode configuration. */
    mode?: "month" | "year";
    /** Ant Design showWeek configuration. */
    showWeek?: boolean;
    /** ISO date string. */
    value?: string | null;
    /** Inclusive ISO date range. */
    validRange?: string[];
    /** Source reported by Calendar onSelect. */
    selectSource?: "year" | "month" | "date" | "customize";
    /** Number of changes events. */
    n_changes?: number;
    /** Number of panel changes events. */
    n_panel_changes?: number;
    /** Number of selects events. */
    n_selects?: number;
}

export interface CardProps extends DataDisplayBaseProps {
    /** Card action nodes. A Python list of Dash components is accepted. */
    actions?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Ant Design activeTabKey configuration. */
    activeTabKey?: string;
    /** Ant Design cover configuration. */
    cover?: React.ReactNode;
    /** Ant Design defaultActiveTabKey configuration. */
    defaultActiveTabKey?: string;
    /** Ant Design extra configuration. */
    extra?: React.ReactNode;
    /** Ant Design hoverable configuration. */
    hoverable?: boolean;
    /** Whether to show a loading state. */
    loading?: boolean;
    /** Component size. */
    size?: "small" | "medium";
    /** Ant Design tabBarExtraContent configuration. */
    tabBarExtraContent?: React.ReactNode;
    /** Ant Design tabList configuration. */
    tabList?: Array<Record<string, JSONValue>>;
    /** Ant Design tabProps configuration. */
    tabProps?: Record<string, JSONValue>;
    /** Title content. */
    title?: React.ReactNode;
    /** Card type. Ant Design currently accepts "inner". */
    type?: string;
    /** Ant Design variant configuration. */
    variant?: "outlined" | "borderless";
    /** Number of tab changes events. */
    n_tab_changes?: number;
}

export interface CardGridProps extends DataDisplayBaseProps {
    /** Ant Design hoverable configuration. */
    hoverable?: boolean;
}

export interface CardMetaProps extends DataDisplayBaseProps {
    /** Ant Design avatar configuration. */
    avatar?: React.ReactNode;
    /** Description content. */
    description?: React.ReactNode;
    /** Title content. */
    title?: React.ReactNode;
}

export interface CarouselProps extends DataDisplayBaseProps {
    /** Ant Design accessibility configuration. */
    accessibility?: boolean;
    /** Ant Design adaptiveHeight configuration. */
    adaptiveHeight?: boolean;
    /** Named function used to append carousel dots. */
    appendDots?: FunctionReference;
    /** Ant Design arrows configuration. */
    arrows?: boolean;
    /** Ant Design autoplay configuration. */
    autoplay?: boolean | { dotDuration?: boolean };
    /** Ant Design autoplaySpeed configuration. */
    autoplaySpeed?: number;
    /** Ant Design centerMode configuration. */
    centerMode?: boolean;
    /** Ant Design centerPadding configuration. */
    centerPadding?: string;
    /** Ant Design cssEase configuration. */
    cssEase?: string;
    /** Named function used to render paging controls. */
    customPaging?: FunctionReference;
    /** Ant Design dotPlacement configuration. */
    dotPlacement?: "top" | "bottom" | "start" | "end";
    /** Ant Design dots configuration. */
    dots?: boolean | { className?: string };
    /** Ant Design draggable configuration. */
    draggable?: boolean;
    /** Ant Design easing configuration. */
    easing?: string;
    /** Ant Design edgeFriction configuration. */
    edgeFriction?: number;
    /** Ant Design effect configuration. */
    effect?: "scrollx" | "fade";
    /** Ant Design fade configuration. */
    fade?: boolean;
    /** Ant Design focusOnSelect configuration. */
    focusOnSelect?: boolean;
    /** Ant Design infinite configuration. */
    infinite?: boolean;
    /** Ant Design initialSlide configuration. */
    initialSlide?: number;
    /** Ant Design lazyLoad configuration. */
    lazyLoad?: "ondemand" | "progressive" | "anticipated";
    /** Custom next arrow node. */
    nextArrow?: React.ReactNode;
    /** Ant Design pauseOnDotsHover configuration. */
    pauseOnDotsHover?: boolean;
    /** Ant Design pauseOnFocus configuration. */
    pauseOnFocus?: boolean;
    /** Ant Design pauseOnHover configuration. */
    pauseOnHover?: boolean;
    /** Custom previous arrow node. */
    prevArrow?: React.ReactNode;
    /** Responsive slick settings. */
    responsive?: Array<Record<string, JSONValue>>;
    /** Number of slide rows. */
    rows?: number;
    /** Whether layout direction is right-to-left. */
    rtl?: boolean;
    /** Slide element name. */
    slide?: string;
    /** Slides per row. */
    slidesPerRow?: number;
    /** Ant Design slidesToScroll configuration. */
    slidesToScroll?: number;
    /** Ant Design slidesToShow configuration. */
    slidesToShow?: number;
    /** Ant Design speed configuration. */
    speed?: number;
    /** Slide index forwarded to Ant Design slickGoTo. */
    slickGoTo?: number;
    /** Ant Design swipe configuration. */
    swipe?: boolean;
    /** Ant Design swipeToSlide configuration. */
    swipeToSlide?: boolean;
    /** Ant Design touchMove configuration. */
    touchMove?: boolean;
    /** Touch swipe threshold. */
    touchThreshold?: number;
    /** Ant Design useCSS configuration. */
    useCSS?: boolean;
    /** Whether to use CSS transforms. */
    useTransform?: boolean;
    /** Whether slides use variable widths. */
    variableWidth?: boolean;
    /** Ant Design vertical configuration. */
    vertical?: boolean;
    /** Whether vertical swiping is enabled. */
    verticalSwiping?: boolean;
    /** Ant Design waitForAnimate configuration. */
    waitForAnimate?: boolean;
    /** Current slide index reported to Dash. */
    current?: number;
    /** Ant Design previous configuration. */
    previous?: number;
    /** Number of changes events. */
    n_changes?: number;
}

export interface CollapseProps extends DataDisplayBaseProps, PersistenceProps {
    /** Ant Design accordion configuration. */
    accordion?: boolean;
    /** Ant Design activeKey configuration. */
    activeKey?: JSONValue;
    /** Ant Design bordered configuration. */
    bordered?: boolean;
    /** Ant Design collapsible configuration. */
    collapsible?: "header" | "icon" | "disabled";
    /** Ant Design destroyOnHidden configuration. */
    destroyOnHidden?: boolean;
    /** Ant Design expandIcon configuration. */
    expandIcon?: FunctionReference;
    /** Ant Design expandIconPlacement configuration. */
    expandIconPlacement?: "start" | "end";
    /** Ant Design ghost configuration. */
    ghost?: boolean;
    /** Component item definitions. */
    items?: Array<Record<string, JSONValue>>;
    /** Component size. */
    size?: "small" | "medium" | "large";
    /** Number of changes events. */
    n_changes?: number;
}

export interface DescriptionsProps extends DataDisplayBaseProps {
    /** Ant Design bordered configuration. */
    bordered?: boolean;
    /** Ant Design colon configuration. */
    colon?: boolean;
    /** Ant Design column configuration. */
    column?: JSONValue;
    /** Ant Design extra configuration. */
    extra?: React.ReactNode;
    /** Component item definitions. */
    items?: Array<Record<string, JSONValue>>;
    /** Ant Design layout configuration. */
    layout?: "horizontal" | "vertical";
    /** Component size. */
    size?: "small" | "medium" | "large";
    /** Title content. */
    title?: React.ReactNode;
}

export interface EmptyProps extends DataDisplayBaseProps {
    /** Description content. */
    description?: React.ReactNode | false;
    /** ReactNode, image URL, or the aliases "default" and "simple". */
    image?: React.ReactNode | string;
}

export interface ImageProps extends DataDisplayBaseProps, OpenStateProps {
    /** Ant Design alt configuration. */
    alt?: string;
    /** Ant Design fallback configuration. */
    fallback?: string;
    /** Ant Design height configuration. */
    height?: string | number;
    /** Ant Design placeholder configuration. */
    placeholder?: React.ReactNode | { progress?: boolean | Record<string, JSONValue> };
    /** Ant Design preview configuration. */
    preview?: boolean | Record<string, JSONValue>;
    /** Ant Design src configuration. */
    src?: string;
    /** Ant Design width configuration. */
    width?: string | number;
    /** Ant Design previewCurrent configuration. */
    previewCurrent?: number;
    /** Number of errors events. */
    n_errors?: number;
    /** Number of loads events. */
    n_loads?: number;
}

export interface ImagePreviewGroupProps extends DataDisplayBaseProps, OpenStateProps {
    /** Ant Design fallback configuration. */
    fallback?: string;
    /** Component item definitions. */
    items?: Array<string | Record<string, JSONValue>>;
    /** Ant Design preview configuration. */
    preview?: boolean | Record<string, JSONValue>;
    /** Controlled current index. */
    current?: number;
    /** Number of changes events. */
    n_changes?: number;
}

export interface TooltipBaseProps extends DataDisplayBaseProps, OpenStateProps {
    /** Ant Design align configuration. */
    align?: Record<string, JSONValue>;
    /** Ant Design arrow configuration. */
    arrow?: boolean | { pointAtCenter?: boolean };
    /** Ant Design autoAdjustOverflow configuration. */
    autoAdjustOverflow?: boolean;
    /** Ant Design color configuration. */
    color?: string;
    /** Ant Design defaultOpen configuration. */
    defaultOpen?: boolean;
    /** Ant Design destroyOnHidden configuration. */
    destroyOnHidden?: boolean;
    /** Ant Design fresh configuration. */
    fresh?: boolean;
    /** Ant Design getPopupContainer configuration. */
    getPopupContainer?: FunctionReference;
    /** Ant Design mouseEnterDelay configuration. */
    mouseEnterDelay?: number;
    /** Ant Design mouseLeaveDelay configuration. */
    mouseLeaveDelay?: number;
    /** Popup or overlay placement. */
    placement?: Placement;
    /** Ant Design trigger configuration. */
    trigger?: "hover" | "focus" | "click" | "contextMenu" | Array<"hover" | "focus" | "click" | "contextMenu">;
    /** Ant Design zIndex configuration. */
    zIndex?: number;
}

export interface TooltipProps extends TooltipBaseProps {
    /** Title content. */
    title?: React.ReactNode;
}

export interface PopoverProps extends TooltipBaseProps {
    /** Ant Design content configuration. */
    content?: React.ReactNode;
    /** Title content. */
    title?: React.ReactNode;
}

export interface QRCodeProps extends DataDisplayBaseProps {
    /** Ant Design bgColor configuration. */
    bgColor?: string;
    /** Ant Design bordered configuration. */
    bordered?: boolean;
    /** Ant Design color configuration. */
    color?: string;
    /** Ant Design errorLevel configuration. */
    errorLevel?: "L" | "M" | "Q" | "H";
    /** Icon content. */
    icon?: string;
    /** Ant Design iconSize configuration. */
    iconSize?: number | { width: number; height: number };
    /** Ant Design imageSettings configuration. */
    imageSettings?: Record<string, JSONValue>;
    /** Ant Design marginSize configuration. */
    marginSize?: number;
    /** Component size. */
    size?: number;
    /** Component status. */
    status?: "active" | "expired" | "loading" | "scanned";
    /** Ant Design statusRender configuration. */
    statusRender?: FunctionReference;
    /** Component type. */
    type?: "canvas" | "svg";
    /** Controlled component value. */
    value: string;
    /** Number of refreshes events. */
    n_refreshes?: number;
}

export interface SegmentedProps extends DataDisplayBaseProps, PersistenceProps {
    /** Ant Design block configuration. */
    block?: boolean;
    /** Initial uncontrolled value. */
    defaultValue?: Key;
    /** Whether the component is disabled. */
    disabled?: boolean;
    /** Component option definitions. */
    options: Array<Key | Record<string, JSONValue>>;
    /** Ant Design orientation configuration. */
    orientation?: "horizontal" | "vertical";
    /** Ant Design shape configuration. */
    shape?: "default" | "round";
    /** Component size. */
    size?: "small" | "medium" | "large";
    /** Controlled component value. */
    value?: Key;
    /** Ant Design vertical configuration. */
    vertical?: boolean;
    /** Number of changes events. */
    n_changes?: number;
}

export interface StatisticProps extends DataDisplayBaseProps {
    /** Ant Design decimalSeparator configuration. */
    decimalSeparator?: string;
    /** Ant Design formatter configuration. */
    formatter?: FunctionReference;
    /** Ant Design groupSeparator configuration. */
    groupSeparator?: string;
    /** Whether to show a loading state. */
    loading?: boolean;
    /** Ant Design precision configuration. */
    precision?: number;
    /** Ant Design prefix configuration. */
    prefix?: React.ReactNode;
    /** Ant Design suffix configuration. */
    suffix?: React.ReactNode;
    /** Title content. */
    title?: React.ReactNode;
    /** Controlled component value. */
    value?: string | number;
    /** Ant Design valueRender configuration. */
    valueRender?: FunctionReference;
}

export interface StatisticTimerProps extends StatisticProps {
    /** Ant Design format configuration. */
    format?: string;
    /** Component type. */
    type: "countdown" | "countup";
    /** Number of finishes events. */
    n_finishes?: number;
    /** Number of changes events. */
    n_changes?: number;
}

export interface TableProps extends DataDisplayBaseProps, PersistenceProps {
    /** Ant Design bordered configuration. */
    bordered?: boolean;
    /** Table column definitions. */
    columns?: JSONValue[];
    /** Ant Design components configuration. */
    components?: Record<string, JSONValue>;
    /** Table row data. */
    dataSource?: JSONValue[];
    /** Ant Design expandable configuration. */
    expandable?: Record<string, JSONValue>;
    /** Ant Design footer configuration. */
    footer?: FunctionReference;
    /** Whether to show a loading state. */
    loading?: boolean | Record<string, JSONValue>;
    /** Ant Design locale configuration. */
    locale?: Record<string, JSONValue>;
    /** Ant Design pagination configuration. */
    pagination?: boolean | Record<string, JSONValue>;
    /** Ant Design rowClassName configuration. */
    rowClassName?: string | FunctionReference;
    /** Ant Design rowKey configuration. */
    rowKey?: string | FunctionReference;
    /** Ant Design rowSelection configuration. */
    rowSelection?: Record<string, JSONValue>;
    /** Ant Design scroll configuration. */
    scroll?: Record<string, JSONValue>;
    /** Ant Design showHeader configuration. */
    showHeader?: boolean;
    /** Ant Design showSorterTooltip configuration. */
    showSorterTooltip?: boolean | Record<string, JSONValue>;
    /** Table summary content rendered inside the Ant Design summary context. */
    summary?: React.ReactNode;
    /** Component size. */
    size?: "small" | "medium" | "large";
    /** Ant Design sortDirections configuration. */
    sortDirections?: Array<"ascend" | "descend">;
    /** Ant Design sticky configuration. */
    sticky?: boolean | Record<string, JSONValue>;
    /** Ant Design tableLayout configuration. */
    tableLayout?: "auto" | "fixed";
    /** Title content. */
    title?: FunctionReference;
    /** Ant Design virtual configuration. */
    virtual?: boolean;
    /** Ant Design paginationInfo configuration. */
    paginationInfo?: Record<string, JSONValue>;
    /** Ant Design filters configuration. */
    filters?: Record<string, JSONValue>;
    /** Ant Design sorter configuration. */
    sorter?: Record<string, JSONValue> | Array<Record<string, JSONValue>>;
    /** Ant Design currentDataSource configuration. */
    currentDataSource?: Array<Record<string, JSONValue>>;
    /** Ant Design selectedRowKeys configuration. */
    selectedRowKeys?: Key[];
    /** Ant Design selectedRows configuration. */
    selectedRows?: Array<Record<string, JSONValue>>;
    /** Ant Design expandedRowKeys configuration. */
    expandedRowKeys?: Key[];
    /** Number of changes events. */
    n_changes?: number;
    /** Number of selection changes events. */
    n_selection_changes?: number;
    /** Number of expand changes events. */
    n_expand_changes?: number;
}

export interface TagProps extends DataDisplayBaseProps {
    /** Ant Design closeIcon configuration. */
    closeIcon?: React.ReactNode;
    /** Ant Design closable configuration. */
    closable?: boolean;
    /** Ant Design color configuration. */
    color?: string;
    /** Whether the component is disabled. */
    disabled?: boolean;
    /** Ant Design href configuration. */
    href?: string;
    /** Icon content. */
    icon?: React.ReactNode;
    /** Ant Design target configuration. */
    target?: string;
    /** Ant Design variant configuration. */
    variant?: "filled" | "solid" | "outlined";
    /** Number of closes events. */
    n_closes?: number;
}

export interface CheckableTagProps extends DataDisplayBaseProps, PersistenceProps {
    /** Ant Design checked configuration. */
    checked?: boolean;
    /** Whether the component is disabled. */
    disabled?: boolean;
    /** Icon content. */
    icon?: React.ReactNode;
    /** Controlled component value. */
    value?: Key;
    /** Number of changes events. */
    n_changes?: number;
}

export interface CheckableTagGroupProps extends DataDisplayBaseProps, PersistenceProps {
    /** Initial uncontrolled value. */
    defaultValue?: Key | Key[] | null;
    /** Whether the component is disabled. */
    disabled?: boolean;
    /** Ant Design multiple configuration. */
    multiple?: boolean;
    /** Component option definitions. */
    options?: Array<Key | Record<string, JSONValue>>;
    /** Controlled component value. */
    value?: Key | Key[] | null;
    /** Number of changes events. */
    n_changes?: number;
}

export interface TimelineProps extends DataDisplayBaseProps {
    /** Component item definitions. */
    items?: Array<Record<string, JSONValue>>;
    /** Ant Design mode configuration. */
    mode?: "start" | "alternate" | "end";
    /** Ant Design orientation configuration. */
    orientation?: "vertical" | "horizontal";
    /** Ant Design reverse configuration. */
    reverse?: boolean;
    /** Ant Design titleSpan configuration. */
    titleSpan?: number | string;
    /** Ant Design variant configuration. */
    variant?: "filled" | "outlined";
}

export interface TourProps extends DataDisplayBaseProps, OpenStateProps, PersistenceProps {
    /** Ant Design actionsRender configuration. */
    actionsRender?: FunctionReference;
    /** Ant Design arrow configuration. */
    arrow?: boolean | { pointAtCenter?: boolean };
    /** Ant Design closeIcon configuration. */
    closeIcon?: React.ReactNode;
    /** Controlled current index. */
    current?: number;
    /** Ant Design disabledInteraction configuration. */
    disabledInteraction?: boolean;
    /** Ant Design gap configuration. */
    gap?: { offset?: number | number[]; radius?: number };
    /** Ant Design indicatorsRender configuration. */
    indicatorsRender?: FunctionReference;
    /** Ant Design keyboard configuration. */
    keyboard?: boolean;
    /** Ant Design mask configuration. */
    mask?: boolean | Record<string, JSONValue>;
    /** Popup or overlay placement. */
    placement?: Placement | "center";
    /** Ant Design scrollIntoViewOptions configuration. */
    scrollIntoViewOptions?: boolean | Record<string, JSONValue>;
    /** Ant Design steps configuration. */
    steps?: Array<Record<string, JSONValue>>;
    /** Component type. */
    type?: "default" | "primary";
    /** Ant Design zIndex configuration. */
    zIndex?: number;
    /** Number of changes events. */
    n_changes?: number;
    /** Number of closes events. */
    n_closes?: number;
    /** Number of finishes events. */
    n_finishes?: number;
}

export interface TreeProps extends DataDisplayBaseProps, PersistenceProps {
    /** Ant Design allowDrop configuration. */
    allowDrop?: FunctionReference;
    /** Ant Design autoExpandParent configuration. */
    autoExpandParent?: boolean;
    /** Ant Design blockNode configuration. */
    blockNode?: boolean;
    /** Ant Design checkable configuration. */
    checkable?: boolean | React.ReactNode;
    /** Controlled checked keys. */
    checkedKeys?: JSONValue;
    /** Ant Design checkStrictly configuration. */
    checkStrictly?: boolean;
    /** Ant Design defaultCheckedKeys configuration. */
    defaultCheckedKeys?: Key[];
    /** Ant Design defaultExpandAll configuration. */
    defaultExpandAll?: boolean;
    /** Ant Design defaultExpandedKeys configuration. */
    defaultExpandedKeys?: Key[];
    /** Ant Design defaultExpandParent configuration. */
    defaultExpandParent?: boolean;
    /** Ant Design defaultSelectedKeys configuration. */
    defaultSelectedKeys?: Key[];
    /** Whether the component is disabled. */
    disabled?: boolean;
    /** Ant Design draggable configuration. */
    draggable?: boolean | Record<string, JSONValue>;
    /** Controlled expanded keys. */
    expandedKeys?: Key[];
    /** Ant Design fieldNames configuration. */
    fieldNames?: { title?: string; key?: string; children?: string };
    /** Ant Design filterTreeNode configuration. */
    filterTreeNode?: FunctionReference;
    /** Ant Design height configuration. */
    height?: number;
    /** Icon content. */
    icon?: React.ReactNode | FunctionReference;
    /** Controlled loaded keys. */
    loadedKeys?: Key[];
    /** Ant Design loadData configuration. */
    loadData?: FunctionReference;
    /** Ant Design loadingIcon configuration. */
    loadingIcon?: React.ReactNode | FunctionReference;
    /** Ant Design multiple configuration. */
    multiple?: boolean;
    /** Ant Design rootStyle configuration. */
    rootStyle?: Record<string, JSONValue>;
    /** Ant Design selectable configuration. */
    selectable?: boolean;
    /** Controlled selected keys. */
    selectedKeys?: Key[];
    /** Ant Design showIcon configuration. */
    showIcon?: boolean;
    /** Ant Design showLine configuration. */
    showLine?: boolean | { showLeafIcon?: boolean | React.ReactNode | FunctionReference };
    /** Ant Design switcherIcon configuration. */
    switcherIcon?: React.ReactNode | FunctionReference;
    /** Ant Design titleRender configuration. */
    titleRender?: FunctionReference;
    /** Tree node definitions. */
    treeData?: JSONValue[];
    /** Ant Design virtual configuration. */
    virtual?: boolean;
    /** Ant Design selectedNodes configuration. */
    selectedNodes?: Array<Record<string, JSONValue>>;
    /** Ant Design checkedNodes configuration. */
    checkedNodes?: Array<Record<string, JSONValue>>;
    /** Ant Design halfCheckedKeys configuration. */
    halfCheckedKeys?: Key[];
    /** Ant Design eventKey configuration. */
    eventKey?: Key;
    /** Ant Design eventType configuration. */
    eventType?: string;
    /** Ant Design dropInfo configuration. */
    dropInfo?: Record<string, JSONValue>;
    /** Number of selects events. */
    n_selects?: number;
    /** Number of checks events. */
    n_checks?: number;
    /** Number of expands events. */
    n_expands?: number;
    /** Number of loads events. */
    n_loads?: number;
    /** Number of right clicks events. */
    n_right_clicks?: number;
    /** Number of drops events. */
    n_drops?: number;
}

export interface DirectoryTreeProps extends TreeProps {
    /** Ant Design expandAction configuration. */
    expandAction?: false | "click" | "doubleClick";
}
