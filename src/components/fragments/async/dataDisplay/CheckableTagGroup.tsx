import React from "react";
import CheckableTagGroupComponent from "../../CheckableTagGroup";
import { CheckableTagGroupProps } from "props/dataDisplay/CheckableTagGroup";

/** Single- or multiple-selection checkable tag group. */
const CheckableTagGroup = (props: CheckableTagGroupProps) => <CheckableTagGroupComponent {...props} />;

export default CheckableTagGroup;
