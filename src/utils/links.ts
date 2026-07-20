import React, { useEffect, useMemo } from "react";

export interface LinkNavigationProps {
    href?: string;
    target?: React.HTMLAttributeAnchorTarget;
    refresh?: boolean;
    disabled?: boolean;
    setProps?: (props: Record<string, unknown>) => void;
}

interface NavigationItem extends LinkNavigationProps {
    key?: React.Key;
    children?: NavigationItem[];
}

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
export const useLinks = ({ href, target, refresh, disabled, setProps }: LinkNavigationProps) => {
    const sanitizedUrl = useMemo(() => {
        return href ? cleanUrl(href) : undefined;
    }, [href]);
    const updateLocation = (e: React.MouseEvent | React.KeyboardEvent) =>
        navigateToLink({ href: sanitizedUrl, target, refresh, disabled }, e);
    useEffect(() => {
        if (sanitizedUrl && sanitizedUrl !== href) {
            setProps?.({ _dash_error: new Error(`Dangerous link detected:: ${href}`) });
        }
    }, [href, sanitizedUrl, setProps]);
    return updateLocation;
};

/** Navigate with Dash history semantics unless the link requires native browser handling. */
export const navigateToLink = (
    { href, target, refresh, disabled }: LinkNavigationProps,
    event: React.MouseEvent | React.KeyboardEvent,
    allowNativeTargetHandling = true
) => {
    if (event.metaKey || event.shiftKey || event.altKey || event.ctrlKey) {
        return;
    }
    if (disabled || !href) {
        event.preventDefault();
        return;
    }
    if (target && target !== "_self" && allowNativeTargetHandling) return;

    event.preventDefault();
    const sanitizedUrl = cleanUrl(href);
    if (target && target !== "_self") {
        window.open(sanitizedUrl, target, "noopener,noreferrer");
        return;
    }
    if (refresh || isAbsoluteUrl(sanitizedUrl)) {
        window.location.href = sanitizedUrl;
    } else {
        window.history.pushState({}, "", sanitizedUrl);
        window.dispatchEvent(new CustomEvent("_dashprivate_pushstate"));
    }
    window.scrollTo(0, 0);
};

/** Find a linked item in a nested Ant Design menu item collection. */
export const findNavigationItem = (items: unknown, key: React.Key): NavigationItem | undefined => {
    if (!Array.isArray(items)) return undefined;

    for (const item of items as NavigationItem[]) {
        if (!item || typeof item !== "object") continue;
        if (String(item.key) === String(key) && item.href) return item;
        const child = findNavigationItem(item.children, key);
        if (child) return child;
    }
    return undefined;
};

export interface NavigationLinkProps extends Omit<LinkNavigationProps, "setProps"> {
    children?: React.ReactNode;
    className?: string;
    block?: boolean;
}

/** Anchor that follows Dash's client-side routing contract for internal URLs. */
export const NavigationLink = ({
    children,
    href,
    target,
    refresh = false,
    disabled = false,
    className,
    block = false,
}: NavigationLinkProps) => {
    const handleClick = useLinks({ href, target, refresh, disabled });
    const sanitizedUrl = href ? cleanUrl(href) : undefined;

    return React.createElement(
        "a",
        {
            href: sanitizedUrl,
            target,
            rel: target === "_blank" ? "noopener noreferrer" : undefined,
            className,
            onClick: handleClick,
            style: {
                color: "inherit",
                display: block ? "block" : "inline",
                textDecoration: "none",
                width: block ? "100%" : undefined,
            },
        },
        children
    );
};
