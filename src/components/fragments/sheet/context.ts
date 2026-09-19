import type { SpreadSheet } from "@antv/s2";
import React from "react";

const SheetContext = React.createContext<SpreadSheet | undefined>(undefined);

export default SheetContext;
