import React, { useEffect, useMemo, useState } from "react";
import AntdCalendar from "antd/es/calendar";
import Col from "antd/es/col";
import Radio from "antd/es/radio";
import Row from "antd/es/row";
import Select from "antd/es/select";
import dayjs, { Dayjs } from "dayjs";
import { HolidayUtil, Lunar } from "lunar-typescript";
import { LunarCalendarProps } from "props/lunarCalendar";
import { getLoadingState } from "utils/dash3";
import { cleanAntdProps, withDefaultConfigProvider } from "utils/antd";
import { DEFAULT_ANTD_LOCALE } from "utils/locales";
import "./LunarCalendar.css";

const classNames = (...values: Array<string | false | null | undefined>) => values.filter(Boolean).join(" ");

const getYearLabel = (year: number) => {
    const lunar = Lunar.fromDate(new Date(year + 1, 0));
    return `${lunar.getYearInChinese()}年（${lunar.getYearInGanZhi()}${lunar.getYearShengXiao()}年）`;
};

const getMonthLabel = (month: number, value: Dayjs) => {
    const lunar = Lunar.fromDate(new Date(value.year(), month));
    return `${month + 1}月（${lunar.getMonthInChinese()}月）`;
};

/** Chinese lunar calendar with the same date, month, holiday, and header rendering as the Ant Design demo. */
const LunarCalendar = (props: LunarCalendarProps) => {
    const {
        className,
        defaultValue,
        fullscreen = false,
        loading_state,
        mode,
        n_changes,
        n_panel_changes,
        n_selects,
        setProps,
        style,
        validRange,
        value,
    } = props;
    const initialDate = useMemo(() => dayjs(value || defaultValue || undefined), []); // eslint-disable-line react-hooks/exhaustive-deps
    const [selectedDate, setSelectedDate] = useState(initialDate);
    const [panelDate, setPanelDate] = useState(initialDate);
    const [panelMode, setPanelMode] = useState<"month" | "year">(mode || "month");
    const resolved = cleanAntdProps(props as unknown as Record<string, unknown>);

    useEffect(() => {
        if (value) {
            const next = dayjs(value);
            setSelectedDate(next);
            setPanelDate(next);
        }
    }, [value]);

    useEffect(() => {
        if (mode) setPanelMode(mode);
    }, [mode]);

    const calendarRange = useMemo(
        () => (validRange?.length === 2 ? ([dayjs(validRange[0]), dayjs(validRange[1])] as [Dayjs, Dayjs]) : undefined),
        [validRange]
    );

    const fullCellRender: React.ComponentProps<typeof AntdCalendar>["fullCellRender"] = (date, info) => {
        if (info.type === "date") {
            const lunarDate = Lunar.fromDate(date.toDate());
            const holiday = HolidayUtil.getHoliday(date.year(), date.month() + 1, date.date());
            const displayHoliday = holiday?.getTarget() === holiday?.getDay() ? holiday?.getName() : undefined;
            const solarTerm = lunarDate.getJieQi();
            const isWeekend = date.day() === 0 || date.day() === 6;

            return React.cloneElement(info.originNode as React.ReactElement<Record<string, unknown>>, {
                className: classNames(
                    "dac-lunar-calendar-date-cell",
                    selectedDate.isSame(date, "date") && "dac-lunar-calendar-current",
                    date.isSame(dayjs(), "date") && "dac-lunar-calendar-today"
                ),
                children: (
                    <div className="dac-lunar-calendar-text">
                        <span
                            className={classNames(
                                isWeekend && "dac-lunar-calendar-weekend",
                                !panelDate.isSame(date, "month") && "dac-lunar-calendar-gray"
                            )}
                        >
                            {date.date()}
                        </span>
                        <div className="dac-lunar-calendar-lunar">
                            {displayHoliday || solarTerm || lunarDate.getDayInChinese()}
                        </div>
                    </div>
                ),
            });
        }

        if (info.type === "month") {
            const lunarDate = Lunar.fromDate(new Date(date.year(), date.month()));
            return (
                <div
                    className={classNames(
                        "dac-lunar-calendar-month-cell",
                        selectedDate.isSame(date, "month") && "dac-lunar-calendar-month-current"
                    )}
                >
                    {`${date.month() + 1}月（${lunarDate.getMonthInChinese()}月）`}
                </div>
            );
        }

        return info.originNode;
    };

    const headerRender: React.ComponentProps<typeof AntdCalendar>["headerRender"] = ({
        value: headerValue,
        type,
        onChange,
        onTypeChange,
    }) => {
        const year = headerValue.year();
        const month = headerValue.month();
        const monthOptions = Array.from({ length: 12 }, (_, index) => ({
            label: getMonthLabel(index, headerValue),
            value: index,
        }));
        const yearOptions = Array.from({ length: 20 }, (_, index) => {
            const optionYear = year - 10 + index;
            return { label: getYearLabel(optionYear), value: optionYear };
        });

        return (
            <Row justify="end" gutter={8} style={{ padding: 8 }}>
                <Col>
                    <Select
                        size="small"
                        popupMatchSelectWidth={false}
                        className="my-year-select"
                        value={year}
                        options={yearOptions}
                        onChange={(newYear) => onChange(headerValue.clone().year(newYear))}
                    />
                </Col>
                <Col>
                    <Select
                        size="small"
                        popupMatchSelectWidth={false}
                        value={month}
                        options={monthOptions}
                        onChange={(newMonth) => onChange(headerValue.clone().month(newMonth))}
                    />
                </Col>
                <Col>
                    <Radio.Group size="small" value={type} onChange={(event) => onTypeChange(event.target.value)}>
                        <Radio.Button value="month">月</Radio.Button>
                        <Radio.Button value="year">年</Radio.Button>
                    </Radio.Group>
                </Col>
            </Row>
        );
    };

    delete resolved.className;
    delete resolved.defaultValue;
    delete resolved.fullscreen;
    delete resolved.mode;
    delete resolved.style;
    delete resolved.validRange;
    delete resolved.value;

    return withDefaultConfigProvider(
        <div
            className={classNames("dac-lunar-calendar", className)}
            style={style as React.CSSProperties}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            <AntdCalendar
                {...(resolved as React.ComponentProps<typeof AntdCalendar>)}
                fullscreen={fullscreen}
                value={panelDate}
                mode={panelMode}
                validRange={calendarRange}
                fullCellRender={fullCellRender}
                headerRender={headerRender}
                onChange={(date) => {
                    setPanelDate(date);
                    setProps?.({ value: date.format("YYYY-MM-DD"), n_changes: (n_changes || 0) + 1 });
                }}
                onPanelChange={(date, nextMode) => {
                    setPanelDate(date);
                    setPanelMode(nextMode);
                    setProps?.({
                        value: date.format("YYYY-MM-DD"),
                        mode: nextMode,
                        n_panel_changes: (n_panel_changes || 0) + 1,
                    });
                }}
                onSelect={(date, info) => {
                    setSelectedDate(date);
                    setProps?.({
                        value: date.format("YYYY-MM-DD"),
                        selectSource: info.source,
                        n_selects: (n_selects || 0) + 1,
                    });
                }}
            />
        </div>,
        {
            ...(props as unknown as Parameters<typeof withDefaultConfigProvider>[1]),
            locale: DEFAULT_ANTD_LOCALE,
        }
    );
};

export default LunarCalendar;
