import React from "react";
import AntdForm from "antd/es/form";
import { FormProviderProps } from "props/compound";
import { cleanAntdProps, renderDashSlot, sanitizeForDash } from "utils/antd";
/** Form.Provider */
const FormProvider = (props: FormProviderProps) => (
    <AntdForm.Provider
        {...cleanAntdProps(props as unknown as Record<string, unknown>)}
        onFormChange={(changedForm, info) =>
            props.setProps?.({
                changedForm,
                changedFields: sanitizeForDash(info.changedFields),
                n_form_changes: (props.n_form_changes || 0) + 1,
            })
        }
        onFormFinish={(finishedForm, info) =>
            props.setProps?.({
                finishedForm,
                finishedValues: sanitizeForDash(info.values),
                n_form_finishes: (props.n_form_finishes || 0) + 1,
            })
        }
    >
        {renderDashSlot(props.children)}
    </AntdForm.Provider>
);
export default FormProvider;
