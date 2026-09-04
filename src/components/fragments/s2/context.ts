import type { SpreadSheet } from "@antv/s2";
import React from "react";

const S2SheetContext = React.createContext<SpreadSheet | undefined>(undefined);

export default S2SheetContext;
