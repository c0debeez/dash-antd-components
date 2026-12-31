import { createContext } from "react";

export const ImagePreviewContext = createContext<{
    thumbnails: Map<string, { enabled: boolean; src?: string }>;
    active?: string;
} | null>(null);
