import React from "react";
import { ListItemProps } from "props/list";
import ListItemComponent from "../../ListItem";

/** List item */
const ListItem = (props: ListItemProps) => <ListItemComponent {...props} />;

export default ListItem;
