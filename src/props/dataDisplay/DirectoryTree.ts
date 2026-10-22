import { TreeProps } from "./Tree";

export interface DirectoryTreeProps extends TreeProps {
    /** Directory opening logic, options: false | click | doubleClick */
    expandAction?: false | "click" | "doubleClick";
}
