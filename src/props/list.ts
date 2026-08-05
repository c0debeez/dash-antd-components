import React from "react";
import { DataDisplayBaseProps, FunctionProps, JSONValue } from "./dataDisplay";

export interface ListProps extends DataDisplayBaseProps {
    /** Whether to render the list border. */
    bordered?: boolean;
    /** JSON-safe records rendered through renderItem. */
    dataSource?: JSONValue[];
    /** Additional content above the list body. */
    extra?: React.ReactNode;
    /** Content rendered below the list. */
    footer?: React.ReactNode;
    /** Responsive grid configuration. */
    grid?: {
        gutter?: number | [number, number];
        column?: number;
        xs?: number;
        sm?: number;
        md?: number;
        lg?: number;
        xl?: number;
        xxl?: number;
        xxxl?: number;
    };
    /** Content rendered above the list. */
    header?: React.ReactNode;
    /** Layout of list items. */
    itemLayout?: "horizontal" | "vertical";
    /** Whether to show a loading indicator, or its Spin configuration. */
    loading?: boolean | Record<string, JSONValue>;
    /** Content rendered after the list body and before pagination. */
    loadMore?: React.ReactNode;
    /** Empty-state locale configuration. */
    locale?: { emptyText?: React.ReactNode };
    /** Pagination configuration, or false to hide pagination. */
    pagination?: false | Record<string, JSONValue>;
    /** Named browser function used to render dataSource records. */
    renderItem?: FunctionProps;
    /** Record field or named browser function used as the row key. */
    rowKey?: string | FunctionProps;
    /** Component size. */
    size?: "small" | "default" | "large";
    /** Whether to render separators between list items. */
    split?: boolean;
    /** Current page reported by List pagination. */
    current?: number;
    /** Current page size reported by List pagination. */
    pageSize?: number;
    /** Number of pagination changes. */
    n_changes?: number;
}

export interface ListItemProps extends DataDisplayBaseProps {
    /** Action nodes displayed beside or below the item. */
    actions?: React.ReactNode[];
    /** Additional item content. */
    extra?: React.ReactNode;
    /** Number of item clicks. */
    n_clicks?: number;
}

export interface ListItemMetaProps extends DataDisplayBaseProps {
    /** Avatar displayed beside the metadata. */
    avatar?: React.ReactNode;
    /** Metadata description. */
    description?: React.ReactNode;
    /** Metadata title. */
    title?: React.ReactNode;
}
