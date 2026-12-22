import fs from "node:fs";
import path from "node:path";
import ts from "typescript";

const root = process.cwd();
const filename = path.join(root, "dash_antd_components/metadata.json");
const config = ts.getParsedCommandLineOfConfigFile(path.join(root, "tsconfig.json"), {}, ts.sys);
if (!config) throw new Error("Cannot load TypeScript configuration");
const program = ts.createProgram(config.fileNames, config.options);
const checker = program.getTypeChecker();

const NULLISH_FLAGS = ts.TypeFlags.Undefined | ts.TypeFlags.Null | ts.TypeFlags.Never;
const rawType = (type) => checker.typeToString(type);
const stripNullish = (type) => {
    if (!type || !type.isUnion()) return type;
    const remaining = type.types.filter((item) => !(item.flags & NULLISH_FLAGS));
    if (remaining.length === 0) return type;
    if (remaining.length === 1) return remaining[0];
    if (remaining.length === 2 && remaining.every((item) => item.flags & ts.TypeFlags.BooleanLiteral)) {
        return checker.getBooleanType();
    }
    return type;
};
const symbolType = (symbol, fallback) =>
    checker.getTypeOfSymbolAtLocation(symbol, symbol.valueDeclaration ?? symbol.declarations?.[0] ?? fallback);
const primitive = (type) => {
    if (type.isIntersection()) {
        const scalar = type.types.find(
            (item) => item.flags & (ts.TypeFlags.StringLike | ts.TypeFlags.NumberLike | ts.TypeFlags.BooleanLike)
        );
        if (scalar) return primitive(scalar);
    }
    if (type.flags & ts.TypeFlags.BooleanLike) return { name: "bool", raw: "boolean" };
    if (type.flags & ts.TypeFlags.StringLiteral) return { name: "literal", value: type.value, raw: rawType(type) };
    if (type.flags & ts.TypeFlags.NumberLiteral) return { name: "literal", value: type.value, raw: rawType(type) };
    if (type.flags & ts.TypeFlags.StringLike) return { name: "string", raw: "string" };
    if (type.flags & ts.TypeFlags.NumberLike) return { name: "number", raw: "number" };
    if (type.flags & ts.TypeFlags.BigIntLike) return { name: "number", raw: "number" };
    if (type.flags & (ts.TypeFlags.Any | ts.TypeFlags.Unknown)) return { name: "any", raw: rawType(type) };
    return undefined;
};
const nodeType = (type) => {
    const name = type.aliasSymbol?.name ?? type.getSymbol()?.name;
    return ["ReactNode", "ReactElement", "ReactPortal"].includes(name) || /^Iterable<ReactNode>/.test(rawType(type));
};

