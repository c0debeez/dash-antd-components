import React from "react";
import SheetImpl from "../../Sheet";
import { SheetProps } from "props/extensions/Sheet";

/** Async forwarding entry for AntV S2. */
const Sheet = (props: SheetProps) => <SheetImpl {...props} />;

export default Sheet;
