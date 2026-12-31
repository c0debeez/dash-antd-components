import React, { useState, useMemo, useRef, useContext, useLayoutEffect } from "react";
import Button from "antd/es/button";
import ConfigProvider from "antd/es/config-provider";
import Empty from "antd/es/empty";
import Input from "antd/es/input";
import message from "antd/es/message";
import Popconfirm from "antd/es/popconfirm";
import theme from "antd/es/theme";
import { getCodeFontFamily } from "utils/fonts";
import Tree from "antd/es/tree";
import {
    CopyOutlined,
    ExpandAltOutlined,
    ShrinkOutlined,
    PlusOutlined,
    EditOutlined,
    DeleteOutlined,
    ArrowUpOutlined,
    ArrowDownOutlined,
    SearchOutlined,
    DownOutlined,
} from "@ant-design/icons";
import type { JsonTreeProps } from "props/utilities/JsonTree";
import { getLoadingState, stringifyId } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { renderDashSlot } from "utils/antd";
import { useJsonState, info, keyComparator } from "./json/useJsonState";
import { buildTree, pointer, type Row } from "./json/model";
import { presentation, NodeValue } from "./jsonTree/presentation";
import { applyChange, type Change } from "./jsonTree/editing";
import { changeDetail } from "./jsonTree/changeDetail";
import Editor from "./jsonTree/Editor";
import "./JsonTree.css";

type Mode = "edit" | "rename" | "add";
type SearchProps = React.ComponentProps<typeof Input> & { debounce?: number; publish: (value: string) => void };

function TreeSearch({ value, debounce = 0, publish, ...props }: SearchProps) {
    const [draft, setDraft] = useState(value);
    const timer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
    useLayoutEffect(() => {
        setDraft(value);
        return () => clearTimeout(timer.current);
    }, [value, debounce]);
    return (
        <Input
            {...props}
            value={draft}
            onChange={(event) => {
                const next = event.target.value;
                setDraft(next);
                clearTimeout(timer.current);
                if (next === value) return;
                if (next && Number.isFinite(debounce) && debounce > 0) {
                    timer.current = setTimeout(() => publish(next), debounce);
                } else publish(next);
            }}
        />
    );
}

type Item = { row: Row; key: string; title: string; isLeaf: boolean; children?: Item[] };
// rc-tree treats an empty active key as no focus. Keep the root pointer empty at the Dash boundary.
const treeKey = (id: string) => "j" + id;
function treeItems(rows: Row[], lookup: Map<string, Row>): Item[] {
    return rows.map((row) => {
        const key = treeKey(row.id);
        lookup.set(key, row);
        return {
            row,
            key,
            title: row.label ?? row.path,
            isLeaf: row.isLeaf,
            children: row.children ? treeItems(row.children, lookup) : undefined,
        };
    });
}
function named(prop: unknown) {
    const fn = resolveProp(prop);
    return typeof fn === "function" ? fn : undefined;
}