function convert(type, existing, ancestors = new Set()) {
    type = stripNullish(type);
    const raw = rawType(type);
    if (nodeType(type)) return { name: "node", raw: "ReactNode" };
    const simple = primitive(type);
    if (simple) return simple;
    if (ancestors.has(type) || ancestors.size > 6) return existing ?? { name: "any", raw };
    const next = new Set(ancestors).add(type);
    if (existing && existing.name !== "union") return normalize(existing, type, next);
    if (type.isUnion()) {
        const candidates = existing?.name === "union" ? existing.value : existing ? [existing] : [];
        const variants = type.types
            .filter((item) => !(item.flags & NULLISH_FLAGS))
            .map((item) =>
                convert(
                    item,
                    candidates.find((candidate) => candidate.raw === rawType(item)),
                    next
                )
            );
        const deduped = [...new Map(variants.map((item) => [JSON.stringify(item), item])).values()];
        if (deduped.length === 1) return deduped[0];
        return {
            name: "union",
            value: deduped,
            raw: raw.replace(/\s*\|\s*undefined\b/g, ""),
        };
    }
    if (checker.isTupleType(type)) {
        return {
            name: "tuple",
            elements: checker.getTypeArguments(type).map((item) => convert(item, undefined, next)),
            raw,
        };
    }
    if (checker.isArrayType(type)) {
        const existingItem = existing?.name === "arrayOf" ? existing.value : undefined;
        return { name: "arrayOf", value: normalize(existingItem, checker.getTypeArguments(type)[0], next), raw };
    }
    const indexed = checker.getIndexTypeOfType(type, ts.IndexKind.String);
    if (indexed) {
        const existingValue = existing?.name === "objectOf" ? existing.value : undefined;
        return { name: "objectOf", value: normalize(existingValue, indexed, next), raw };
    }
    if (type.getCallSignatures().length) return { name: "func", raw };
    // Do not expand DOM classes or upstream engine internals into huge shapes.
    // Existing upstream metadata stays intact; only newly recovered branches
    // use the object boundary when the declaration is outside this project.
    const declarations = type.getSymbol()?.declarations ?? [];
    if (declarations.some((item) => item.getSourceFile().fileName.includes("node_modules")))
        return { name: "object", raw };
    const fields = {};
    for (const symbol of type.getProperties()) {
        if (symbol.name.startsWith("__@")) continue;
        const original = existing?.name === "shape" ? existing.value[symbol.name] : undefined;
        fields[symbol.name] = {
            description: ts.displayPartsToString(symbol.getDocumentationComment(checker)),
            required: !(symbol.flags & ts.SymbolFlags.Optional),
            ...normalize(original, symbolType(symbol, program.getSourceFiles()[0]), next),
        };
    }
    return { name: "shape", value: fields, raw };
}

function normalize(existing, type, ancestors = new Set()) {
    type = stripNullish(type);
    if (!existing) return convert(type, undefined, ancestors);
    if (existing.name === "any") {
        if (type.flags & (ts.TypeFlags.Any | ts.TypeFlags.Unknown)) return existing;
        return convert(type, undefined, ancestors);
    }
    if (existing.name === "enum") {
        const values = (existing.value ?? []).filter(
            (item) =>
                item &&
                item.value !== undefined &&
                item.value !== "undefined" &&
                item.value !== "'undefined'" &&
                item.value !== '"undefined"'
        );
        return { ...existing, value: values };
    }
    const simple = primitive(type);
    // Numeric literals were previously mistaken for boxed Number shapes.
    if (simple && existing.name === "shape") return simple;
    if (existing.name === "union") return convert(type, existing, ancestors);
    if (existing.name === "shape") {
        const fields = {};
        for (const [name, field] of Object.entries(existing.value)) {
            const symbol = type.getProperty(name);
            fields[name] = symbol
                ? { ...field, ...normalize(field, symbolType(symbol, program.getSourceFiles()[0]), ancestors) }
                : field;
        }
        return { ...existing, value: fields };
    }
    if (existing.name === "arrayOf" && checker.isArrayType(type)) {
        return { ...existing, value: normalize(existing.value, checker.getTypeArguments(type)[0], ancestors) };
    }
    if (existing.name === "objectOf") {
        const indexed = checker.getIndexTypeOfType(type, ts.IndexKind.String);
        if (indexed) return { ...existing, value: normalize(existing.value, indexed, ancestors) };
    }
    return existing;
}

// Derive the public defaults from the same literal registrations used by Dash.
const persistence = new Map();
const entry = program.getSourceFile(path.join(root, "src/index.ts"));
for (const statement of entry.statements) {
    if (!ts.isExpressionStatement(statement) || !ts.isCallExpression(statement.expression)) continue;
    const call = statement.expression;
    if (!ts.isIdentifier(call.expression) || call.expression.text !== "setPersistence") continue;
    const [component, fields] = call.arguments;
    if (
        !ts.isIdentifier(component) ||
        !ts.isArrayLiteralExpression(fields) ||
        !fields.elements.every(ts.isStringLiteral)
    ) {
        throw new Error("Expected setPersistence(Component, [string, ...])");
    }
    persistence.set(
        component.text,
        fields.elements.map((field) => field.text)
    );
}

