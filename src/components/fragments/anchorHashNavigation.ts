import React from "react";
import { AnchorLinkItemProps } from "props/navigation/Anchor";

type ScrollContainer = HTMLElement | Window;

interface HashNavigationOptions {
    items?: AnchorLinkItemProps[];
    offsetTop: number;
    targetContainer?: string;
    targetOffset?: number;
}

interface MatchedItem {
    href: string;
    item: AnchorLinkItemProps;
}

interface NavigationOwner {
    cancel: () => void;
    token: symbol;
}

const ALIGN_INTERVAL = 250;
const MAX_STABILIZATION_TIME = 10000;
const SCROLL_KEYS = new Set([
    "ArrowDown",
    "ArrowLeft",
    "ArrowRight",
    "ArrowUp",
    "End",
    "Home",
    "PageDown",
    "PageUp",
    " ",
]);
const navigationOwners = new WeakMap<object, NavigationOwner>();

const getTargetId = (hash: string) => {
    try {
        return decodeURIComponent(hash.slice(1));
    } catch {
        return hash.slice(1);
    }
};

const getLocalHash = (href: string) => {
    try {
        const current = new URL(window.location.href);
        const target = new URL(href, current);
        if (
            target.origin !== current.origin ||
            target.pathname !== current.pathname ||
            target.search !== current.search
        ) {
            return "";
        }
        return target.hash;
    } catch {
        return "";
    }
};

const findItem = (items: AnchorLinkItemProps[] | undefined, hash: string): MatchedItem | undefined => {
    const targetId = getTargetId(hash);
    for (const item of items || []) {
        const href = String(item.href);
        const itemHash = getLocalHash(href);
        if (itemHash && getTargetId(itemHash) === targetId) return { href, item };
        const child = findItem(item.children, hash);
        if (child) return child;
    }
    return undefined;
};

const getItemsSignature = (items: AnchorLinkItemProps[] | undefined): string =>
    JSON.stringify(
        (items || []).map((item) => [String(item.href), item.targetOffset ?? null, getItemsSignature(item.children)])
    );

const getLayoutRoot = (target: HTMLElement, container: ScrollContainer) => {
    if (container === window) return document.body;

    let root: HTMLElement = target;
    while (root.parentElement && root.parentElement !== container) {
        root = root.parentElement;
    }
    return root;
};

