import React, { useCallback, useEffect, useRef, useState } from "react";
import AntdForm from "antd/es/form";
import { FormProps } from "props/dataEntry/Form";
import { resolveAntdProps, sanitizeForDash } from "utils/antd";
import { getLoadingState } from "utils/dash3";

type ValidationCycle = React.MutableRefObject<{ submissions: number; pending: boolean }>;

const SilentValidation = ({
    publish,
    cycle,
    revision,
}: {
    publish: (valid: boolean) => void;
    cycle: ValidationCycle;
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
        if (cycle.current.submissions) {
            // Starting this validation now would invalidate the pending submit.
            cycle.current.pending = true;
            return;
        }
        let active = true;
        const finish = (valid: boolean) => {
            if (active && !cycle.current.submissions) publish(valid);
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
    }, [form, snapshot, publish, cycle, revision]);
    return null;
};

/** Form */
const Form = (props: FormProps) => {
    const { children, fields, loading_state, n_finish_failed, n_submit, setProps, valid, validateOnly, ...antdProps } =
        props;
    const cycle = useRef({ submissions: 0, pending: false });
    const [revision, revalidate] = useState(0);
    const validity = useRef({ valid, setProps });
    validity.current = { valid, setProps };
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
            {validateOnly && <SilentValidation publish={publish} cycle={cycle} revision={revision} />}
        </Component>
    );
};

export default Form;
