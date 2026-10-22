import type { Locale } from "antd/es/locale";
import type { AntdLocaleName } from "utils/locales";

type LazyAntdLocaleName = Exclude<AntdLocaleName, "en_US" | "zh_CN">;
type LocaleModule = { default: Locale };
type LocaleLoader = () => Promise<Locale>;

// Keep translations for different languages in separate lazy chunks.
const loadLocale = async (antdLocale: Promise<LocaleModule>, dayjsLocale: Promise<unknown>): Promise<Locale> => {
    const [antdLocaleModule] = await Promise.all([antdLocale, dayjsLocale]);
    return antdLocaleModule.default;
};

export const LAZY_ANTD_LOCALE_LOADERS: Record<LazyAntdLocaleName, LocaleLoader> = {
    ar_EG: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-ar" */ "antd/es/locale/ar_EG"),
            import(/* webpackChunkName: "async-locale-ar" */ "dayjs/locale/ar")
        ),
    az_AZ: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-az" */ "antd/es/locale/az_AZ"),
            import(/* webpackChunkName: "async-locale-az" */ "dayjs/locale/az")
        ),
    bg_BG: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-bg" */ "antd/es/locale/bg_BG"),
            import(/* webpackChunkName: "async-locale-bg" */ "dayjs/locale/bg")
        ),
    bn_BD: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-bn" */ "antd/es/locale/bn_BD"),
            import(/* webpackChunkName: "async-locale-bn" */ "dayjs/locale/bn-bd")
        ),
    by_BY: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-by" */ "antd/es/locale/by_BY"),
            import(/* webpackChunkName: "async-locale-by" */ "dayjs/locale/be")
        ),
    ca_ES: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-ca" */ "antd/es/locale/ca_ES"),
            import(/* webpackChunkName: "async-locale-ca" */ "dayjs/locale/ca")
        ),
    cs_CZ: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-cs" */ "antd/es/locale/cs_CZ"),
            import(/* webpackChunkName: "async-locale-cs" */ "dayjs/locale/cs")
        ),
    da_DK: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-da" */ "antd/es/locale/da_DK"),
            import(/* webpackChunkName: "async-locale-da" */ "dayjs/locale/da")
        ),
    de_DE: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-de" */ "antd/es/locale/de_DE"),
            import(/* webpackChunkName: "async-locale-de" */ "dayjs/locale/de")
        ),
    el_GR: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-el" */ "antd/es/locale/el_GR"),
            import(/* webpackChunkName: "async-locale-el" */ "dayjs/locale/el")
        ),
    en_GB: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-en" */ "antd/es/locale/en_GB"),
            import(/* webpackChunkName: "async-locale-en" */ "dayjs/locale/en-gb")
        ),
    es_ES: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-es" */ "antd/es/locale/es_ES"),
            import(/* webpackChunkName: "async-locale-es" */ "dayjs/locale/es")
        ),
    es_US: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-es" */ "antd/es/locale/es_US"),
            import(/* webpackChunkName: "async-locale-es" */ "dayjs/locale/es-us")
        ),
    et_EE: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-et" */ "antd/es/locale/et_EE"),
            import(/* webpackChunkName: "async-locale-et" */ "dayjs/locale/et")
        ),
    eu_ES: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-eu" */ "antd/es/locale/eu_ES"),
            import(/* webpackChunkName: "async-locale-eu" */ "dayjs/locale/eu")
        ),
    fa_IR: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-fa" */ "antd/es/locale/fa_IR"),
            import(/* webpackChunkName: "async-locale-fa" */ "dayjs/locale/fa")
        ),
    fi_FI: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-fi" */ "antd/es/locale/fi_FI"),
            import(/* webpackChunkName: "async-locale-fi" */ "dayjs/locale/fi")
        ),
    fr_BE: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-fr" */ "antd/es/locale/fr_BE"),
            import(/* webpackChunkName: "async-locale-fr" */ "dayjs/locale/fr")
        ),
    fr_CA: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-fr" */ "antd/es/locale/fr_CA"),
            import(/* webpackChunkName: "async-locale-fr" */ "dayjs/locale/fr-ca")
        ),
    fr_FR: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-fr" */ "antd/es/locale/fr_FR"),
            import(/* webpackChunkName: "async-locale-fr" */ "dayjs/locale/fr")
        ),
    ga_IE: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-ga" */ "antd/es/locale/ga_IE"),
            import(/* webpackChunkName: "async-locale-ga" */ "dayjs/locale/ga")
        ),
    gl_ES: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-gl" */ "antd/es/locale/gl_ES"),
            import(/* webpackChunkName: "async-locale-gl" */ "dayjs/locale/gl")
        ),
    he_IL: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-he" */ "antd/es/locale/he_IL"),
            import(/* webpackChunkName: "async-locale-he" */ "dayjs/locale/he")
        ),
    hi_IN: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-hi" */ "antd/es/locale/hi_IN"),
            import(/* webpackChunkName: "async-locale-hi" */ "dayjs/locale/hi")
        ),
    hr_HR: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-hr" */ "antd/es/locale/hr_HR"),
            import(/* webpackChunkName: "async-locale-hr" */ "dayjs/locale/hr")
        ),
    hu_HU: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-hu" */ "antd/es/locale/hu_HU"),
            import(/* webpackChunkName: "async-locale-hu" */ "dayjs/locale/hu")
        ),
    hy_AM: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-hy" */ "antd/es/locale/hy_AM"),
            import(/* webpackChunkName: "async-locale-hy" */ "dayjs/locale/hy-am")
        ),
    id_ID: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-id" */ "antd/es/locale/id_ID"),
            import(/* webpackChunkName: "async-locale-id" */ "dayjs/locale/id")
        ),
    is_IS: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-is" */ "antd/es/locale/is_IS"),
            import(/* webpackChunkName: "async-locale-is" */ "dayjs/locale/is")
        ),
    it_IT: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-it" */ "antd/es/locale/it_IT"),
            import(/* webpackChunkName: "async-locale-it" */ "dayjs/locale/it")
        ),
    ja_JP: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-ja" */ "antd/es/locale/ja_JP"),
            import(/* webpackChunkName: "async-locale-ja" */ "dayjs/locale/ja")
        ),
    ka_GE: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-ka" */ "antd/es/locale/ka_GE"),
            import(/* webpackChunkName: "async-locale-ka" */ "dayjs/locale/ka")
        ),
    kk_KZ: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-kk" */ "antd/es/locale/kk_KZ"),
            import(/* webpackChunkName: "async-locale-kk" */ "dayjs/locale/kk")
        ),
    km_KH: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-km" */ "antd/es/locale/km_KH"),
            import(/* webpackChunkName: "async-locale-km" */ "dayjs/locale/km")
        ),
    kmr_IQ: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-kmr" */ "antd/es/locale/kmr_IQ"),
            import(/* webpackChunkName: "async-locale-kmr" */ "dayjs/locale/ku")
        ),
    kn_IN: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-kn" */ "antd/es/locale/kn_IN"),
            import(/* webpackChunkName: "async-locale-kn" */ "dayjs/locale/kn")
        ),
    ko_KR: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-ko" */ "antd/es/locale/ko_KR"),
            import(/* webpackChunkName: "async-locale-ko" */ "dayjs/locale/ko")
        ),
    ku_IQ: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-ku" */ "antd/es/locale/ku_IQ"),
            import(/* webpackChunkName: "async-locale-ku" */ "dayjs/locale/ku")
        ),
    lt_LT: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-lt" */ "antd/es/locale/lt_LT"),
            import(/* webpackChunkName: "async-locale-lt" */ "dayjs/locale/lt")
        ),
    lv_LV: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-lv" */ "antd/es/locale/lv_LV"),
            import(/* webpackChunkName: "async-locale-lv" */ "dayjs/locale/lv")
        ),
    mk_MK: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-mk" */ "antd/es/locale/mk_MK"),
            import(/* webpackChunkName: "async-locale-mk" */ "dayjs/locale/mk")
        ),
    ml_IN: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-ml" */ "antd/es/locale/ml_IN"),
            import(/* webpackChunkName: "async-locale-ml" */ "dayjs/locale/ml")
        ),
    mn_MN: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-mn" */ "antd/es/locale/mn_MN"),
            import(/* webpackChunkName: "async-locale-mn" */ "dayjs/locale/mn")
        ),
    mr_IN: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-mr" */ "antd/es/locale/mr_IN"),
            import(/* webpackChunkName: "async-locale-mr" */ "dayjs/locale/mr")
        ),
    ms_MY: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-ms" */ "antd/es/locale/ms_MY"),
            import(/* webpackChunkName: "async-locale-ms" */ "dayjs/locale/ms-my")
        ),
    my_MM: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-my" */ "antd/es/locale/my_MM"),
            import(/* webpackChunkName: "async-locale-my" */ "dayjs/locale/my")
        ),
    nb_NO: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-nb" */ "antd/es/locale/nb_NO"),
            import(/* webpackChunkName: "async-locale-nb" */ "dayjs/locale/nb")
        ),
    ne_NP: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-ne" */ "antd/es/locale/ne_NP"),
            import(/* webpackChunkName: "async-locale-ne" */ "dayjs/locale/ne")
        ),
    nl_BE: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-nl" */ "antd/es/locale/nl_BE"),
            import(/* webpackChunkName: "async-locale-nl" */ "dayjs/locale/nl-be")
        ),
    nl_NL: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-nl" */ "antd/es/locale/nl_NL"),
            import(/* webpackChunkName: "async-locale-nl" */ "dayjs/locale/nl")
        ),
    pl_PL: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-pl" */ "antd/es/locale/pl_PL"),
            import(/* webpackChunkName: "async-locale-pl" */ "dayjs/locale/pl")
        ),
    pt_BR: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-pt" */ "antd/es/locale/pt_BR"),
            import(/* webpackChunkName: "async-locale-pt" */ "dayjs/locale/pt-br")
        ),
    pt_PT: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-pt" */ "antd/es/locale/pt_PT"),
            import(/* webpackChunkName: "async-locale-pt" */ "dayjs/locale/pt")
        ),
    ro_RO: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-ro" */ "antd/es/locale/ro_RO"),
            import(/* webpackChunkName: "async-locale-ro" */ "dayjs/locale/ro")
        ),
    ru_RU: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-ru" */ "antd/es/locale/ru_RU"),
            import(/* webpackChunkName: "async-locale-ru" */ "dayjs/locale/ru")
        ),
    si_LK: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-si" */ "antd/es/locale/si_LK"),
            import(/* webpackChunkName: "async-locale-si" */ "dayjs/locale/si")
        ),
    sk_SK: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-sk" */ "antd/es/locale/sk_SK"),
            import(/* webpackChunkName: "async-locale-sk" */ "dayjs/locale/sk")
        ),
    sl_SI: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-sl" */ "antd/es/locale/sl_SI"),
            import(/* webpackChunkName: "async-locale-sl" */ "dayjs/locale/sl")
        ),
    sq_AL: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-sq" */ "antd/es/locale/sq_AL"),
            import(/* webpackChunkName: "async-locale-sq" */ "dayjs/locale/sq")
        ),
    sr_RS: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-sr" */ "antd/es/locale/sr_RS"),
            import(/* webpackChunkName: "async-locale-sr" */ "dayjs/locale/sr")
        ),
    sv_SE: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-sv" */ "antd/es/locale/sv_SE"),
            import(/* webpackChunkName: "async-locale-sv" */ "dayjs/locale/sv")
        ),
    ta_IN: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-ta" */ "antd/es/locale/ta_IN"),
            import(/* webpackChunkName: "async-locale-ta" */ "dayjs/locale/ta")
        ),
    th_TH: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-th" */ "antd/es/locale/th_TH"),
            import(/* webpackChunkName: "async-locale-th" */ "dayjs/locale/th")
        ),
    tk_TK: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-tk" */ "antd/es/locale/tk_TK"),
            import(/* webpackChunkName: "async-locale-tk" */ "dayjs/locale/tk")
        ),
    tr_TR: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-tr" */ "antd/es/locale/tr_TR"),
            import(/* webpackChunkName: "async-locale-tr" */ "dayjs/locale/tr")
        ),
    uk_UA: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-uk" */ "antd/es/locale/uk_UA"),
            import(/* webpackChunkName: "async-locale-uk" */ "dayjs/locale/uk")
        ),
    ur_PK: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-ur" */ "antd/es/locale/ur_PK"),
            import(/* webpackChunkName: "async-locale-ur" */ "dayjs/locale/ur")
        ),
    uz_UZ: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-uz" */ "antd/es/locale/uz_UZ"),
            import(/* webpackChunkName: "async-locale-uz" */ "dayjs/locale/uz")
        ),
    vi_VN: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-vi" */ "antd/es/locale/vi_VN"),
            import(/* webpackChunkName: "async-locale-vi" */ "dayjs/locale/vi")
        ),
    zh_HK: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-zh" */ "antd/es/locale/zh_HK"),
            import(/* webpackChunkName: "async-locale-zh" */ "dayjs/locale/zh-hk")
        ),
    zh_TW: () =>
        loadLocale(
            import(/* webpackChunkName: "async-locale-zh" */ "antd/es/locale/zh_TW"),
            import(/* webpackChunkName: "async-locale-zh" */ "dayjs/locale/zh-tw")
        ),
};
