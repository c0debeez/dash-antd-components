import React from "react";
import AvatarGroupComponent from "../../AvatarGroup";
import { AvatarGroupProps } from "props/dataDisplay/AvatarGroup";

/** Groups avatars and collapses overflow using the max configuration. */
const AvatarGroup = (props: AvatarGroupProps) => <AvatarGroupComponent {...props} />;

export default AvatarGroup;
