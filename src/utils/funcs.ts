import { path } from "ramda";

const funcPropsMap = {};

// parses function as props from other props
// Note: parseFuncProps is for optional props. If other props includes required props, they must be passed to the component explicitly
export function parseFuncProps(
    comp: string,
    props: Record<string, unknown>,
    context: Record<string, unknown> = {}
): Record<string, unknown> {
    const funcProps: Record<string, unknown> = { ...props };
    if (funcPropsMap[comp]) {
        funcPropsMap[comp].forEach((val: string) => {
            if (path(val.split("."), funcProps)) {
                funcProps[val] = resolveProp(funcProps[val], context);
            }
        });
    }
    return funcProps;
}

export function isPlainObject(o: unknown): o is Record<string, unknown> {
    if (typeof o !== "object" || o === null || Array.isArray(o) || o instanceof Date) {
        return false;
    }
    const prototype = Object.getPrototypeOf(o);
    return prototype === Object.prototype || prototype === null;
}

function isFunction(value: unknown): value is (...args: unknown[]) => unknown {
    return typeof value === "function";
}

function getDescendantProp(obj: Record<string, unknown>, desc: string): unknown {
    const root = obj.dashAntdFunctions;
    if (!root || typeof desc !== "string") return undefined;
    return desc.split(".").reduce((current, segment) => current?.[segment], root);
}

function resolveFunctionName(prop: Record<string, unknown>, context: Record<string, unknown> = {}): unknown {
    const options = prop.options || {};
    const functionName = getDescendantProp(window as unknown as Record<string, unknown>, prop.function as string);
    if (functionName === undefined) {
        throw new Error(`No match for [${prop.function}] in window.dashAntdFunctions.`);
    }
    if (isFunction(functionName) && context) {
        return (...args: unknown[]) => functionName(...args, options, context);
    }
    return functionName;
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

function resolvePropInternal(prop: unknown, context: Record<string, unknown>, visited: WeakSet<object>): unknown {
    // If it's a function reference object
    if (isPlainObject(prop) && "function" in prop) {
        return resolveFunctionName(prop, context);
    }
    // Dash component descriptors are converted by the owning component after
    // function resolution. React elements may contain cyclic owner metadata.
    if (isReactElementLike(prop) || isDashComponentDescriptor(prop)) {
        return prop;
    }
    if (Array.isArray(prop)) {
        return prop.map((value) => resolvePropInternal(value, context, visited));
    }
    // If it's a plain object, recurse into its properties
    if (isPlainObject(prop)) {
        if (visited.has(prop)) {
            return prop;
        }
        visited.add(prop);
        return Object.fromEntries(
            Object.entries(prop).map(([key, value]) => [key, resolvePropInternal(value, context, visited)])
        );
    }
    // Otherwise, return as-is (primitive, array, etc.)
    return prop;
}

export function resolveProp(prop: unknown, context: Record<string, unknown> = {}): unknown {
    return resolvePropInternal(prop, context, new WeakSet());
}
