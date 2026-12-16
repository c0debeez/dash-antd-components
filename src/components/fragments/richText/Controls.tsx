import React, { useContext, useState, useRef, useLayoutEffect } from "react";
import { Button, ColorPicker, Input, Popover, Select, Tooltip } from "antd";
import { useEditorState } from "@tiptap/react";
import {
    BoldOutlined,
    ItalicOutlined,
    UnderlineOutlined,
    StrikethroughOutlined,
    UndoOutlined,
    RedoOutlined,
    LinkOutlined,
    DisconnectOutlined,
    PictureOutlined,
    TableOutlined,
    OrderedListOutlined,
    UnorderedListOutlined,
    CheckSquareOutlined,
    ClearOutlined,
    AlignLeftOutlined,
    AlignCenterOutlined,
    AlignRightOutlined,
    MenuOutlined,
    CodeOutlined,
    CodeSandboxOutlined,
    MinusOutlined,
    EnterOutlined,
    FullscreenOutlined,
    FullscreenExitOutlined,
    SearchOutlined,
    MoreOutlined,
    DownOutlined,
    FontColorsOutlined,
    HighlightOutlined,
} from "@ant-design/icons";
import type * as P from "props/extensions/RichTextEditor";
import { RichContext, ToolbarContext, slot, type Part, type Group, type Options, type Context } from "./context";
import { execute } from "./actions";
import { safeUrl } from "./content";

