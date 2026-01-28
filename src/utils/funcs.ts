import { path } from "ramda";

const funcPropsMap = {
    BackTop: ["target"],
    Button: ["classNames", "styles"],
};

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
    return typeof o === "object" && o !== null && !Array.isArray(o) && !(o instanceof Date);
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
    if (isFunction(functionName)) {
        // For styles and classNames, we need to call the function immediately with context
        // and return the result, not a wrapper function
        if (context && Object.keys(context).length > 0) {
            const result = functionName(context);

            // Merge additional properties from prop (excluding 'function' and 'options')
            const additionalProps = Object.keys(prop)
                .filter(key => key !== 'function' && key !== 'options')
                .reduce((acc, key) => {
                    acc[key] = prop[key];
                    return acc;
                }, {} as Record<string, unknown>);

            // Deep merge: if result is an object, merge additionalProps into it
            if (isPlainObject(result) && Object.keys(additionalProps).length > 0) {
                return deepMerge(result as Record<string, unknown>, additionalProps);
            }

            return result;
        }
        // For other cases (like BackTop target), return a wrapper function
        return (...args: unknown[]) => functionName(...args, options, context);
    }
    return functionName;
}

// Helper function to deep merge two objects
function deepMerge(target: Record<string, unknown>, source: Record<string, unknown>): Record<string, unknown> {
    const result = { ...target };

    for (const key in source) {
        if (isPlainObject(source[key]) && isPlainObject(result[key])) {
            result[key] = deepMerge(result[key] as Record<string, unknown>, source[key] as Record<string, unknown>);
        } else {
            result[key] = source[key];
        }
    }

    return result;
}
/**
 * Resolves a prop or props object recursively.
 */
export function resolveProp(prop: unknown, context: Record<string, unknown> = {}): unknown {
    // If it's a function reference object
    if (isPlainObject(prop) && "function" in prop) {
        return resolveFunctionName(prop, context);
    }
    // If it's a plain object, recurse into its properties
    if (isPlainObject(prop)) {
        return Object.fromEntries(Object.entries(prop).map(([key, value]) => [key, resolveProp(value, context)]));
    }
    // Otherwise, return as-is (primitive, array, etc.)
    return prop;
}
