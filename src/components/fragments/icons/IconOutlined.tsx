import { createIconVariant, IconContext } from "./createIconVariant";

declare const require: {
    context(directory: string, useSubdirectories: boolean, regExp: RegExp): IconContext;
};

const IconOutlined = createIconVariant(require.context("dac-icon-modules", false, /Outlined\.js$/));

export default IconOutlined;
