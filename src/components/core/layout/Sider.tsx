import React from "react";
import SiderComponent from "../../fragments/Sider";
import { SiderProps } from "props/layout";
import { setPersistence } from "utils/dash3";

/** Sider */
const Sider = (props: SiderProps) => <SiderComponent {...props} />;

setPersistence(Sider as React.ComponentType<unknown>, ["collapsed"]);

export default Sider;
