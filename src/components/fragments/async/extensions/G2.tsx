import React from "react";
import G2Impl from "../../G2";
import { G2Props } from "props/extensions/G2";

/** Async forwarding entry for G2. */
const G2 = (props: G2Props) => <G2Impl {...props} />;

export default G2;