const format = ["bold", "italic", "underline", "strike"];
const lists = ["bulletList", "orderedList", "taskList", "blockquote"];
const basic = [["undo", "redo"], ["heading"], format, lists, ["link", "unlink", "clearFormatting"]];
const presets = {
    minimal: [["bold", "italic", "strike", "link"]],
    basic,
    full: [
        ...basic,
        ["fontFamily", "fontSize", "lineHeight"],
        ["textColor", "highlight", "superscript", "subscript"],
        ["alignLeft", "alignCenter", "alignRight", "alignJustify"],
        ["code", "codeBlock", "horizontalRule", "hardBreak", "details"],
        ["image", "table"],
        ["findReplace", "invisibleCharacters", "source", "fullscreen"],
    ],
};
const icons: Record<string, React.ReactNode> = {
    bold: <BoldOutlined />,
    italic: <ItalicOutlined />,
    underline: <UnderlineOutlined />,
    strike: <StrikethroughOutlined />,
    undo: <UndoOutlined />,
    redo: <RedoOutlined />,
    link: <LinkOutlined />,
    unlink: <DisconnectOutlined />,
    image: <PictureOutlined />,
    table: <TableOutlined />,
    bulletList: <UnorderedListOutlined />,
    orderedList: <OrderedListOutlined />,
    taskList: <CheckSquareOutlined />,
    clearFormatting: <ClearOutlined />,
    alignLeft: <AlignLeftOutlined />,
    alignCenter: <AlignCenterOutlined />,
    alignRight: <AlignRightOutlined />,
    alignJustify: <MenuOutlined />,
    code: <CodeOutlined />,
    codeBlock: <CodeSandboxOutlined />,
    horizontalRule: <MinusOutlined />,
    hardBreak: <EnterOutlined />,
    fullscreen: <FullscreenOutlined />,
    source: "</>",
    findReplace: <SearchOutlined />,
    blockquote: "❝",
    superscript: (
        <span>
            x<sup>2</sup>
        </span>
    ),
    subscript: (
        <span>
            x<sub>2</sub>
        </span>
    ),
    invisibleCharacters: "¶",
    details: <DownOutlined />,
    textColor: <FontColorsOutlined />,
    highlight: <HighlightOutlined />,
};
const names: Record<string, string> = {
    bold: "加粗",
    italic: "斜体",
    underline: "下划线",
    strike: "删除线",
    undo: "撤销",
    redo: "重做",
    link: "链接",
    unlink: "移除链接",
    image: "图片",
    table: "插入表格",
    bulletList: "无序列表",
    orderedList: "有序列表",
    taskList: "任务列表",
    clearFormatting: "清除格式",
    alignLeft: "左对齐",
    alignCenter: "居中",
    alignRight: "右对齐",
    alignJustify: "两端对齐",
    code: "行内代码",
    codeBlock: "代码块",
    horizontalRule: "分割线",
    hardBreak: "换行",
    fullscreen: "全屏",
    source: "HTML 源码",
    findReplace: "查找替换",
    blockquote: "引用",
    superscript: "上标",
    subscript: "下标",
    invisibleCharacters: "不可见字符",
    details: "折叠内容",
    textColor: "文字颜色",
    highlight: "高亮",
    heading: "标题",
    paragraph: "正文",
    fontFamily: "字体",
    fontSize: "字号",
    lineHeight: "行高",
    addColumn: "添加列",
    addRow: "添加行",
    deleteColumn: "删除列",
    deleteRow: "删除行",
    deleteTable: "删除表格",
};
export function actionName(ctx: Context, key: string) {
    return ctx.label(
        key,
        key
            .replace(/([A-Z])/g, " $1")
            .replace(/^./, (c) => c.toUpperCase())
            .toLowerCase()
            .replace(/^./, (c) => c.toUpperCase()),
        names[key] ?? key
    );
}
function options(p: Context["props"]): Options {
    const t = p.toolbar;
    if (Array.isArray(t)) return { items: t };
    if (typeof t === "object" && t) return t;
    return { preset: typeof t === "string" ? t : "basic" };
}
export function RichTextToolbar(p: Part<P.RichTextToolbarProps>) {
    const c = useContext(RichContext);
    const ref = useRef<HTMLDivElement>(null);
    const [limit, cut] = useState(Infinity);
    const opt = { ...(c ? options(c.props) : {}), ...p };
    const overflow = opt.overflow && !p.children;
    const table = useEditorState({ editor: c?.editor ?? null, selector: ({ editor }) => editor?.isActive("table") });
    const groups = opt.items ?? presets[opt.preset ?? "basic"];
    useLayoutEffect(() => {
        const el = ref.current;
        if (!el || !overflow) return;
        const resize = () => {
            let space = el.clientWidth - 60;
            const children = Array.from(el.children).filter((x) => x.classList.contains("dac-rich-text-controlsGroup"));
            const i = children.findIndex((item) => (space -= item.getBoundingClientRect().width + 12) < 0);
            cut(i < 0 ? Infinity : i);
        };
        const ro = new ResizeObserver(resize);
        ro.observe(el);
        resize();
        return () => ro.disconnect();
    }, [overflow, groups, table]);
    if (!c) return null;
    const all = table ? [...groups, ["addRow", "addColumn", "deleteRow", "deleteColumn", "deleteTable"]] : groups;
    return (
        <ToolbarContext.Provider value={opt}>
            <div
                ref={ref}
                {...slot(c.props, "toolbar", p, {
                    position: opt.sticky ? "sticky" : undefined,
                    top: opt.sticky ? (opt.stickyOffset ?? 0) : undefined,
                    flexWrap: overflow || opt.wrap === false ? "nowrap" : "wrap",
                    overflowX: opt.wrap === false ? "auto" : undefined,
                })}
                role="toolbar"
            >
                {p.children ??
                    all.map((items, i) => (
                        <RichTextControlsGroup
                            key={i}
                            items={items}
                            style={overflow && i >= limit ? { position: "absolute", visibility: "hidden" } : undefined}
                        />
                    ))}
                {overflow && limit < all.length && (
                    <Popover
                        trigger="click"
                        getPopupContainer={c.popup}
                        content={
                            <div className="dac-rich-more">
                                {all.slice(limit).map((items, i) => (
                                    <RichTextControlsGroup key={i} items={items} />
                                ))}
                            </div>
                        }
                    >
                        <Button type="text" aria-label={c.label("more", "More", "更多")} icon={<MoreOutlined />} />
                    </Popover>
                )}
            </div>
        </ToolbarContext.Provider>
    );
}
export function RichTextControlsGroup(p: Part<P.RichTextControlsGroupProps>) {
    const c = useContext(RichContext);
    if (!c) return null;
    return (
        <div {...slot(c.props, "controlsGroup", p)} role="group">
            {p.children ??
                p.items?.map((item: Group[number], i) => (
                    <RichTextControl
                        key={i}
                        {...(typeof item === "string" ? { action: item } : { ...item, action: item.type })}
                    />
                ))}
        </div>
    );
}

