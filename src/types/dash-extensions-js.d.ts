declare module "dash-extensions-js" {
    export function resolveProp(prop: unknown, context?: unknown): unknown;

    export function resolveProps(
        props: Record<string, unknown>,
        functionalProps: string[],
        context?: unknown
    ): Record<string, unknown>;

    export function getDescendantProp(obj: unknown, desc: string): unknown;

    export function renderDashComponent(component: unknown, index?: number | null): unknown;

    export function renderDashComponents(
        props: Record<string, unknown>,
        propsToRender: string[]
    ): Record<string, unknown>;
}