const metadata = JSON.parse(fs.readFileSync(filename, "utf8"));
for (const [componentPath, component] of Object.entries(metadata)) {
    const source = program.getSourceFile(path.resolve(componentPath));
    if (!source?.symbol) throw new Error(`No source module for ${componentPath}`);
    const exported = checker.getExportsOfModule(source.symbol).find((symbol) => symbol.name === "default");
    const signature = exported && symbolType(exported, source).getCallSignatures()[0];
    const props = signature?.getParameters()[0];
    if (!props) throw new Error(`No component props for ${componentPath}`);
    const propsType = symbolType(props, source);
    const defaults = persistence.get(component.displayName);
    if (defaults) {
        for (const name of ["persistence", "persistence_type", "persisted_props", ...defaults]) {
            if (!component.props[name]) throw new Error(`Unknown persistence field: ${component.displayName}.${name}`);
        }
        const allowed = new Set(defaults);
        const persistedSymbol = propsType.getProperty("persisted_props");
        if (persistedSymbol) {
            const persistedType = stripNullish(symbolType(persistedSymbol, source));
            if (checker.isArrayType(persistedType)) {
                const elemType = stripNullish(checker.getTypeArguments(persistedType)[0]);
                const members = elemType.isUnion() ? elemType.types : [elemType];
                if (members.length && members.every((m) => Boolean(m.flags & ts.TypeFlags.StringLiteral))) {
                    for (const m of members) allowed.add(m.value);
                }
            }
        }
        const allowedFields = [...allowed];
        component.persistedProps = defaults;
        component.props.persisted_props.defaultValue = {
            value: JSON.stringify(defaults),
            computed: false,
        };
        component.props.persisted_props.type = {
            name: "arrayOf",
            value: {
                name: "enum",
                value: allowedFields.map((field) => ({ value: `'${field}'`, computed: false })),
            },
            raw: `Array<${allowedFields.map((field) => JSON.stringify(field)).join(" | ")}>`,
        };
        component.props.persistence_type.defaultValue = {
            value: "'local'",
            computed: false,
        };
        persistence.delete(component.displayName);
    } else if (component.props.persistence)
        throw new Error(`Missing persistence registration: ${component.displayName}`);
    for (const [name, prop] of Object.entries(component.props)) {
        // These large upstream maps already have generated Semantic DOM/CSS
        // contracts in dash_prop_typing; do not expand them a second time.
        if (["style", "rootStyle", "styles", "classNames"].includes(name)) continue;
        if (name === "persisted_props" && component.persistedProps) continue;
        const symbol = propsType.getProperty(name);
        if (symbol) prop.type = normalize(prop.type, symbolType(symbol, source));
    }
}
function pruneMetadata(node) {
    if (!node || typeof node !== "object") return node;
    if (Array.isArray(node)) return node.map(pruneMetadata);
    if (node.name === "union" && Array.isArray(node.value)) {
        const cleaned = node.value.map(pruneMetadata);
        const deduped = [...new Map(cleaned.map((item) => [JSON.stringify(item), item])).values()];
        if (deduped.length === 1) {
            const { description, required } = node;
            const single = { ...deduped[0] };
            if (description !== undefined) single.description = description;
            if (required !== undefined) single.required = required;
            return single;
        }
        const result = { ...node, value: deduped };
        delete result.raw;
        return result;
    }
    if (node.name === "enum" && Array.isArray(node.value)) {
        const result = {
            ...node,
            value: node.value.filter(
                (item) =>
                    item &&
                    item.value !== undefined &&
                    item.value !== "undefined" &&
                    item.value !== "'undefined'" &&
                    item.value !== '"undefined"'
            ),
        };
        delete result.raw;
        return result;
    }
    const result = {};
    for (const [key, value] of Object.entries(node)) {
        if (key === "raw") continue;
        result[key] = pruneMetadata(value);
    }
    return result;
}

if (persistence.size) throw new Error(`Unknown components: ${[...persistence.keys()]}`);
for (const component of Object.values(metadata)) {
    for (const prop of Object.values(component.props ?? {})) {
        if (prop.type) prop.type = pruneMetadata(prop.type);
    }
}
fs.writeFileSync(filename, JSON.stringify(metadata));
