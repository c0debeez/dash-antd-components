import type { DashBaseProps } from "props/shared/dash";

export interface MermaidProps extends DashBaseProps {
    /** Mermaid diagram definition, without Markdown fences. */
    code: string;
    /** Accessible description of the diagram. */
    ariaLabel?: string;
}
