import type { Locale } from "antd/es/locale";
import type { AntdLocaleName } from "utils/locales";

type LazyAntdLocaleName = Exclude<AntdLocaleName, "en_US" | "zh_CN">;
type LocaleModule = { default: Locale };
type LocaleLoader = () => Promise<Locale>;

const loadLocale = async (antdLocale: Promise<LocaleModule>, dayjsLocale: Promise<unknown>): Promise<Locale> => {
    const [antdLocaleModule] = await Promise.all([antdLocale, dayjsLocale]);
    return antdLocaleModule.default;
};

export const LAZY_ANTD_LOCALE_LOADERS: Record<LazyAntdLocaleName, LocaleLoader> = {
    ar_EG: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/ar_EG"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/ar")
        ),
    az_AZ: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/az_AZ"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/az")
        ),
    bg_BG: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/bg_BG"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/bg")
        ),
    bn_BD: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/bn_BD"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/bn-bd")
        ),
    by_BY: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/by_BY"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/be")
        ),
    ca_ES: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/ca_ES"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/ca")
        ),
    cs_CZ: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/cs_CZ"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/cs")
        ),
    da_DK: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/da_DK"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/da")
        ),
    de_DE: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/de_DE"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/de")
        ),
    el_GR: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/el_GR"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/el")
        ),
    en_GB: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/en_GB"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/en-gb")
        ),
    es_ES: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/es_ES"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/es")
        ),
    es_US: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/es_US"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/es-us")
        ),
    et_EE: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/et_EE"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/et")
        ),
    eu_ES: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/eu_ES"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/eu")
        ),
    fa_IR: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/fa_IR"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/fa")
        ),
    fi_FI: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/fi_FI"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/fi")
        ),
    fr_BE: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/fr_BE"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/fr")
        ),
    fr_CA: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/fr_CA"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/fr-ca")
        ),
    fr_FR: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/fr_FR"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/fr")
        ),
    ga_IE: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/ga_IE"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/ga")
        ),
    gl_ES: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/gl_ES"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/gl")
        ),
    he_IL: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/he_IL"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/he")
        ),
    hi_IN: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/hi_IN"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/hi")
        ),
    hr_HR: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/hr_HR"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/hr")
        ),
    hu_HU: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/hu_HU"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/hu")
        ),
    hy_AM: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/hy_AM"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/hy-am")
        ),
    id_ID: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/id_ID"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/id")
        ),
    is_IS: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/is_IS"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/is")
        ),
    it_IT: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/it_IT"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/it")
        ),
    ja_JP: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/ja_JP"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/ja")
        ),
    ka_GE: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/ka_GE"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/ka")
        ),
    kk_KZ: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/kk_KZ"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/kk")
        ),
    km_KH: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/km_KH"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/km")
        ),
    kmr_IQ: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/kmr_IQ"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/ku")
        ),
    kn_IN: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/kn_IN"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/kn")
        ),
    ko_KR: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/ko_KR"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/ko")
        ),
    ku_IQ: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/ku_IQ"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/ku")
        ),
    lt_LT: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/lt_LT"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/lt")
        ),
    lv_LV: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/lv_LV"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/lv")
        ),
    mk_MK: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/mk_MK"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/mk")
        ),
    ml_IN: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/ml_IN"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/ml")
        ),
    mn_MN: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/mn_MN"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/mn")
        ),
    mr_IN: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/mr_IN"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/mr")
        ),
    ms_MY: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/ms_MY"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/ms-my")
        ),
    my_MM: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/my_MM"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/my")
        ),
    nb_NO: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/nb_NO"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/nb")
        ),
    ne_NP: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/ne_NP"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/ne")
        ),
    nl_BE: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/nl_BE"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/nl-be")
        ),
    nl_NL: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/nl_NL"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/nl")
        ),
    pl_PL: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/pl_PL"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/pl")
        ),
    pt_BR: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/pt_BR"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/pt-br")
        ),
    pt_PT: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/pt_PT"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/pt")
        ),
    ro_RO: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/ro_RO"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/ro")
        ),
    ru_RU: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/ru_RU"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/ru")
        ),
    si_LK: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/si_LK"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/si")
        ),
    sk_SK: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/sk_SK"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/sk")
        ),
    sl_SI: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/sl_SI"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/sl")
        ),
    sq_AL: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/sq_AL"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/sq")
        ),
    sr_RS: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/sr_RS"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/sr")
        ),
    sv_SE: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/sv_SE"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/sv")
        ),
    ta_IN: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/ta_IN"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/ta")
        ),
    th_TH: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/th_TH"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/th")
        ),
    tk_TK: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/tk_TK"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/tk")
        ),
    tr_TR: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/tr_TR"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/tr")
        ),
    uk_UA: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/uk_UA"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/uk")
        ),
    ur_PK: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/ur_PK"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/ur")
        ),
    uz_UZ: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/uz_UZ"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/uz")
        ),
    vi_VN: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/vi_VN"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/vi")
        ),
    zh_HK: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/zh_HK"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/zh-hk")
        ),
    zh_TW: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale" */ "antd/es/locale/zh_TW"),
            import(/* webpackChunkName: "async-locale" */ "dayjs/locale/zh-tw")
        ),
};
