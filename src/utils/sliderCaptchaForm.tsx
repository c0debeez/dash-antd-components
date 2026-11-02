import React, { createContext } from "react";

export type CaptchaFormControl = {
    value?: boolean;
    onChange?: (value: boolean) => void;
    id?: string;
    "aria-describedby"?: string;
    "aria-invalid"?: boolean;
    "aria-required"?: boolean;
};

export const CaptchaFormContext = createContext<CaptchaFormControl | undefined>(undefined);

// Form's injected props must cross DashWrapper's memoization boundary via context.
export const CaptchaFormField = ({ children, ...control }: CaptchaFormControl & { children?: React.ReactNode }) => (
    <CaptchaFormContext.Provider value={control}>{children}</CaptchaFormContext.Provider>
);
