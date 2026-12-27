import { useState } from "react";

/** Keep browser edits until the controlled Dash value changes, without committing a stale frame. */
export function useDashDraft<T>(value: T, initial: T = value, keepOnUndefined = false) {
    const [source, setSource] = useState(() => value);
    const [draft, setDraft] = useState(() => initial);
    if (!Object.is(source, value)) {
        setSource(() => value);
        if (!keepOnUndefined || value !== undefined) setDraft(() => value);
    }
    return [draft, setDraft] as const;
}
