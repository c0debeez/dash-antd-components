export interface FunctionPropsObject {
    function: string;
    options?: Record<string, unknown>;
}

export function isPlainObject(o: unknown): o is Record<string, unknown> {
    if (typeof o !== "object" || o === null || Array.isArray(o) || o instanceof Date) {
        return false;
    }
    const prototype = Object.getPrototypeOf(o);
    return prototype === Object.prototype || prototype === null;
}

export function isFunctionPropsObject(value: unknown): value is FunctionPropsObject {
    if (!isPlainObject(value) || typeof value.function !== "string") {
        return false;
    }
    const keys = Object.keys(value);
    return keys.every((key) => key === "function" || key === "options");
}

function isFunction(value: unknown): value is (...args: unknown[]) => unknown {
    return typeof value === "function";
}

const SAFE_FUNCTION_SEGMENT = /^[A-Za-z_$][A-Za-z0-9_$]*$/;
const BLOCKED_FUNCTION_SEGMENTS = new Set([
    "__defineGetter__",
    "__defineSetter__",
    "__lookupGetter__",
    "__lookupSetter__",
    "__proto__",
    "arguments",
    "callee",
    "caller",
    "constructor",
    "eval",
    "prototype",
]);
const MAX_FUNCTION_PATH_LENGTH = 256;
const MAX_FUNCTION_PATH_DEPTH = 16;
const MAX_OPTION_DEPTH = 32;
const UNSAFE_OPTION_KEYS = new Set(["__proto__", "constructor", "prototype"]);

type FunctionRegistry = Record<string, unknown>;
const reportedMissingFunctions = new Set<string>();

function cloneSafeOptions(value: unknown, depth = 0): unknown {
    if (depth > MAX_OPTION_DEPTH) throw new Error("Function Props options exceed the maximum depth.");
    if (value === null || ["boolean", "number", "string"].includes(typeof value)) return value;
    if (Array.isArray(value)) return value.map((item) => cloneSafeOptions(item, depth + 1));
    if (!isPlainObject(value)) throw new Error("Function Props options must contain JSON-safe values only.");

    return Object.fromEntries(
        Object.entries(value).map(([key, item]) => {
            if (UNSAFE_OPTION_KEYS.has(key)) throw new Error("Function Props options contain an unsafe key.");
            return [key, cloneSafeOptions(item, depth + 1)];
        })
    );
}

function getRegisteredFunction(root: unknown, desc: unknown): unknown {
    if (typeof desc !== "string" || !desc || desc.length > MAX_FUNCTION_PATH_LENGTH) return undefined;
    const segments = desc.split(".");
    if (
        segments.length > MAX_FUNCTION_PATH_DEPTH ||
        segments.some((segment) => !SAFE_FUNCTION_SEGMENT.test(segment) || BLOCKED_FUNCTION_SEGMENTS.has(segment))
    ) {
        return undefined;
    }

    let current = root;
    for (const segment of segments) {
        if ((typeof current !== "object" && typeof current !== "function") || current === null) return undefined;
        const descriptor = Object.getOwnPropertyDescriptor(current as object, segment);
        // Accessors are deliberately excluded so resolution itself cannot execute code.
        if (!descriptor || !("value" in descriptor)) return undefined;
        current = descriptor.value;
    }
    return current;
}

function getFunctionRegistry(): FunctionRegistry | undefined {
    const descriptor = Object.getOwnPropertyDescriptor(window, "dashAntdFunctions");
    // The registry itself must be an own data property. This prevents a Window
    // prototype property or getter from becoming an execution source.
    if (!descriptor || !("value" in descriptor) || !isPlainObject(descriptor.value)) return undefined;
    return descriptor.value;
}

function reportMissingFunctionProps(functionName: unknown, error: Error): boolean {
    const reporterDescriptor = Object.getOwnPropertyDescriptor(window, "dashAntdOnError");
    if (!reporterDescriptor || !("value" in reporterDescriptor) || !isFunction(reporterDescriptor.value)) {
        return false;
    }

    try {
        reporterDescriptor.value({
            code: "missing-function-reference",
            functionName: typeof functionName === "string" ? functionName : null,
            message: error.message,
            source: "dash-antd-components",
        });
        return true;
    } catch {
        return false;
    }
}

