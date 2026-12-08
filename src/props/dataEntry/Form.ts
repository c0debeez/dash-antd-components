import type { FormProps as BaseFormProps } from "props/shared/antd";

export interface FormProps extends BaseFormProps {
    /** Validate on field changes without displaying field errors. Normal submission still validates and shows errors. */
    validateOnly?: boolean;
    /** Latest result of silent validation, emitted when validateOnly is enabled. */
    valid?: boolean;
}
