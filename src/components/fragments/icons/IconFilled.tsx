import { createIconVariant, IconContext } from "./createIconVariant";

declare const require: {
    context(directory: string, useSubdirectories: boolean, regExp: RegExp): IconContext;
};

const IconFilled = createIconVariant(require.context("dac-icon-modules", false, /Filled\.js$/));

export default IconFilled;
