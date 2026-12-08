import { createContext } from "react";

export const FormFieldContext = createContext<{ path: string; props: Record<string, unknown> } | null>(null);
