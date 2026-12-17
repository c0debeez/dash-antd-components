import type { DashStyle } from "props/shared/dash";

type PresentationProps<K extends string> = {
    styles?: Partial<Record<K, DashStyle>>;
    classNames?: Partial<Record<K, string>>;
    labels?: Record<string, string>;
};

export function presentation<K extends string>(p: PresentationProps<K>, zh: boolean, prefix: string) {
    const label = (key: string, en: string, cn: string) => p.labels?.[key] ?? (zh ? cn : en);
    function slot(name: K) {
        return { className: [prefix + name, p.classNames?.[name]].filter(Boolean).join(" "), style: p.styles?.[name] };
    }
    return { label, slot };
}
