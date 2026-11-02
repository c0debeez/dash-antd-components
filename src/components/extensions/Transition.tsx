import React from "react";
import { TransitionProps } from "props/extensions/Transition";
import TransitionComponent from "../fragments/Transition";

/** Animate visibility, height or an explicit client-side view update. */
const Transition = (props: TransitionProps) => <TransitionComponent {...props} />;

export default Transition;
