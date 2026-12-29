const chineseFonts = '"PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", "Source Han Sans SC"';

/** Keep configured fonts ahead of system fallbacks, including var() expressions with commas. */
export const getCodeFontFamily = ({ fontFamilyCode, fontFamily }: { fontFamilyCode: string; fontFamily: string }) => {
    const code = fontFamilyCode.replace(/(?:^|,)\s*monospace\s*$/i, "");
    const generic = /(^|,\s*)(sans-serif|serif|system-ui)(?=\s*(?:,|$))/i;
    let text = fontFamily;
    if (!text.includes(chineseFonts)) {
        text = generic.test(text) ? text.replace(generic, `$1${chineseFonts}, $2`) : `${text}, ${chineseFonts}`;
    }
    return [code || "ui-monospace", text, "monospace"].join(", ");
};

/** Resolve whether an Ant Design background token represents a dark theme. */
export const isDarkColor = (color: string) => {
    const value = color.trim();
    const shortHex = /^#([\da-f])([\da-f])([\da-f])$/i.exec(value);
    const hex = /^#([\da-f]{2})([\da-f]{2})([\da-f]{2})$/i.exec(value);
    const rgb = /^rgba?\(\s*(\d+(?:\.\d+)?)\s*[, ]\s*(\d+(?:\.\d+)?)\s*[, ]\s*(\d+(?:\.\d+)?)/i.exec(value);
    const channels = shortHex
        ? shortHex.slice(1).map((channel) => parseInt(channel + channel, 16))
        : hex
          ? hex.slice(1).map((channel) => parseInt(channel, 16))
          : rgb
            ? rgb.slice(1).map(Number)
            : null;

    return channels ? channels[0] * 0.2126 + channels[1] * 0.7152 + channels[2] * 0.0722 < 128 : false;
};
