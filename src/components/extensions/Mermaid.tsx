import React from "react";
import type { MermaidProps } from "props/extensions/Mermaid";
import { omit } from "utils/object";
import MermaidView from "../fragments/MermaidView";

/** Render a Mermaid diagram with highlighted source as a fallback. */
const Mermaid = (props: MermaidProps) => <MermaidView {...omit(["setProps"], props)} />;

export default Mermaid;
