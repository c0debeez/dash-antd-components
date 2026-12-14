type ChangeListener = () => void;
const subscriptions = new Map<string, { media: MediaQueryList; listeners: Set<ChangeListener>; changed: () => void }>();

/** Share browser subscriptions across mounted MediaQuery instances. */
export function subscribeMediaQuery(query: string, listener: ChangeListener) {
    let subscription = subscriptions.get(query);
    if (!subscription) {
        const media = window.matchMedia(query);
        const listeners = new Set<ChangeListener>();
        const changed = () => listeners.forEach((notify) => notify());
        if (media.addEventListener) media.addEventListener("change", changed);
        else media.addListener(changed);
        subscription = { media, listeners, changed };
        subscriptions.set(query, subscription);
    }
    const { media, listeners, changed } = subscription;
    listeners.add(listener);

    return {
        media,
        unsubscribe: () => {
            if (!listeners.delete(listener) || listeners.size) return;
            if (media.removeEventListener) media.removeEventListener("change", changed);
            else media.removeListener(changed);
            subscriptions.delete(query);
        },
    };
}