const shortcuts: Record<string, string> = {
    bold: "B",
    italic: "I",
    underline: "U",
    undo: "Z",
    redo: "Shift+Z",
    strike: "Shift+S",
};
const pickers: Record<string, string[]> = {
    fontFamily: ["Arial", "Georgia", "Verdana", "Courier New"],
    fontSize: ["12px", "14px", "16px", "18px", "24px", "32px"],
    lineHeight: ["1", "1.25", "1.5", "1.75", "2"],
};
export function RichTextControl(p: Part<P.RichTextControlProps>) {
    const c = useContext(RichContext);
    const opt = useContext(ToolbarContext);
    const [open, setOpen] = useState(false);
    const [spaces, setSpaces] = useState(false);
    const k = p.action;
    const state = useEditorState({
        editor: c?.editor ?? null,
        selector: ({ editor: e }) =>
            e && {
                active: k.startsWith("align")
                    ? e.isActive({ textAlign: k.slice(5).toLowerCase() })
                    : e.isActive(k === "textColor" ? "textStyle" : k),
                value: k === "heading" ? e.getAttributes("heading").level : e.getAttributes("textStyle")[k],
                blocked:
                    k === "undo"
                        ? !e.can().undo()
                        : k === "redo"
                          ? !e.can().redo()
                          : k === "unlink"
                            ? !e.isActive("link")
                            : false,
            },
    });
    if (!c || !state) return null;
    const e = c.editor;
    const title = p.label ?? actionName(c, k);
    const disabled = !!(
        p.disabled ||
        c.props.disabled ||
        state.blocked ||
        (k !== "fullscreen" && (c.locked || (c.source && k !== "source")))
    );
    const size = opt.size ?? c.props.size;
    const active =
        k === "fullscreen"
            ? c.fullscreen
            : k === "source"
              ? c.source
              : k === "invisibleCharacters"
                ? spaces
                : state.active;
    const common = slot(c.props, "control", p);
    if (k === "heading" || Object.prototype.hasOwnProperty.call(pickers, k)) {
        const heading = k === "heading";
        const opts: { label: string; value: string | number }[] = heading
            ? [
                  { value: 0, label: actionName(c, "paragraph") },
                  ...(p.levels ?? [1, 2, 3, 4])
                      .filter((n) => n >= 1 && n <= 6)
                      .map((n) => ({ label: "H" + n, value: n })),
              ]
            : pickers[k].map((v) => ({ label: v, value: v }));
        return (
            <Select
                {...common}
                aria-label={title}
                variant="borderless"
                placeholder={title}
                size={size}
                style={{ width: heading ? 116 : 108, ...common.style }}
                disabled={disabled}
                getPopupContainer={c.popup}
                options={opts}
                value={state.value ?? (heading ? 0 : undefined)}
                allowClear={!heading}
                onChange={(v) => {
                    const chain = e.chain().focus();
                    if (heading) {
                        if (v) chain.setHeading({ level: Number(v) as 1 | 2 | 3 | 4 | 5 | 6 }).run();
                        else chain.setParagraph().run();
                    } else
                        chain
                            .setMark("textStyle", { [k]: v ?? null })
                            .removeEmptyTextStyle()
                            .run();
                }}
            />
        );
    }
    const showPopup = ["link", "image", "findReplace"].includes(k);
    const control = (
        <Button
            {...common}
            aria-label={title}
            aria-pressed={active}
            data-action={k}
            type={opt.variant ?? "text"}
            size={size}
            disabled={disabled}
            icon={
                !p.children && typeof icons[k] !== "string" ? (
                    k === "fullscreen" && active ? (
                        <FullscreenExitOutlined />
                    ) : (
                        icons[k]
                    )
                ) : undefined
            }
            onMouseDown={(ev) => {
                if (!c.source) ev.preventDefault();
            }}
            onClick={() => {
                if (showPopup || k === "textColor" || k === "highlight") return;
                if (k === "invisibleCharacters") {
                    setSpaces(!spaces);
                    e.view.dispatch(e.state.tr.setMeta("showSpaces", !spaces));
                    return;
                }
                execute(c, { action: k, commandId: 0 });
                if (!c.source && k !== "source") e.commands.focus();
            }}
        >
            {p.children ?? (typeof icons[k] === "string" ? icons[k] : icons[k] ? null : title)}
        </Button>
    );
    if (k === "textColor" || k === "highlight")
        return (
            <ColorPicker
                disabled={disabled}
                allowClear
                getPopupContainer={c.popup}
                presets={p.colors ? [{ label: title, colors: p.colors }] : undefined}
                onClear={() =>
                    k === "highlight" ? e.chain().focus().unsetHighlight().run() : e.chain().focus().unsetColor().run()
                }
                onChangeComplete={(v) => {
                    if (v.cleared) return;
                    const color = v.toHexString();
                    if (k === "highlight") e.chain().focus().setHighlight({ color }).run();
                    else e.chain().focus().setColor(color).run();
                }}
            >
                {control}
            </ColorPicker>
        );
    if (showPopup)
        return (
            <Popover
                open={open && !disabled}
                onOpenChange={setOpen}
                trigger="click"
                destroyOnHidden
                getPopupContainer={c.popup}
                title={title}
                content={<ControlForm ctx={c} action={k} close={() => setOpen(false)} />}
            >
                {control}
            </Popover>
        );
    const shortcut =
        shortcuts[k] && opt.showShortcuts !== false
            ? " (" + (/Mac/.test(navigator.platform) ? "⌘" : "Ctrl+") + shortcuts[k] + ")"
            : "";
    return opt.showTooltip === false ? (
        control
    ) : (
        <Tooltip title={title + shortcut} getPopupContainer={c.popup}>
            {control}
        </Tooltip>
    );
}

