import theme from "antd/es/theme";

const chineseFonts = '"PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", "Source Han Sans SC"';
const bareVariable = /var\(\s*(--[\w-]+)\s*\)/g;
const defaultCode = theme.defaultSeed.fontFamilyCode.replace(/,\s*monospace$/, "");
const defaultText = theme.defaultSeed.fontFamily.split(/,\s*sans-serif/)[0];

/** Keep configured fonts ahead of system fallbacks, including var() expressions with commas. */
export const getCodeFontFamily = ({ fontFamilyCode, fontFamily }: { fontFamilyCode: string; fontFamily: string }) => {
    const code = fontFamilyCode
        .replace(bareVariable, `var($1, ${defaultCode})`)
        .replace(/(?:^|,)\s*monospace\s*$/i, "");
    const generic = /(^|,\s*)(sans-serif|serif|system-ui)(?=\s*(?:,|$))/i;
    let text = fontFamily.replace(bareVariable, `var($1, ${defaultText})`);
    if (!fontFamily.includes(chineseFonts)) {
        text = generic.test(text) ? text.replace(generic, `$1${chineseFonts}, $2`) : `${text}, ${chineseFonts}`;
    }
    return [code || "ui-monospace", text, "monospace"].join(", ");
};
