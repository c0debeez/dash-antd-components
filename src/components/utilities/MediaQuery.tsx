import { useEffect, useRef } from "react";
import type { MediaQueryProps } from "props/utilities/MediaQuery";
import { subscribeMediaQuery } from "utils/mediaQuery";

/** Report browser media query matches without adding a DOM element. */
const MediaQuery = ({ query, queries, disabled = false, setProps }: MediaQueryProps) => {
    const publishRef = useRef(setProps);
    const previous = useRef<{ matches?: boolean | null; results?: string }>({});
    const single = query?.trim() || undefined;
    const namedSignature = JSON.stringify(single === undefined ? Object.entries(queries ?? {}).sort() : []);
    useEffect(() => {
        publishRef.current = setProps;
    }, [setProps]);

    useEffect(() => {
        if (disabled || typeof window.matchMedia !== "function") return;
        const entries = JSON.parse(namedSignature) as [key: string, query: string][];
        const observed = new Map<string, ReturnType<typeof subscribeMediaQuery>>();
        const publish = () => {
            if (!publishRef.current) return;
            const matches = single === undefined ? null : (observed.get(single)?.media.matches ?? null);
            const results =
                single === undefined && entries.length
                    ? Object.fromEntries(
                          entries.map(([name, css]) => [name, observed.get(css)?.media.matches ?? false])
                      )
                    : null;
            const signature = JSON.stringify(results);
            const updates: Partial<MediaQueryProps> = {};
            if (previous.current.matches !== matches) updates.matches = matches;
            if (previous.current.results !== signature) updates.results = results;
            previous.current = { matches, results: signature };
            if (Object.keys(updates).length) publishRef.current(updates);
        };

        const strings = single === undefined ? entries.map(([, css]) => css) : [single];
        for (const css of new Set(strings)) {
            observed.set(css, subscribeMediaQuery(css, publish));
        }
        publish();
        return () => observed.forEach(({ unsubscribe }) => unsubscribe());
    }, [disabled, single, namedSignature]);

    return null;
};

export default MediaQuery;
