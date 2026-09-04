import React from "react";
import AntdSpace from "antd/es/space";
import { AddonSpaceProps } from "props/shared/compound";
import { Compound } from "../../fragments/Compound";

/** Space.Addon */
const AddonSpace = (props: AddonSpaceProps) => <Compound component={AntdSpace.Addon} dashProps={props} />;

export default AddonSpace;
