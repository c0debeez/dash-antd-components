import { LinkProps } from "props/typography";
import React, { useEffect, useMemo } from "react";

const ABSOLUTE_URL_REGEX = /^[a-zA-Z][a-zA-Z\d+\-.]*?:/;
const WINDOWS_PATH_REGEX = /^[a-zA-Z]:\\/;

/** Check if the given `url` is an absolute URL. */
export function isAbsoluteUrl(url: string): boolean {
    if (typeof url !== "string") {
        throw new TypeError(`Expected a \`string\`, got \`${typeof url}\``);
    }
    if (WINDOWS_PATH_REGEX.test(url)) {
        return false;
    }
    return ABSOLUTE_URL_REGEX.test(url);
}

/** Clean the given `url` to prevent XSS attacks. */
export const cleanUrl = (url: string, fallback = "about:blank") => {
    const invalidProtocols = /^(\W*)(javascript|vbscript)/im;
    const newLines = /&(tab|newline);/gi;
    const ctrlChars = /[\u0000-\u001F\u007F-\u009F\u2000-\u200D\uFEFF]/gim;
    const htmlEntities = /&#(\w+)(^\w|;)?/g;
    if (url === "") {
        return url;
    }
    const cleaned = url
        .replace(newLines, "")
        .replace(ctrlChars, "")
        .replace(htmlEntities, (_, dec) => String.fromCharCode(dec))
        .trim();
    if (invalidProtocols.test(cleaned)) {
        return fallback;
    }
    return url;
};

/** Hook to handle the location change when clicking on a link. */
export const useLinkClickHandler = ({ href, target, refresh, disabled, setProps }: LinkProps) => {
    const sanitizedUrl = useMemo(() => {
        return href ? cleanUrl(href) : undefined;
    }, [href]);
    const updateLocation = (e: React.MouseEvent | React.KeyboardEvent) => {
        if (e.metaKey || e.shiftKey || e.altKey || e.ctrlKey || (target && target !== "_self")) {
            return;
        }
        if (disabled || !href) {
            e.preventDefault();
            return;
        }
        e.preventDefault();
        if (sanitizedUrl) {
            if (refresh || isAbsoluteUrl(sanitizedUrl)) {
                window.location.href = sanitizedUrl;
            } else {
                window.history.pushState({}, "", sanitizedUrl);
                window.dispatchEvent(new CustomEvent("_dashprivate_pushstate"));
            }
        }
        window.scrollTo(0, 0);
    };
    useEffect(() => {
        if (sanitizedUrl && sanitizedUrl !== href) {
            setProps({ _dash_error: new Error(`Dangerous link detected:: ${href}`) });
        }
    }, [href, sanitizedUrl, setProps]);
    return updateLocation;
};
