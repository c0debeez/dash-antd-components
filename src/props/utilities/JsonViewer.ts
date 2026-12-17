import type { JsonDisplayProps } from "props/shared/json";
import type { DashBaseProps, DashStyle, PersistenceProps } from "props/shared/dash";
import type { DashEventData, EventSubscriptions } from "props/shared/events";

export interface JsonViewerProps extends DashBaseProps, PersistenceProps, JsonDisplayProps {
    /** Required JSON document, including primitive values and null. */
    data: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Root label. Hidden by default. */
    rootName?: string | false;
    /** Quote object keys. Defaults to true. */
    showKeyQuotes?: boolean;
    /** Show expand and collapse all controls. Defaults to false. */
    showExpandAll?: boolean;
    /** Subscribe to click, expand, collapse or copy. */
    events?: EventSubscriptions;
    /** Latest subscribed event with JSON Pointer path and pathSegments. */
    eventData?: DashEventData;
    /** Semantic styles for the JSON viewer. */
    styles?: {
        root?: DashStyle;
        toolbar?: DashStyle;
        content?: DashStyle;
        row?: DashStyle;
        toggle?: DashStyle;
        key?: DashStyle;
        value?: DashStyle;
        string?: DashStyle;
        number?: DashStyle;
        boolean?: DashStyle;
        null?: DashStyle;
        bracket?: DashStyle;
        count?: DashStyle;
        typeBadge?: DashStyle;
        indentGuide?: DashStyle;
        lineNumber?: DashStyle;
        ellipsis?: DashStyle;
        copyButton?: DashStyle;
        highlight?: DashStyle;
    };
    /** Semantic classNames for the JSON viewer. */
    classNames?: {
        root?: string;
        toolbar?: string;
        content?: string;
        row?: string;
        toggle?: string;
        key?: string;
        value?: string;
        string?: string;
        number?: string;
        boolean?: string;
        null?: string;
        bracket?: string;
        count?: string;
        typeBadge?: string;
        indentGuide?: string;
        lineNumber?: string;
        ellipsis?: string;
        copyButton?: string;
        highlight?: string;
    };
}
