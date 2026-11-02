import { flushSync } from "react-dom";

export type ViewOptions = { origin?: { x: number; y: number }; reverse?: boolean };
export type ViewController = {
    run: (update: () => void, options?: ViewOptions) => Promise<void>;
    cancel: () => void;
};
const controllers = new Map<string, ViewController>();
let queue = Promise.resolve();
let active: ViewController | undefined;

export const registerViewTransition = (id: string, controller: ViewController) => {
    controllers.set(id, controller);
    return () => {
        controller.cancel();
        if (controllers.get(id) === controller) controllers.delete(id);
    };
};

/** Run a synchronous client-side update inside the named Transition's snapshot boundary. */
export const runTransition = (id: string, update: () => void, options?: ViewOptions): Promise<void> => {
    const controller = controllers.get(id);
    if (!controller) return Promise.reject(new Error(`Transition '${id}' is not mounted in view mode.`));
    active?.cancel();
    const task = queue.then(async () => {
        // A queued update must not target a component removed during navigation.
        if (controllers.get(id) !== controller) return;
        active = controller;
        try {
            await controller.run(() => {
                flushSync(() => {
                    const result: unknown = update();
                    if (result && typeof (result as PromiseLike<unknown>).then === "function") {
                        void Promise.resolve(result).catch(() => undefined);
                        throw new Error("runTransition requires a synchronous update, not an async callback.");
                    }
                });
            }, options);
        } finally {
            if (active === controller) active = undefined;
        }
    });
    queue = task.catch(() => undefined);
    return task;
};