function warnMissingFunctionProps(functionName: unknown, error: Error) {
    const key = typeof functionName === "string" ? functionName : error.message;
    if (reportedMissingFunctions.has(key)) {
        return;
    }
    reportedMissingFunctions.add(key);
    if (reportMissingFunctionProps(functionName, error)) {
        return;
    }
    console.error(error.message);
}

function resolveFunctionName(prop: FunctionPropsObject, context: Record<string, unknown> = {}): unknown {
    const options = cloneSafeOptions(prop.options ?? {});
    const path = prop.function;
    const reportMissing = () => {
        const reference = typeof path === "string" ? ` "${path}"` : "";
        const error = new Error(
            `FunctionProps${reference} must resolve to an own function in window.dashAntdFunctions.`
        );
        warnMissingFunctionProps(path, error);
    };
    if (!isFunction(getRegisteredFunction(getFunctionRegistry(), path))) reportMissing();
    // Memoized adapters must also see functions registered or replaced after resolution.
    return (...args: unknown[]) => {
        const callback = getRegisteredFunction(getFunctionRegistry(), path);
        if (!isFunction(callback)) {
            reportMissing();
            return undefined;
        }
        return callback(...args, options, context);
    };
}

/**
 * Resolves a prop or props object recursively.
 */
function isReactElementLike(value: unknown): value is Record<string, unknown> {
    return isPlainObject(value) && "$$typeof" in value && "props" in value;
}

function isDashComponentDescriptor(value: unknown): value is Record<string, unknown> {
    return (
        isPlainObject(value) &&
        typeof value.namespace === "string" &&
        typeof value.type === "string" &&
        "props" in value
    );
}

function resolvePropInternal(
    prop: unknown,
    context: Record<string, unknown>,
    visited: WeakMap<object, unknown>
): unknown {
    if (prop && typeof prop === "object" && visited.has(prop)) return visited.get(prop);
    // If it is a Function Props object.
    if (isFunctionPropsObject(prop)) {
        const resolved = resolveFunctionName(prop, context);
        visited.set(prop, resolved);
        return resolved;
    }
    // Dash component descriptors are converted by the owning component after
    // function resolution. React elements may contain cyclic owner metadata.
    if (isReactElementLike(prop) || isDashComponentDescriptor(prop)) {
        return prop;
    }
    if (Array.isArray(prop)) {
        visited.set(prop, prop);
        let result = prop;
        prop.forEach((value, index) => {
            const resolved = resolvePropInternal(value, context, visited);
            if (resolved !== value) {
                if (result === prop) result = prop.slice();
                result[index] = resolved;
            }
        });
        visited.set(prop, result);
        return result;
    }
    // If it's a plain object, recurse into its properties
    if (isPlainObject(prop)) {
        visited.set(prop, prop);
        let result = prop;
        for (const key of Object.keys(prop)) {
            const value = prop[key];
            const resolved = resolvePropInternal(value, context, visited);
            if (resolved !== value) {
                if (result === prop) result = { ...prop };
                Object.defineProperty(result, key, {
                    value: resolved,
                    enumerable: true,
                    writable: true,
                    configurable: true,
                });
            }
        }
        visited.set(prop, result);
        return result;
    }
    // Otherwise, return as-is (primitive, array, etc.)
    return prop;
}

export function resolveProp(prop: unknown, context: Record<string, unknown> = {}): unknown {
    return resolvePropInternal(prop, context, new WeakMap());
}

/** Resolve only the specified own keys of a props object, leaving arbitrary data props untouched. */
export function resolvePropKeys<T extends Record<string, unknown>>(
    props: T,
    keys: readonly string[],
    context: Record<string, unknown> = {}
): T {
    let result: Record<string, unknown> = props;
    for (const key of keys) {
        if (!Object.prototype.hasOwnProperty.call(props, key)) continue;
        const value = props[key];
        const resolved = resolveProp(value, context);
        if (resolved !== value) {
            if (result === props) result = { ...props };
            result[key] = resolved;
        }
    }
    return result as T;
}
