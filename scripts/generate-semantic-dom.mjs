import fs from "node:fs";
import path from "node:path";
import ts from "typescript";

const root = process.cwd();
const virtualFile = path.join(root, "__semantic_dom_scan__.tsx");
const sourceText = 'import * as antd from "antd"; antd;\n';
const compilerOptions = {
    esModuleInterop: true,
    jsx: ts.JsxEmit.ReactJSX,
    module: ts.ModuleKind.ESNext,
    moduleResolution: ts.ModuleResolutionKind.Bundler,
    skipLibCheck: true,
    strict: true,
    target: ts.ScriptTarget.ESNext,
};

const componentMap = {
    Alert: "Alert",
    Anchor: "Anchor",
    AutoComplete: "AutoComplete",
    Badge: "Badge",
    "Badge.Ribbon": "Ribbon",
    Breadcrumb: "Breadcrumb",
    Button: "Button",
    Calendar: "Calendar",
    Card: "Card",
    "Card.Meta": "CardMeta",
    Cascader: "Cascader",
    Checkbox: "Checkbox",
    "Checkbox.Group": "CheckboxGroup",
    Collapse: "Collapse",
    ColorPicker: "ColorPicker",
    DatePicker: "DatePicker",
    "DatePicker.RangePicker": "DateRangePicker",
    Descriptions: "Descriptions",
    Divider: "Divider",
    Drawer: "Drawer",
    Dropdown: "Dropdown",
    Empty: "Empty",
    FloatButton: "FloatButton",
    "FloatButton.Group": "FloatButtonGroup",
    "FloatButton.BackTop": "BackTop",
    Form: "Form",
    Image: "Image",
    "Image.PreviewGroup": "ImagePreviewGroup",
    Input: "Input",
    "Input.Search": "SearchInput",
    "Input.TextArea": "TextAreaInput",
    "Input.Password": "PasswordInput",
    "Input.OTP": "OTPInput",
    InputNumber: "InputNumber",
    "Layout.Sider": "Sider",
    Listy: "Listy",
    Masonry: "Masonry",
    Mentions: "Mentions",
    Menu: "Menu",
    Modal: "Modal",
    Pagination: "Pagination",
    Popconfirm: "Popconfirm",
    Popover: "Popover",
    Progress: "Progress",
    QRCode: "QRCode",
    Radio: "Radio",
    "Radio.Group": "RadioGroup",
    Result: "Result",
    Segmented: "Segmented",
    Select: "Select",
    Skeleton: "Skeleton",
    "Skeleton.Button": "ButtonSkeleton",
    "Skeleton.Avatar": "AvatarSkeleton",
    "Skeleton.Input": "InputSkeleton",
    "Skeleton.Image": "ImageSkeleton",
    "Skeleton.Node": "NodeSkeleton",
    Slider: "Slider",
    Space: "Space",
    Spin: "Spin",
    Splitter: "Splitter",
    Statistic: "Statistic",
    "Statistic.Timer": "StatisticTimer",
    Steps: "Steps",
    Switch: "Switch",
    Table: "Table",
    Tabs: "Tabs",
    Tag: "Tag",
    "Tag.CheckableTagGroup": "CheckableTagGroup",
    TimePicker: "TimePicker",
    "TimePicker.RangePicker": "TimeRangePicker",
    Tooltip: "Tooltip",
    Tour: "Tour",
    Transfer: "Transfer",
    Tree: "Tree",
    TreeSelect: "TreeSelect",
    Typography: "Typography",
    "Typography.Text": "Text",
    "Typography.Link": "Link",
    "Typography.Title": "Title",
    "Typography.Paragraph": "Paragraph",
    Upload: "Upload",
};

const host = ts.createCompilerHost(compilerOptions);
const defaultGetSourceFile = host.getSourceFile.bind(host);
host.getSourceFile = (fileName, languageVersion, ...args) =>
    path.resolve(fileName) === virtualFile
        ? ts.createSourceFile(fileName, sourceText, languageVersion, true, ts.ScriptKind.TSX)
        : defaultGetSourceFile(fileName, languageVersion, ...args);
host.fileExists = (fileName) => path.resolve(fileName) === virtualFile || ts.sys.fileExists(fileName);
host.readFile = (fileName) => (path.resolve(fileName) === virtualFile ? sourceText : ts.sys.readFile(fileName));

const program = ts.createProgram([virtualFile], compilerOptions, host);
const checker = program.getTypeChecker();
const sourceFile = program.getSourceFile(virtualFile);
const namespaceNode = sourceFile.statements[0].importClause.namedBindings.name;
const namespaceType = checker.getTypeAtLocation(namespaceNode);

const declarationFor = (symbol) => symbol.valueDeclaration || symbol.declarations?.[0] || sourceFile;

const propertyType = (type, propertyName) => {
    const property = type.getProperty(propertyName);
    return property ? checker.getTypeOfSymbolAtLocation(property, declarationFor(property)) : undefined;
};

const componentPropsType = (type) => {
    const signature = type.getCallSignatures()[0] || type.getConstructSignatures()[0];
    const parameter = signature?.getParameters()[0];
    return parameter ? checker.getTypeOfSymbolAtLocation(parameter, declarationFor(parameter)) : undefined;
};

const unionParts = (type) =>
    (type.isUnion() ? type.types : [type]).filter(
        (part) => !(part.flags & (ts.TypeFlags.Undefined | ts.TypeFlags.Null)) && part.getCallSignatures().length === 0
    );

