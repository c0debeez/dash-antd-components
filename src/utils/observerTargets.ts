type BindObserver = (target: HTMLElement, root: HTMLElement | null) => void | (() => void);

const subscribers = new Set<() => void>();
let observer: MutationObserver | undefined;

const subscribe = (update: () => void) => {
    if (typeof MutationObserver === "undefined") return undefined;
    if (!observer) {
        observer = new MutationObserver(() => subscribers.forEach((subscriber) => subscriber()));
        observer.observe(document.documentElement, {
            childList: true,
            subtree: true,
            attributes: true,
            attributeFilter: ["id"],
        });
    }
    subscribers.add(update);
    return () => {
        subscribers.delete(update);
        if (!subscribers.size) {
            observer?.disconnect();
            observer = undefined;
        }
    };
};

/** Rebind only when a target or root is mounted, removed, or replaced. */
export const watchObserverTargets = (
    targetId: string | undefined,
    rootId: string | undefined,
    wrapper: HTMLElement | null,
    bind: BindObserver
) => {
    let lastTarget: HTMLElement | null = null;
    let lastRoot: HTMLElement | null = null;
    let unbind: void | (() => void);

    const update = () => {
        const target = targetId === undefined ? wrapper : document.getElementById(targetId);
        const root = rootId === undefined ? null : document.getElementById(rootId);
        if (target === lastTarget && root === lastRoot) return;
        if (typeof unbind === "function") unbind();
        unbind = undefined;
        lastTarget = target;
        lastRoot = root;
        if (target && (rootId === undefined || root)) unbind = bind(target, root);
    };

    update();
    const unsubscribe = targetId !== undefined || rootId !== undefined ? subscribe(update) : undefined;
    return () => {
        unsubscribe?.();
        if (typeof unbind === "function") unbind();
    };
};
