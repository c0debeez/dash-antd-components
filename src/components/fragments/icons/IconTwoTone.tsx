import { createIconVariant, IconContext } from "./createIconVariant";

declare const require: {
    context(directory: string, useSubdirectories: boolean, regExp: RegExp): IconContext;
};

const IconTwoTone = createIconVariant(require.context("dac-icon-modules", false, /TwoTone\.js$/));

export default IconTwoTone;