export const useAnchorHashNavigation = ({ items, offsetTop, targetContainer, targetOffset }: HashNavigationOptions) => {
    const [lockedHref, setLockedHref] = React.useState<string>();
    const cleanupRef = React.useRef<() => void>(() => undefined);
    const observedLocationRef = React.useRef("");
    const optionsRef = React.useRef<HashNavigationOptions>({ items, offsetTop, targetContainer, targetOffset });
    React.useLayoutEffect(() => {
        optionsRef.current = { items, offsetTop, targetContainer, targetOffset };
    }, [items, offsetTop, targetContainer, targetOffset]);
    const itemsSignature = getItemsSignature(items);

    const stopNavigation = React.useCallback((clearHighlight = true) => {
        cleanupRef.current();
        cleanupRef.current = () => undefined;
        if (clearHighlight) setLockedHref(undefined);
    }, []);

    const navigateToHash = React.useCallback(
        (href: string) => {
            stopNavigation();

            const navigationUrl = new URL(href, window.location.href);
            observedLocationRef.current = navigationUrl.href;
            const hash = getLocalHash(navigationUrl.href);
            const {
                items: currentItems,
                offsetTop: currentOffsetTop,
                targetContainer: selector,
                targetOffset: currentTargetOffset,
            } = optionsRef.current;
            const match = hash ? findItem(currentItems, hash) : undefined;
            if (!match) return;

            let cancelled = false;
            let interactionTarget: ScrollContainer | undefined;
            let mutationRoot: Node | undefined;
            let observedRoot: HTMLElement | undefined;
            let ownerContainer: object | undefined;
            let animationFrame: number | undefined;
            let mutationObserver: MutationObserver | undefined;
            let resizeObserver: ResizeObserver | undefined;
            const token = Symbol("anchor-hash-navigation");
            const targetId = getTargetId(hash);
            const alignmentOffset = match.item.targetOffset ?? currentTargetOffset ?? currentOffsetTop;

            const resolveContainer = (): ScrollContainer | null => {
                if (!selector) return window;
                try {
                    return document.querySelector<HTMLElement>(selector);
                } catch {
                    return null;
                }
            };

            const releaseOwnership = () => {
                if (ownerContainer && navigationOwners.get(ownerContainer)?.token === token) {
                    navigationOwners.delete(ownerContainer);
                }
                ownerContainer = undefined;
            };

            const cleanup = () => {
                cancelled = true;
                if (animationFrame !== undefined) window.cancelAnimationFrame(animationFrame);
                window.clearInterval(intervalId);
                window.clearTimeout(timeoutId);
                mutationObserver?.disconnect();
                resizeObserver?.disconnect();
                interactionTarget?.removeEventListener("wheel", cancelNavigation);
                interactionTarget?.removeEventListener("touchstart", cancelNavigation);
                interactionTarget?.removeEventListener("pointerdown", cancelNavigation);
                document.removeEventListener("keydown", cancelOnKeyboardScroll);
                releaseOwnership();
            };

            const cancelNavigation = () => {
                if (cancelled) return;
                cleanup();
                cleanupRef.current = () => undefined;
                setLockedHref(undefined);
            };

            const cancelOnKeyboardScroll = (event: Event) => {
                if (event instanceof KeyboardEvent && SCROLL_KEYS.has(event.key)) cancelNavigation();
            };

            const finishNavigation = () => {
                if (cancelled) return;
                alignTarget();
                cleanup();
                cleanupRef.current = () => undefined;
                setLockedHref(undefined);
            };

            const requestAlignment = () => {
                if (cancelled || animationFrame !== undefined) return;
                animationFrame = window.requestAnimationFrame(() => {
                    animationFrame = undefined;
                    alignTarget();
                });
            };

            const observeMutations = (root: Node) => {
                if (root === mutationRoot || typeof MutationObserver === "undefined") return;
                mutationRoot = root;
                mutationObserver?.disconnect();
                mutationObserver = new MutationObserver(requestAlignment);
                mutationObserver.observe(root, { childList: true, subtree: true });
            };

            const observeLayout = (target: HTMLElement, container: ScrollContainer) => {
                const root = getLayoutRoot(target, container);
                observeMutations(root);
                if (root === observedRoot || typeof ResizeObserver === "undefined") return;
                observedRoot = root;
                resizeObserver?.disconnect();
                resizeObserver = new ResizeObserver(requestAlignment);
                resizeObserver.observe(root);
            };

            const watchInteraction = (container: ScrollContainer) => {
                if (interactionTarget === container) return;
                interactionTarget = container;
                container.addEventListener("wheel", cancelNavigation, { once: true, passive: true });
                container.addEventListener("touchstart", cancelNavigation, { once: true, passive: true });
                container.addEventListener("pointerdown", cancelNavigation, { once: true, passive: true });
                document.addEventListener("keydown", cancelOnKeyboardScroll);
            };

            const claimContainer = (container: ScrollContainer) => {
                const key = container as object;
                if (ownerContainer === key) return true;
                navigationOwners.get(key)?.cancel();
                if (cancelled) return false;
                navigationOwners.set(key, { cancel: cancelNavigation, token });
                ownerContainer = key;
                return true;
            };

            const alignTarget = () => {
                if (cancelled) return false;
                const target = document.getElementById(targetId);
                const container = resolveContainer();
                if (!target || !container) {
                    observeMutations(document.body);
                    return false;
                }

                const containerElement = container === window ? undefined : (container as HTMLElement);
                if (containerElement && !containerElement.contains(target)) return false;
                if (!claimContainer(container)) return false;

                watchInteraction(container);
                observeLayout(target, container);
                const containerTop = containerElement?.getBoundingClientRect().top ?? 0;
                const delta = target.getBoundingClientRect().top - containerTop - alignmentOffset;
                if (Math.abs(delta) > 0.5) {
                    if (!containerElement) {
                        window.scrollBy(0, delta);
                    } else {
                        containerElement.scrollTop += delta;
                    }
                }
                return true;
            };

            setLockedHref(match.href);
            observeMutations(document.body);
            const intervalId = window.setInterval(alignTarget, ALIGN_INTERVAL);
            const timeoutId = window.setTimeout(finishNavigation, MAX_STABILIZATION_TIME);
            cleanupRef.current = cleanup;
            requestAlignment();
        },
        [stopNavigation]
    );

    React.useEffect(() => {
        const navigateFromLocation = () => {
            if (window.location.href !== observedLocationRef.current) navigateToHash(window.location.href);
        };
        window.addEventListener("hashchange", navigateFromLocation);
        window.addEventListener("popstate", navigateFromLocation);
        return () => {
            window.removeEventListener("hashchange", navigateFromLocation);
            window.removeEventListener("popstate", navigateFromLocation);
            stopNavigation(false);
        };
    }, [navigateToHash, stopNavigation]);

    React.useEffect(() => {
        navigateToHash(window.location.href);
    }, [itemsSignature, navigateToHash, offsetTop, targetContainer, targetOffset]);

    React.useEffect(() => {
        if (window.location.href !== observedLocationRef.current) navigateToHash(window.location.href);
    });

    return { lockedHref, navigateToHash };
};
