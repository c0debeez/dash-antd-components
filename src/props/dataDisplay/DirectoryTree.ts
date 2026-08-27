import { TreeProps } from "./Tree";

export interface DirectoryTreeProps extends TreeProps {
    /** Ant Design expandAction configuration. */
    expandAction?: false | "click" | "doubleClick";
}