function ControlForm({ ctx: c, action: k, close }: { ctx: Context; action: string; close: () => void }) {
    const e = c.editor;
    const [value, setValue] = useState<string>(k === "link" ? (e.getAttributes("link").href ?? "") : "");
    const [replacement, replace] = useState("");
    const find = k === "findReplace";
    function apply() {
        if (!value) return;
        if (find) {
            const tr = e.state.tr;
            const ranges: number[] = [];
            e.state.doc.descendants((node, pos) => {
                if (!node.isText) return;
                for (let i = node.text!.indexOf(value); i >= 0; i = node.text!.indexOf(value, i + value.length))
                    ranges.push(pos + i);
            });
            ranges.reverse().forEach((pos) => tr.insertText(replacement, pos, pos + value.length));
            if (tr.docChanged) e.view.dispatch(tr);
        } else if (!safeUrl(value, k === "image", c.props.image?.allowBase64)) return c.error("Invalid URL");
        else if (k === "image") e.commands.setImage({ src: value });
        else e.chain().extendMarkRange("link").setLink({ href: value }).run();
        close();
        e.commands.focus();
    }
    return (
        <div className="dac-rich-form">
            <Input
                autoFocus
                value={value}
                onChange={(ev) => setValue(ev.target.value)}
                onPressEnter={apply}
                placeholder={find ? c.label("find", "Find", "查找") : "https://"}
            />
            {find && (
                <Input
                    placeholder={c.label("replace", "Replace", "替换")}
                    value={replacement}
                    onChange={(ev) => replace(ev.target.value)}
                    onPressEnter={apply}
                />
            )}
            {k === "image" && (c.props.image?.uploadUrl || c.props.image?.allowBase64) && (
                <input
                    type="file"
                    accept={c.props.image.accept?.join(",") ?? "image/*"}
                    onChange={(ev) => {
                        const file = ev.target.files?.[0];
                        if (file) c.upload(file);
                        close();
                    }}
                />
            )}
            <Button type="primary" disabled={!value} onClick={apply}>
                {find ? c.label("replaceAll", "Replace all", "全部替换") : c.label("apply", "Apply", "确定")}
            </Button>
        </div>
    );
}
