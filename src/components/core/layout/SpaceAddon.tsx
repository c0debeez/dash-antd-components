import React from "react";
import AntdSpace from "antd/es/space";
import { SpaceAddonProps } from "props/compound";
import { Compound } from "../../fragments/Compound";

/** Space.Addon */
const SpaceAddon = (props: SpaceAddonProps) => <Compound component={AntdSpace.Addon} dashProps={props} />;

export default SpaceAddon;
