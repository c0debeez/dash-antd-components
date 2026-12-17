import { SUPPORTED_ANTD_LOCALE_NAMES } from "utils/locales";
import type { AntdLocaleName } from "utils/locales";

export interface ExtensionLocaleValue {
    downloadImage: string;
}

type ExtensionLocaleCode<T extends string = AntdLocaleName> = T extends `${infer Language}_${infer Region}`
    ? `${Lowercase<Language>}-${Lowercase<Region>}`
    : Lowercase<T>;
type ExtensionLanguage<T extends string = AntdLocaleName> = T extends `${infer Language}_${string}`
    ? Lowercase<Language>
    : Lowercase<T>;

const languageLocales = {
    ar: { downloadImage: "تنزيل الصورة" },
    az: { downloadImage: "Şəkli endir" },
    bg: { downloadImage: "Изтегляне на изображение" },
    bn: { downloadImage: "ছবি ডাউনলোড করুন" },
    by: { downloadImage: "Спампаваць выяву" },
    ca: { downloadImage: "Baixa la imatge" },
    cs: { downloadImage: "Stáhnout obrázek" },
    da: { downloadImage: "Download billede" },
    de: { downloadImage: "Bild herunterladen" },
    el: { downloadImage: "Λήψη εικόνας" },
    en: { downloadImage: "Download image" },
    es: { downloadImage: "Descargar imagen" },
    et: { downloadImage: "Laadi pilt alla" },
    eu: { downloadImage: "Deskargatu irudia" },
    fa: { downloadImage: "دانلود تصویر" },
    fi: { downloadImage: "Lataa kuva" },
    fr: { downloadImage: "Télécharger l’image" },
    ga: { downloadImage: "Íoslódáil an íomhá" },
    gl: { downloadImage: "Descargar imaxe" },
    he: { downloadImage: "הורדת תמונה" },
    hi: { downloadImage: "छवि डाउनलोड करें" },
    hr: { downloadImage: "Preuzmi sliku" },
    hu: { downloadImage: "Kép letöltése" },
    hy: { downloadImage: "Ներբեռնել պատկերը" },
    id: { downloadImage: "Unduh gambar" },
    is: { downloadImage: "Sækja mynd" },
    it: { downloadImage: "Scarica immagine" },
    ja: { downloadImage: "画像をダウンロード" },
    ka: { downloadImage: "სურათის ჩამოტვირთვა" },
    kk: { downloadImage: "Суретті жүктеп алу" },
    km: { downloadImage: "ទាញយករូបភាព" },
    kmr: { downloadImage: "Wêneyê dakêşin" },
    ku: { downloadImage: "وێنە دابگرە" },
    kn: { downloadImage: "ಚಿತ್ರವನ್ನು ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ" },
    ko: { downloadImage: "이미지 다운로드" },
    lt: { downloadImage: "Atsisiųsti vaizdą" },
    lv: { downloadImage: "Lejupielādēt attēlu" },
    mk: { downloadImage: "Преземи слика" },
    ml: { downloadImage: "ചിത്രം ഡൗൺലോഡ് ചെയ്യുക" },
    mn: { downloadImage: "Зургийг татах" },
    mr: { downloadImage: "प्रतिमा डाउनलोड करा" },
    ms: { downloadImage: "Muat turun imej" },
    my: { downloadImage: "ပုံကို ဒေါင်းလုဒ်လုပ်ပါ" },
    nb: { downloadImage: "Last ned bilde" },
    ne: { downloadImage: "तस्बिर डाउनलोड गर्नुहोस्" },
    nl: { downloadImage: "Afbeelding downloaden" },
    pl: { downloadImage: "Pobierz obraz" },
    pt: { downloadImage: "Transferir imagem" },
    ro: { downloadImage: "Descarcă imaginea" },
    ru: { downloadImage: "Скачать изображение" },
    si: { downloadImage: "රූපය බාගන්න" },
    sk: { downloadImage: "Stiahnuť obrázok" },
    sl: { downloadImage: "Prenesi sliko" },
    sq: { downloadImage: "Shkarko imazhin" },
    sr: { downloadImage: "Преузми слику" },
    sv: { downloadImage: "Ladda ned bild" },
    ta: { downloadImage: "படத்தைப் பதிவிறக்கவும்" },
    th: { downloadImage: "ดาวน์โหลดรูปภาพ" },
    tk: { downloadImage: "Suraty ýükläp al" },
    tr: { downloadImage: "Görseli indir" },
    uk: { downloadImage: "Завантажити зображення" },
    ur: { downloadImage: "تصویر ڈاؤن لوڈ کریں" },
    uz: { downloadImage: "Rasmni yuklab olish" },
    vi: { downloadImage: "Tải xuống hình ảnh" },
    zh: { downloadImage: "导出为图片" },
} satisfies Record<ExtensionLanguage, ExtensionLocaleValue>;

const localeOverrides: Partial<Record<ExtensionLocaleCode, ExtensionLocaleValue>> = {
    "pt-br": { downloadImage: "Baixar imagem" },
    "zh-hk": { downloadImage: "匯出為圖片" },
    "zh-tw": { downloadImage: "匯出為圖片" },
};

const normalizeLocaleCode = (value: string) => value.trim().toLowerCase().replace(/_/g, "-");

export const extensionLocale = Object.fromEntries(
    SUPPORTED_ANTD_LOCALE_NAMES.map((name) => {
        const code = normalizeLocaleCode(name) as ExtensionLocaleCode;
        const language = code.split("-")[0] as ExtensionLanguage;
        return [code, localeOverrides[code] || languageLocales[language]];
    })
) as Record<ExtensionLocaleCode, ExtensionLocaleValue>;

const localeAliases: Record<string, ExtensionLocaleCode> = {
    en: "en-us",
    es: "es-es",
    fr: "fr-fr",
    ku: "kmr-iq",
    nl: "nl-nl",
    pt: "pt-pt",
    "uz-latn": "uz-uz",
    zh: "zh-cn",
};

/** Resolve an Ant Design useLocale code, falling back to English for unknown locales. */
export const getExtensionLocale = (localeCode?: string): ExtensionLocaleValue => {
    const normalized = normalizeLocaleCode(localeCode || "en-us");
    const exact = extensionLocale[normalized as ExtensionLocaleCode];
    if (exact) return exact;

    const alias = localeAliases[normalized];
    if (alias) return extensionLocale[alias];

    const languageMatches = Object.keys(extensionLocale).filter((code) => code.startsWith(`${normalized}-`));
    if (languageMatches.length === 1) {
        return extensionLocale[languageMatches[0] as ExtensionLocaleCode];
    }
    return extensionLocale["en-us"];
};