const isString = (type) => Boolean(type.flags & (ts.TypeFlags.String | ts.TypeFlags.StringLiteral));
const isCSSProperties = (type) =>
    type.aliasSymbol?.name === "CSSProperties" ||
    type.symbol?.name === "CSSProperties" ||
    ["CSSProperties", "React.CSSProperties"].includes(checker.typeToString(type));

const semanticShape = (type, mode) => {
    const parts = unionParts(type);
    const allowString = mode === "classNames" && parts.some(isString);
    const allowStyle = mode === "styles" && parts.some(isCSSProperties);

    if (mode === "classNames" && parts.length > 0 && parts.every(isString)) return null;
    if (mode === "styles" && parts.length > 0 && parts.every(isCSSProperties)) return null;

    const objects = parts.filter((part) => !isString(part) && !(mode === "styles" && isCSSProperties(part)));
    const propertyNames = [
        ...new Set(objects.flatMap((part) => checker.getPropertiesOfType(part).map((property) => property.name))),
    ]
        .filter((name) => !["toString", "valueOf"].includes(name))
        .sort();

    if (propertyNames.length === 0) return null;

    const result = {};
    if (allowString) result.$string = true;
    if (allowStyle) result.$style = true;
    for (const propertyName of propertyNames) {
        for (const object of objects) {
            const nestedType = propertyType(object, propertyName);
            if (nestedType) {
                result[propertyName] = semanticShape(nestedType, mode);
                break;
            }
        }
    }
    return result;
};

const resolveComponentType = (qualifiedName) => {
    let current = namespaceType;
    for (const segment of qualifiedName.split(".")) {
        const symbol = current.getProperty(segment);
        if (!symbol) throw new Error(`Unable to resolve Ant Design export: ${qualifiedName}`);
        current = checker.getTypeOfSymbolAtLocation(symbol, declarationFor(symbol));
    }
    return current;
};

const semanticDOM = {};
for (const [antdName, componentName] of Object.entries(componentMap)) {
    const propsType = componentPropsType(resolveComponentType(antdName));
    const classNamesType = propertyType(propsType, "classNames");
    const stylesType = propertyType(propsType, "styles");
    if (!classNamesType || !stylesType) throw new Error(`${antdName} does not expose classNames and styles`);
    semanticDOM[componentName] = {
        classNames: semanticShape(classNamesType, "classNames"),
        styles: semanticShape(stylesType, "styles"),
    };
}

const without = (shape, key) => Object.fromEntries(Object.entries(shape).filter(([name]) => name !== key));
semanticDOM.Timeline = {
    classNames: without(semanticDOM.Steps.classNames, "itemSubtitle"),
    styles: without(semanticDOM.Steps.styles, "itemSubtitle"),
};
semanticDOM.ModalConfirm = structuredClone(semanticDOM.Modal);
const marqueeSlots = Object.fromEntries(["root", "content", "group", "item", "fade"].map((key) => [key, null]));
semanticDOM.Marquee = { classNames: marqueeSlots, styles: marqueeSlots };
const scrollAreaSlots = Object.fromEntries(["root", "content"].map((key) => [key, null]));
semanticDOM.ScrollArea = { classNames: scrollAreaSlots, styles: scrollAreaSlots };
const jsonTreeSlots = Object.fromEntries(
    [
        "root",
        "toolbar",
        "search",
        "tree",
        "node",
        "key",
        "value",
        "string",
        "number",
        "boolean",
        "null",
        "bracket",
        "count",
        "typeBadge",
        "indentGuide",
        "lineNumber",
        "copyButton",
        "editor",
        "highlight",
    ].map((key) => [key, null])
);
semanticDOM.JsonTree = { classNames: jsonTreeSlots, styles: jsonTreeSlots };
const jsonViewerSlots = Object.fromEntries(
    [
        "root",
        "toolbar",
        "content",
        "row",
        "toggle",
        "key",
        "value",
        "string",
        "number",
        "boolean",
        "null",
        "bracket",
        "count",
        "typeBadge",
        "indentGuide",
        "lineNumber",
        "ellipsis",
        "copyButton",
        "highlight",
    ].map((key) => [key, null])
);
semanticDOM.JsonViewer = { classNames: jsonViewerSlots, styles: jsonViewerSlots };
semanticDOM.Message = {
    classNames: Object.fromEntries(
        ["list", "listContent", "root", "wrapper", "icon", "title"].map((key) => [key, null])
    ),
    styles: Object.fromEntries(["list", "listContent", "root", "wrapper", "icon", "title"].map((key) => [key, null])),
};
semanticDOM.Notification = {
    classNames: Object.fromEntries(
        [
            "list",
            "listContent",
            "wrapper",
            "root",
            "title",
            "description",
            "actions",
            "icon",
            "section",
            "close",
            "progress",
        ].map((key) => [key, null])
    ),
    styles: Object.fromEntries(
        [
            "list",
            "listContent",
            "wrapper",
            "root",
            "title",
            "description",
            "actions",
            "icon",
            "section",
            "close",
            "progress",
        ].map((key) => [key, null])
    ),
};

const sorted = Object.fromEntries(Object.entries(semanticDOM).sort(([left], [right]) => left.localeCompare(right)));
const target = path.join(root, "build", "semantic-dom.json");
fs.mkdirSync(path.dirname(target), { recursive: true });
fs.writeFileSync(target, `${JSON.stringify(sorted, null, 2)}\n`);
