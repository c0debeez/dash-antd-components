import React from "react";
import AntdList from "antd/es/list";
import { ListProps } from "props/list";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const List = (props: ListProps) => {
    const {
        children,
        current,
        dataSource,
        extra,
        footer,
        header,
        loading_state,
        loadMore,
        locale,
        n_changes,
        pageSize,
        pagination,
        setProps,
    } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const listProps = { ...resolved };
    delete listProps.current;
    delete listProps.pageSize;
    const resolvedRenderItem = resolved.renderItem as ((item: unknown, index: number) => React.ReactNode) | undefined;
    const paginationConfig =
        resolved.pagination && typeof resolved.pagination === "object"
            ? (resolved.pagination as Record<string, unknown>)
            : undefined;
    const resolvedPagination = paginationConfig
        ? {
              ...paginationConfig,
              current: current ?? (paginationConfig.current as number | undefined),
              pageSize: pageSize ?? (paginationConfig.pageSize as number | undefined),
              onChange: (nextCurrent: number, nextPageSize: number) =>
                  setProps?.({
                      current: nextCurrent,
                      pageSize: nextPageSize,
                      n_changes: (n_changes || 0) + 1,
                  }),
          }
        : pagination;

    return (
        <AntdList
            {...(listProps as React.ComponentProps<typeof AntdList>)}
            dataSource={dataSource}
            extra={renderDashSlot(extra)}
            footer={renderDashSlot(footer)}
            header={renderDashSlot(header)}
            loadMore={renderDashSlot(loadMore)}
            locale={locale ? { ...locale, emptyText: renderDashSlot(locale.emptyText) } : undefined}
            pagination={resolvedPagination}
            renderItem={
                resolvedRenderItem ? (item, index) => renderDashSlot(resolvedRenderItem(item, index)) : undefined
            }
            rowKey={resolved.rowKey as React.ComponentProps<typeof AntdList>["rowKey"]}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </AntdList>
    );
};

export default List;
