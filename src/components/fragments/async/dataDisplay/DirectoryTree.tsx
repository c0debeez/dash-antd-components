import React from "react";
import DirectoryTreeComponent from "../../DirectoryTree";
import { DirectoryTreeProps } from "props/dataDisplay/DirectoryTree";

/** File-system-style tree with click or double-click expansion. */
const DirectoryTree = (props: DirectoryTreeProps) => <DirectoryTreeComponent {...props} />;

export default DirectoryTree;
