import React from "react";
import CheckableTagComponent from "../../CheckableTag";
import { CheckableTagProps } from "props/dataDisplay/CheckableTag";

/** Individually controlled checkable tag. */
const CheckableTag = (props: CheckableTagProps) => <CheckableTagComponent {...props} />;

export default CheckableTag;
