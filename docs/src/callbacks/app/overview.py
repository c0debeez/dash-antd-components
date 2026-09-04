"""Client-side filtering for the overview naming table."""

from dash import Input, Output


def register_callbacks(app) -> None:
    app.clientside_callback(
        """function(agent, guides) {
            const catalog = guides && typeof guides === 'object' ? guides : {};
            const fallback = catalog.codex || {};
            const guide = catalog[agent] || fallback;
            return [
                String(guide.command || ''),
                String(guide.description || ''),
                String(guide.docsUrl || '#')
            ];
        }""",
        Output("overview-mcp-command", "code"),
        Output("overview-mcp-agent-description", "children"),
        Output("overview-mcp-agent-docs", "href"),
        Input("overview-mcp-agent", "value"),
        Input("overview-mcp-agent-data", "data"),
    )

    app.clientside_callback(
        """function(group, query, selectedPageSize, catalog, paginationInfo) {
            const payload = catalog && typeof catalog === 'object' ? catalog : {};
            const rows = Array.isArray(payload.rows) ? payload.rows : [];
            const selectedGroup = group || 'all';
            const normalizedQuery = String(query || '').trim().toLowerCase();
            const filteredRows = rows.filter(function(row) {
                const groupMatches = selectedGroup === 'all' || row.category === selectedGroup;
                const queryMatches = !normalizedQuery || [row.react, row.dash]
                    .some(function(value) { return String(value || '').toLowerCase().includes(normalizedQuery); });
                return groupMatches && queryMatches;
            });
            const pageInfo = paginationInfo && typeof paginationInfo === 'object' ? paginationInfo : {};
            const pageSize = Math.max(1, Number(selectedPageSize) || 20);
            const triggeredId = dash_clientside.callback_context.triggered_id;
            const requestedPage = triggeredId === 'overview-naming-table' ? Number(pageInfo.current) || 1 : 1;
            const pageCount = Math.max(1, Math.ceil(filteredRows.length / pageSize));
            const current = Math.min(Math.max(1, requestedPage), pageCount);
            const start = filteredRows.length ? (current - 1) * pageSize + 1 : 0;
            const end = Math.min(current * pageSize, filteredRows.length);
            const summary = filteredRows.length
                ? String(payload.summaryTemplate || '{start}-{end} / {total}')
                    .replace('{start}', String(start)).replace('{end}', String(end))
                    .replace('{total}', String(filteredRows.length))
                : String(payload.emptySummary || 'No matching components');
            return [
                filteredRows,
                {current, pageSize, showSizeChanger:false, showQuickJumper:filteredRows.length > pageSize,
                 hideOnSinglePage:false, responsive:true},
                summary
            ];
        }""",
        Output("overview-naming-table", "dataSource"),
        Output("overview-naming-table", "pagination"),
        Output("overview-naming-pagination-summary", "children"),
        Input("overview-naming-group", "value"),
        Input("overview-naming-query", "value"),
        Input("overview-naming-page-size", "value"),
        Input("overview-naming-map-data", "data"),
        Input("overview-naming-table", "paginationInfo"),
    )
