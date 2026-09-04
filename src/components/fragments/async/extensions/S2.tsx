import React from "react";
import S2Impl from "../../S2";
import { S2Props } from "props/extensions/S2";

/** Async forwarding entry for AntV S2. */
const S2 = (props: S2Props) => <S2Impl {...props} />;

export default S2;
