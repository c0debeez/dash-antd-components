import React, { useCallback, useEffect, useRef, useState } from "react";
import AntdForm from "antd/es/form";
import { FormProps } from "props/dataEntry/Form";
import { resolveAntdProps, sanitizeForDash } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const SilentValidation = ({
    publish,
    isSubmitting,
    revision,
}: {
    publish: (valid: boolean) => void;
    isSubmitting: (defer: boolean) => boolean;
    revision: number;
}) => {
    const form = AntdForm.useFormInstance();
    // Dash fields can mount after the Form. Watch registration as well as values.
    const snapshot = AntdForm.useWatch(
        useCallback((values: unknown) => ({ names: form.getFieldsError().map((field) => field.name), values }), [form]),
        form
    );
    useEffect(() => {
        if (snapshot === undefined) return;
        if (isSubmitting(true)) return;
        let active = true;
        const finish = (valid: boolean) => {
            if (active && !isSubmitting(false)) publish(valid);
        };
        if (snapshot.names.length === 0) {
            finish(false);
        } else {
            void form.validateFields({ validateOnly: true }).then(
                () => finish(true),
                (error: { outOfDate?: boolean } | undefined) => {
                    if (!error?.outOfDate) finish(false);
                }
            );
        }
        return () => {
            active = false;
        };
    }, [form, snapshot, publish, isSubmitting, revision]);
    return null;
};

/** Form */
const Form = (props: FormProps) => {
    const { children, fields, loading_state, n_finish_failed, n_submit, setProps, valid, validateOnly, ...antdProps } =
        props;
    const cycle = useRef({ submissions: 0, pending: false });
    const isSubmitting = useCallback((defer: boolean) => {
        if (!cycle.current.submissions) return false;
        // Defer silent validation so it cannot invalidate an active submission.
        if (defer) cycle.current.pending = true;
        return true;
    }, []);
    const [revision, revalidate] = useState(0);
    const validity = useRef({ valid, setProps });
    React.useLayoutEffect(() => {
        validity.current = { valid, setProps };
    }, [valid, setProps]);
    const publish = useCallback((nextValid: boolean) => {
        const current = validity.current;
        if (nextValid !== current.valid) current.setProps?.({ valid: nextValid });
    }, []);
    const finishSubmission = useCallback((outOfDate = false) => {
        const state = cycle.current;
        state.submissions = Math.max(0, state.submissions - 1);
        const fresh = !state.pending && !outOfDate;
        if (!fresh && !state.submissions) {
            state.pending = false;
            revalidate((previous) => previous + 1);
        }
        return fresh;
    }, []);
    const Component = AntdForm as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const onFinish = useCallback(
        (values: Record<string, unknown>) => {
            const current = finishSubmission();
            if (validateOnly && !current) return;
            setProps?.({
                values: sanitizeForDash(values) as Record<string, unknown>,
                n_submit: (n_submit || 0) + 1,
                ...(validateOnly ? { valid: true } : {}),
            });
        },
        [finishSubmission, n_submit, setProps, validateOnly]
    );
    const onFinishFailed = useCallback(
        (info: { errorFields?: unknown[]; outOfDate?: boolean; values?: Record<string, unknown> }) => {
            const current = finishSubmission(validateOnly && info.outOfDate);
            if (validateOnly && !current) return;
            const data = {
                values: sanitizeForDash(info.values || {}) as Record<string, unknown>,
                errorFields: sanitizeForDash(info.errorFields || []) as unknown[],
            };
            setProps?.({
                ...data,
                n_finish_failed: (n_finish_failed || 0) + 1,
                ...(validateOnly ? { valid: false } : {}),
            });
        },
        [finishSubmission, n_finish_failed, setProps, validateOnly]
    );

    return (
        <Component
            {...resolveAntdProps({ ...antdProps, fields } as unknown as Record<string, unknown>)}
            onSubmitCapture={
                validateOnly
                    ? () => {
                          cycle.current.submissions += 1;
                      }
                    : undefined
            }
            onFinish={onFinish}
            onFinishFailed={onFinishFailed}
            onFieldsChange={
                fields === undefined
                    ? undefined
                    : (_: unknown, allFields: FormProps["fields"]) => {
                          setProps?.({ fields: sanitizeForDash(allFields) });
                      }
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
            {validateOnly && <SilentValidation publish={publish} isSubmitting={isSubmitting} revision={revision} />}
        </Component>
    );
};

export default Form;
