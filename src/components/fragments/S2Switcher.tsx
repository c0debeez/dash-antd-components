import "@antv/s2-react-components/dist/s2-react-components.min.css";
import { theme as antdTheme } from "antd";
import React from "react";
import type {
    S2SwitcherFields,
    S2SwitcherProps,
    S2SwitcherResult,
    S2SwitcherResultItem,
} from "props/extensions/S2Switcher";
import { getLoadingState } from "utils/dash3";
import { S2SwitcherPatched } from "./S2SwitcherPatched";
import "./S2Switcher.css";

type ThemeVariables = React.CSSProperties & Record<`--antv-s2-${string}`, string>;

const normalizeItem = ({ id, displayName, checked }: S2SwitcherResultItem["items"][number]) => ({
    id,
    ...(displayName === undefined ? {} : { displayName }),
    ...(checked === undefined ? {} : { checked }),
});

export const normalizeSwitcherResult = (result: S2SwitcherResult): S2SwitcherResult => {
    const normalizeGroup = ({ items = [], hideItems = [] }: Partial<S2SwitcherResultItem> = {}) => ({
        items: items.map(normalizeItem),
        // items and hideItems contain the same object references upstream. Clone each
        // collection independently so hidden fields survive Dash serialization.
        hideItems: hideItems.map(normalizeItem),
    });
    return {
        rows: normalizeGroup(result.rows),
        columns: normalizeGroup(result.columns),
        values: normalizeGroup(result.values),
    };
};

const visibleIds = ({ items = [], hideItems = [] }: Partial<S2SwitcherResultItem> = {}) => {
    const hidden = new Set(hideItems.map(({ id }) => id));
    return items.filter(({ id }) => !hidden.has(id)).map(({ id }) => id);
};

const generateFields = (result: S2SwitcherResult): S2SwitcherFields => ({
    rows: visibleIds(result.rows),
    columns: visibleIds(result.columns),
    values: visibleIds(result.values),
});

/** Dash adapter for the AntV S2 row/column switcher. */
const S2Switcher = (props: S2SwitcherProps) => {
    const { token } = antdTheme.useToken();
    const {
        id,
        className,
        style,
        children,
        rows,
        columns,
        values,
        sheetType = "pivot",
        title,
        icon,
        popover,
        disabled,
        contentTitleText,
        resetText,
        innerContentClassName,
        allowExchangeHeader = true,
        result: _result,
        fields: _fields,
        n_submits = 0,
        loading_state,
        setProps,
        tabIndex,
        role,
        dir,
        lang,
        hidden,
        ...otherProps
    } = props;
    void [_result, _fields];

    const forwardedAttributes = Object.fromEntries(
        Object.entries(otherProps).filter(
            ([name, value]) => (name.startsWith("data-") || name.startsWith("aria-")) && value != null
        )
    );
    const onSubmit = (nextResult: S2SwitcherResult) => {
        const resultValue = normalizeSwitcherResult(nextResult);
        setProps?.({
            result: resultValue,
            fields: generateFields(resultValue),
            n_submits: n_submits + 1,
        });
    };
    const themeVariables: ThemeVariables = {
        "--antv-s2-container-background": token.colorBgElevated,
        "--antv-s2-block-background": token.colorFillTertiary,
        "--antv-s2-border": token.colorBorderSecondary,
        "--antv-s2-font-25": token.colorTextDisabled,
        "--antv-s2-font-65": token.colorTextSecondary,
        "--antv-s2-font-70": token.colorText,
        "--antv-s2-tooltip-background": token.colorBgSpotlight,
        color: token.colorText,
    };
    const themedPopover = {
        ...popover,
        classNames: {
            ...popover?.classNames,
            root: ["antv-s2-switcher-overlay", "dac-s2-switcher-overlay", popover?.classNames?.root]
                .filter(Boolean)
                .join(" "),
        },
        styles: {
            ...popover?.styles,
            root: {
                ...themeVariables,
                ...popover?.styles?.root,
            },
        },
    };

    return (
        <span
            {...forwardedAttributes}
            id={id}
            className={className}
            style={style}
            tabIndex={tabIndex}
            role={role}
            dir={dir}
            lang={lang}
            hidden={hidden}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            <S2SwitcherPatched
                rows={rows as never}
                columns={columns as never}
                values={values as never}
                sheetType={sheetType}
                title={title}
                icon={icon}
                popover={themedPopover}
                dragPortalStyle={themeVariables}
                disabled={disabled}
                contentTitleText={contentTitleText}
                resetText={resetText}
                innerContentClassName={innerContentClassName}
                allowExchangeHeader={allowExchangeHeader}
                onSubmit={onSubmit as never}
            >
                {children}
            </S2SwitcherPatched>
        </span>
    );
};

export default S2Switcher;
