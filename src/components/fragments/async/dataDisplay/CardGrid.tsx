import React from "react";
import CardGridComponent from "../../CardGrid";
import { CardGridProps } from "props/dataDisplay/CardGrid";

/** Grid cell used inside Card. */
const CardGrid = (props: CardGridProps) => <CardGridComponent {...props} />;

export default CardGrid;
