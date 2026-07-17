import React from "react";
import CardGridComponent from "../../CardGrid";
import { CardGridProps } from "props/dataDisplay";

/** Grid cell used inside Card. */
const CardGrid = (props: CardGridProps) => <CardGridComponent {...props} />;
export default CardGrid;
