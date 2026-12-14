import type { DashBaseProps } from "props/shared/dash";

export interface MermaidProps extends DashBaseProps {
    /** Mermaid diagram definition, without Markdown fences. */
    code: string;
    /** Active view. User changes are published to Dash. Default: diagram */
    view?: "diagram" | "source";
    /** Show the view switch and SVG/PNG downloads. Default: true */
    showToolbar?: boolean;
    /** Download filename without an extension. Default: mermaid */
    filename?: string;
    /** Accessible description of the diagram. */
    ariaLabel?: string;
}
