import React from "react";
import AntdForm from "antd/es/form";
import { FormProviderProps } from "props/shared/compound";
import { cleanAntdProps, renderDashSlot, sanitizeForDash } from "utils/antd";

/** Form.Provider */
const FormProvider = (props: FormProviderProps) => (
    <AntdForm.Provider
        {...cleanAntdProps(props as unknown as Record<string, unknown>)}
        onFormChange={(changedForm, info) =>
            props.setProps?.({
                changedForm,
                changedFields: sanitizeForDash(info.changedFields),
            })
        }
        onFormFinish={(finishedForm, info) =>
            props.setProps?.({
                finishedForm,
                finishedValues: sanitizeForDash(info.values),
            })
        }
    >
        {renderDashSlot(props.children)}
    </AntdForm.Provider>
);

export default FormProvider;
