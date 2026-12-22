import React, { useState } from "react";
import Button from "antd/es/button";
import Input from "antd/es/input";
import InputNumber from "antd/es/input-number";
import Select from "antd/es/select";
import Space from "antd/es/space";
import Switch from "antd/es/switch";
import type { Change } from "./editing";
import type { Info } from "../json/model";

type EditorProps = {
    info: Info;
    mode: "edit" | "rename" | "add";
    onSave: (change: Change) => void;
    onCancel: () => void;
    zh: boolean;
    labels?: Record<string, string>;
};

export default function Editor({ info, mode, onSave, onCancel, zh, labels }: EditorProps) {
    const needsKey = mode === "rename" || (mode === "add" && !Array.isArray(info.value));
    const [key, setKey] = useState(mode === "rename" ? String(info.key) : "");
    const chooseType = mode === "edit" && info.value === null;
    const [type, setType] = useState(chooseType ? "JSON" : mode === "edit" ? typeof info.value : "JSON");
    const [text, setText] = useState(() => (mode === "edit" ? String(info.value) : ""));
    const [checked, setChecked] = useState(info.value === true);
    const [number, setNumber] = useState<number | null>(typeof info.value === "number" ? info.value : null);
    const [invalid, setInvalid] = useState(false);
    const keyLabel = labels?.key ?? (zh ? "键名" : "Key");
    const valueLabel = labels?.value ?? (zh ? "JSON 值" : "JSON value");

    function save() {
        const change: Change = { action: mode, pathSegments: info.pathSegments };
        if (needsKey) change.newKey = key;
        if (mode !== "rename") {
            try {
                if (type === "boolean") change.value = checked;
                else if (type === "number") {
                    if (number === null || !Number.isFinite(number)) {
                        setInvalid(true);
                        return;
                    }
                    change.value = number;
                } else if (type === "string") change.value = text;
                else change.value = JSON.parse(text);
            } catch {
                setInvalid(true);
                return;
            }
        }
        onSave(change);
    }

    return (
        <span
            onClick={(event) => event.stopPropagation()}
            onDoubleClick={(event) => event.stopPropagation()}
            onKeyDown={(event) => {
                event.stopPropagation();
                if (event.nativeEvent.isComposing) return;
                if (event.key === "Escape") {
                    event.preventDefault();
                    onCancel();
                } else if (event.key === "Enter" && event.target instanceof HTMLInputElement) {
                    event.preventDefault();
                    save();
                }
            }}
        >
            <Space size={4} wrap>
                {chooseType && (
                    <Select
                        size="small"
                        aria-label={labels?.type ?? (zh ? "类型" : "Type")}
                        value={type}
                        options={["JSON", "string", "number", "boolean"].map((value) => ({ value, label: value }))}
                        onChange={(v) => {
                            setType(v);
                            setText(v === "JSON" ? "null" : "");
                            setInvalid(false);
                        }}
                    />
                )}
                {needsKey && (
                    <Input
                        autoFocus
                        size="small"
                        aria-label={keyLabel}
                        placeholder={keyLabel}
                        value={key}
                        onChange={(event) => setKey(event.target.value)}
                    />
                )}
                {type === "boolean" ? (
                    <Switch autoFocus aria-label={valueLabel} checked={checked} onChange={setChecked} />
                ) : type === "number" ? (
                    <InputNumber
                        size="small"
                        autoFocus
                        aria-label={valueLabel}
                        value={number}
                        status={invalid ? "error" : undefined}
                        onChange={(n) => {
                            setNumber(n);
                            setInvalid(false);
                        }}
                    />
                ) : (
                    mode !== "rename" && (
                        <Input
                            autoFocus={!needsKey}
                            size="small"
                            aria-label={valueLabel}
                            placeholder={valueLabel}
                            value={text}
                            status={invalid ? "error" : undefined}
                            aria-invalid={invalid}
                            onChange={(event) => {
                                setText(event.target.value);
                                setInvalid(false);
                            }}
                        />
                    )
                )}
                {invalid && <span role="alert">{labels?.invalidJson ?? (zh ? "JSON 格式错误" : "Invalid JSON")}</span>}
                <Button size="small" type="primary" onClick={save}>
                    {labels?.save ?? (zh ? "保存" : "Save")}
                </Button>
                <Button size="small" onClick={onCancel}>
                    {labels?.cancel ?? (zh ? "取消" : "Cancel")}
                </Button>
            </Space>
        </span>
    );
}