export default function JsonTree(p: JsonTreeProps) {
    const { data, setProps, allExpanded, structuralEdits: struct, selectedPath } = p;
    const { token } = theme.useToken();
    const cfg = useContext(ConfigProvider.ConfigContext);
    const zh = (p.lang ?? cfg.locale?.locale ?? "en").startsWith("zh");
    const ui = presentation(p, zh);
    const { slot, label } = ui;
    const [toast, holder] = message.useMessage();
    const { keys, locked, pages, height, select, change, more, copy, emitLazy } = useJsonState(p, "jsonTree", (ok) => {
        if (ok) void toast.success(label("copied", "Copied", "已复制"));
        else void toast.error(label("copyFailed", "Copy failed", "复制失败"));
    });
    const [editor, setEditor] = useState<{ path: string; mode: Mode } | null>(null);
    const active = useRef<string | null>(null);
    const [confirm, setConfirm] = useState<string | null>(null);
    const [overrides, setOverrides] = useState<Record<string, boolean>>({});
    const search = p.searchValue ?? "";
    const query = search.trim();
    const [source, setSource] = useState({ query, data });
    if (source.query !== query || !Object.is(source.data, data)) {
        setSource({ query, data });
        setOverrides({});
        setEditor(null);
        setConfirm(null);
    }
    const model = useMemo(() => {
        const expanded = new Set(keys);
        for (const [id, open] of Object.entries(overrides)) if (query && open) expanded.add(id);
        const result = buildTree(data, {
            expanded,
            pages,
            query,
            props: {
                groupArraysAfterLength: p.groupArraysAfterLength,
                maxDisplayLength: p.maxDisplayLength,
                searchMode: p.searchMode,
                searchTarget: p.searchTarget,
                rootName: p.rootName,
            },
            sort: keyComparator(p.sortKeys),
        });
        if (query && !allExpanded) {
            for (const id of result.autoKeys) expanded.add(id);
            for (const [id, open] of Object.entries(overrides))
                if (open) expanded.add(id);
                else expanded.delete(id);
        }
        const lookup = new Map<string, Row>();
        const items = treeItems(result.rows, lookup);
        return { expanded, lookup, items };
    }, [
        data,
        keys,
        query,
        pages,
        overrides,
        allExpanded,
        p.sortKeys,
        p.rootName,
        p.maxDisplayLength,
        p.groupArraysAfterLength,
        p.searchMode,
        p.searchTarget,
    ]);
    const { lookup, expanded, items } = model;
    const editFn = named(p.editable);
    const highlight = named(p.highlightNode);
    const allows = (action: "rename" | "remove" | "add" | "reorder") => struct === true || !!(struct && struct[action]);
    const canEdit = (row: Row) =>
        row.kind === "node" &&
        (row.value === null || typeof row.value !== "object") &&
        (p.editable === true || !!editFn?.(info(row)));
    // Search expansion is temporary and must not overwrite persisted keys.
    function toggle(row: Row, open: boolean) {
        change(open, row, query ? () => setOverrides((prev) => ({ ...prev, [row.id]: open })) : undefined);
    }
    function bulk(open: boolean) {
        change(
            open,
            undefined,
            query
                ? (next) => setOverrides(Object.fromEntries((open ? next : [...expanded]).map((id) => [id, open])))
                : undefined
        );
    }
    function save(row: Row, change: Change) {
        try {
            const next = applyChange(data, change);
            setEditor(null);
            setConfirm(null);
            if (next === data) return;
            const update: Record<string, unknown> = { data: next };
            if (change.action === "add" && !expanded.has(row.id) && !locked) update.expandedKeys = [...keys, row.id];
            if (change.action === "rename" && change.newKey !== undefined && !allExpanded) {
                const renamed = pointer([...row.pathSegments.slice(0, -1), change.newKey]);
                const nextKeys = keys.map((key) => {
                    const group = key.match(/^group:\d+:/)?.[0] ?? "";
                    const path = key.slice(group.length);
                    return path === row.path || path.startsWith(row.path + "/")
                        ? group + renamed + path.slice(row.path.length)
                        : key;
                });
                if (nextKeys.some((key, i) => key !== keys[i])) update.expandedKeys = nextKeys;
            }
            if (selectedPath && ["rename", "remove", "reorder"].includes(change.action)) update.selectedPath = null;
            setProps?.(update);
            emitLazy(change.action, "interaction", () => changeDetail(row, change));
        } catch (e) {
            void toast.error(e instanceof Error ? e.message : String(e));
        }
    }
    function choose(row: Row) {
        if (row.kind === "more") {
            more(row);
            return;
        }
        if (row.kind === "group") {
            toggle(row, !expanded.has(row.id));
            return;
        }
        select(row);
    }
    function actions(row: Row) {
        const key = row.pathSegments[row.pathSegments.length - 1];
        const parent = lookup.get(treeKey(pointer(row.pathSegments.slice(0, -1))));
        const canMove = typeof key === "number" && allows("reorder");
        const open = (mode: Mode) => setEditor({ path: row.path, mode });
        function move(delta: number) {
            if (typeof key !== "number" || !canMove || key + delta < 0 || key + delta >= (parent?.count ?? 0)) return;
            save(row, { action: "reorder", pathSegments: row.pathSegments, index: key + delta });
        }
        return {
            edit: canEdit(row) ? () => open("edit") : undefined,
            rename: typeof key === "string" && allows("rename") ? () => open("rename") : undefined,
            add: row.value !== null && typeof row.value === "object" && allows("add") ? () => open("add") : undefined,
            remove: row.depth > 0 && allows("remove") ? () => setConfirm(row.path) : undefined,
            up: canMove && key > 0 ? () => move(-1) : undefined,
            down: canMove && key + 1 < (parent?.count ?? 0) ? () => move(1) : undefined,
        };
    }

    const copyTitle = label("copy", "Copy", "复制");
    function title(item: Item) {
        // Exiting nodes may still render after filtering has removed them from the lookup.
        const { row } = item;
        if (row.kind === "more")
            return (
                <span className="dac-json-tree-link">
                    {label("more", "Show more", "加载更多")} ({row.remaining})
                </span>
            );
        if (row.kind === "group") return <span {...slot("bracket")}>{row.label}</span>;
        const a = actions(row);
        const deleting = confirm === row.path;
        const open = expanded.has(row.id);
        const removeTitle = label("remove", "Remove", "删除");
        const button = (title: string, icon: React.ReactNode, fn?: () => void) =>
            fn && <Button aria-label={title} title={title} size="small" type="text" icon={icon} onClick={fn} />;
        return (
            <span
                {...slot("node")}
                data-path={row.path}
                data-diff={p.highlightItems?.[row.path] ?? highlight?.(info(row))}
                data-confirm={deleting}
            >
                {p.showLine !== false && row.depth > 0 && (
                    <span
                        {...guide}
                        aria-hidden="true"
                        style={{ width: "calc(" + row.depth + " * var(--jt-indent))", ...guide.style }}
                    />
                )}
                {p.showLineNumbers && <span {...slot("lineNumber")}>{row.index}</span>}
                {editor?.path === row.path ? (
                    <span {...slot("editor")}>
                        <Editor
                            key={editor.mode}
                            info={info(row)}
                            mode={editor.mode}
                            onSave={(change) => save(row, change)}
                            onCancel={() => setEditor(null)}
                            zh={zh}
                            labels={p.labels}
                        />
                    </span>
                ) : (
                    <>
                        <NodeValue row={row} p={p} ui={ui} query={query} open={open} edit={a.edit} />
                        <span
                            className="dac-json-tree-actions"
                            onClick={(e) => e.stopPropagation()}
                            onKeyDown={(e) => e.stopPropagation()}
                        >
                            {button(label("edit", "Edit", "编辑"), <EditOutlined />, a.edit)}
                            {button(label("add", "Add", "新增"), <PlusOutlined />, a.add)}
                            {button(label("rename", "Rename", "重命名"), <EditOutlined />, a.rename)}
                            {button(label("up", "Move up", "上移"), <ArrowUpOutlined />, a.up)}
                            {button(label("down", "Move down", "下移"), <ArrowDownOutlined />, a.down)}
                            {a.remove && (
                                <Popconfirm
                                    title={label("confirmRemove", "Remove this item?", "确定删除此项？")}
                                    open={deleting}
                                    onOpenChange={(v) => setConfirm(v ? row.path : null)}
                                    onConfirm={() => save(row, { action: "remove", pathSegments: row.pathSegments })}
                                >
                                    <Button
                                        aria-label={removeTitle}
                                        title={removeTitle}
                                        size="small"
                                        type="text"
                                        icon={<DeleteOutlined />}
                                    />
                                </Popconfirm>
                            )}
                            {p.copyable !== false && (
                                <Button
                                    {...slot("copyButton")}
                                    aria-label={copyTitle}
                                    title={copyTitle}
                                    size="small"
                                    type="text"
                                    icon={<CopyOutlined />}
                                    onClick={() => copy(row)}
                                />
                            )}
                        </span>
                    </>
                )}
            </span>
        );
    }
    function keyboard(e: React.KeyboardEvent) {
        if (e.target instanceof HTMLElement && e.target.closest("input,textarea,button,[contenteditable=true]")) return;
        const row =
            lookup.get(active.current ?? treeKey(selectedPath ? pointer(selectedPath) : "")) ?? lookup.get(treeKey(""));
        if (!row) return;
        const a = actions(row);
        let fn: (() => void) | undefined;
        if (
            (e.ctrlKey || e.metaKey) &&
            e.key.toLowerCase() === "c" &&
            p.copyable !== false &&
            !window.getSelection()?.toString()
        )
            fn = () => copy(row);
        else if (e.key === " ") fn = () => toggle(row, !expanded.has(row.id));
        else if (row.kind === "node") {
            if (e.key === "Enter") fn = a.edit;
            if (e.key === "F2") fn = a.rename;
            if (e.key === "Delete" || e.key === "Backspace") fn = a.remove;
            if (e.key === "Insert" || e.key === "+") fn = a.add;
            if (e.altKey && e.key === "ArrowUp") fn = a.up;
            if (e.altKey && e.key === "ArrowDown") fn = a.down;
        }
        if (fn) {
            e.preventDefault();
            e.stopPropagation();
            fn();
        }
    }
    const { componentSize } = ConfigProvider.useConfig();
    const size = p.size ?? componentSize;
    const root = slot("root");
    const attrs = Object.fromEntries(Object.entries(p).filter(([k]) => /^(aria|data)-/.test(k)));
    const style = {
        "--jt-indent": (p.indentWidth ?? 20) + "px",
        "--jt-guide": p.showLine === false ? "transparent" : token.colorSplit,
        "--jt-subtle": token.colorTextTertiary,
        "--jt-str": token.colorSuccessText,
        "--jt-num": token.colorInfoText,
        "--jt-bool": token.colorWarningText,
        "--jt-added": token.colorSuccessBg,
        "--jt-removed": token.colorErrorBg,
        "--jt-changed": token.colorWarningBg,
        "--jt-match": token.colorWarningBgHover,
        "--jt-fill": token.colorFillAlter,
        "--jt-border": token.colorBorderSecondary,
        "--jt-font": getCodeFontFamily(token),
        "--jt-size":
            (size === "small" ? token.fontSizeSM : size === "large" ? token.fontSizeLG : token.fontSize) + "px",
        background: token.colorBgContainer,
        color: token.colorText,
        borderRadius: token.borderRadiusLG,
        border: p.bordered === false ? undefined : "1px solid " + token.colorBorderSecondary,
        ...root.style,
        ...p.style,
    };
    const expand = label("expandAll", "Expand all", "全部展开"),
        collapse = label("collapseAll", "Collapse all", "全部折叠");
    const copyAll = label("copyAll", "Copy all", "复制全部");
    const searchLabel = p.searchPlaceholder ?? label("search", "Search JSON", "搜索 JSON");
    const guide = slot("indentGuide");
    const tree = slot("tree");
    return (
        <div
            {...attrs}
            id={p.id == null ? undefined : stringifyId(p.id)}
            className={["dac-json-tree", root.className, p.className].filter(Boolean).join(" ")}
            style={style}
            tabIndex={p.tabIndex}
            role={p.role}
            hidden={p.hidden}
            lang={p.lang}
            dir={p.dir}
            data-dash-is-loading={getLoadingState(p.loading_state) || undefined}
        >
            {holder}
            {p.showToolbar !== false &&
                (p.searchable ||
                    (!locked && p.showExpandAll !== false) ||
                    (p.copyable !== false && p.showCopyAll !== false)) && (
                    <div {...slot("toolbar")} data-sticky={!!p.stickyHeader}>
                        {p.searchable && (
                            <TreeSearch
                                {...slot("search")}
                                aria-label={searchLabel}
                                placeholder={searchLabel}
                                prefix={<SearchOutlined />}
                                allowClear
                                value={search}
                                debounce={p.debounce}
                                publish={(searchValue) => setProps?.({ searchValue })}
                            />
                        )}
                        {!locked && p.showExpandAll !== false && (
                            <>
                                <Button
                                    title={expand}
                                    aria-label={expand}
                                    type="text"
                                    icon={<ExpandAltOutlined />}
                                    onClick={() => bulk(true)}
                                />
                                <Button
                                    title={collapse}
                                    aria-label={collapse}
                                    type="text"
                                    icon={<ShrinkOutlined />}
                                    onClick={() => bulk(false)}
                                />
                            </>
                        )}
                        {p.copyable !== false && p.showCopyAll !== false && (
                            <Button
                                {...slot("copyButton")}
                                title={copyAll}
                                aria-label={copyAll}
                                type="text"
                                icon={<CopyOutlined />}
                                onClick={() => copy()}
                            />
                        )}
                    </div>
                )}
            <div {...tree} onKeyDownCapture={keyboard}>
                {items.length ? (
                    <Tree<Item>
                        blockNode
                        treeData={items}
                        titleRender={title}
                        autoExpandParent={false}
                        defaultExpandParent={false}
                        expandedKeys={Array.from(expanded, treeKey)}
                        selectedKeys={selectedPath ? [treeKey(pointer(selectedPath))] : []}
                        onActiveChange={(key) => {
                            active.current = key == null ? null : String(key);
                        }}
                        onSelect={(_, ev) => {
                            const row = lookup.get(String(ev.node.key));
                            if (row) choose(row);
                        }}
                        onExpand={(_, ev) => {
                            const row = lookup.get(String(ev.node.key));
                            if (row) toggle(row, ev.expanded);
                        }}
                        height={height}
                        virtual={p.virtual !== false && !!height}
                        switcherIcon={({ expanded: open }) =>
                            locked ? (
                                <span />
                            ) : open ? (
                                <span>{renderDashSlot(p.collapseIcon) ?? <DownOutlined />}</span>
                            ) : (
                                <span data-custom={p.expandIcon != null}>
                                    {renderDashSlot(p.expandIcon) ?? <DownOutlined />}
                                </span>
                            )
                        }
                        classNames={{ itemSwitcher: "dac-json-tree-switch", itemTitle: "dac-json-tree-title" }}
                    />
                ) : (
                    <Empty
                        image={Empty.PRESENTED_IMAGE_SIMPLE}
                        description={label("noResults", "No matches", "没有匹配项")}
                    />
                )}
            </div>
        </div>
    );
}
