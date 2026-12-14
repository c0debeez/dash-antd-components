import fs from "node:fs";
import path from "node:path";
import ts from "typescript";

const root = process.cwd();
const filename = path.join(root, "dash_antd_components/metadata.json");
const config = ts.getParsedCommandLineOfConfigFile(path.join(root, "tsconfig.json"), {}, ts.sys);
if (!config) throw new Error("Cannot load TypeScript configuration");
const program = ts.createProgram(config.fileNames, config.options);
const checker = program.getTypeChecker();

const rawType = (type) => checker.typeToString(type);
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
    const raw = rawType(type);
    if (nodeType(type)) return { name: "node", raw };
    const simple = primitive(type);
    if (simple) return simple;
    if (ancestors.has(type) || ancestors.size > 6) return existing ?? { name: "any", raw };
    const next = new Set(ancestors).add(type);
    if (existing && existing.name !== "union") return normalize(existing, type, next);
    if (type.isUnion()) {
        const candidates = existing?.name === "union" ? existing.value : existing ? [existing] : [];
        const variants = type.types
            .filter((item) => !(item.flags & (ts.TypeFlags.Null | ts.TypeFlags.Undefined | ts.TypeFlags.Never)))
            .map((item) =>
                convert(
                    item,
                    candidates.find((candidate) => candidate.raw === rawType(item)),
                    next
                )
            );
        return {
            name: "union",
            value: [...new Map(variants.map((item) => [JSON.stringify(item), item])).values()],
            raw,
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
        return { name: "arrayOf", value: normalize(existing?.value, checker.getTypeArguments(type)[0], next), raw };
    }
    const indexed = checker.getIndexTypeOfType(type, ts.IndexKind.String);
    if (indexed) return { name: "objectOf", value: normalize(existing?.value, indexed, next), raw };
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
    if (!existing) return convert(type, undefined, ancestors);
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
    const defaults = persistence.get(component.displayName);
    if (defaults) {
        for (const name of ["persistence", "persistence_type", "persisted_props", ...defaults]) {
            if (!component.props[name]) throw new Error(`Unknown persistence field: ${component.displayName}.${name}`);
        }
        component.persistedProps = defaults;
        persistence.delete(component.displayName);
    } else if (component.props.persistence)
        throw new Error(`Missing persistence registration: ${component.displayName}`);
    const source = program.getSourceFile(path.resolve(componentPath));
    if (!source?.symbol) throw new Error(`No source module for ${componentPath}`);
    const exported = checker.getExportsOfModule(source.symbol).find((symbol) => symbol.name === "default");
    const signature = exported && symbolType(exported, source).getCallSignatures()[0];
    const props = signature?.getParameters()[0];
    if (!props) throw new Error(`No component props for ${componentPath}`);
    const propsType = symbolType(props, source);
    for (const [name, prop] of Object.entries(component.props)) {
        // These large upstream maps already have generated Semantic DOM/CSS
        // contracts in dash_prop_typing; do not expand them a second time.
        if (["style", "rootStyle", "styles", "classNames"].includes(name)) continue;
        const symbol = propsType.getProperty(name);
        if (symbol) prop.type = normalize(prop.type, symbolType(symbol, source));
    }
}
if (persistence.size) throw new Error(`Unknown components: ${[...persistence.keys()]}`);
fs.writeFileSync(filename, JSON.stringify(metadata));
