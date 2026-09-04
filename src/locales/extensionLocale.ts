import { SUPPORTED_ANTD_LOCALE_NAMES } from "utils/locales";
import type { AntdLocaleName } from "utils/locales";

export interface ExtensionLocaleValue {
    downloadImage: string;
    s2Export: {
        copyOriginalText: string;
        copyFormatText: string;
        downloadOriginalText: string;
        downloadFormatText: string;
    };
}

type ExtensionLocaleCode<T extends string = AntdLocaleName> = T extends `${infer Language}_${infer Region}`
    ? `${Lowercase<Language>}-${Lowercase<Region>}`
    : Lowercase<T>;
type ExtensionLanguage<T extends string = AntdLocaleName> = T extends `${infer Language}_${string}`
    ? Lowercase<Language>
    : Lowercase<T>;

const locale = (
    downloadImage: string,
    copyOriginalText: string,
    copyFormatText: string,
    downloadOriginalText: string,
    downloadFormatText: string
): ExtensionLocaleValue => ({
    downloadImage,
    s2Export: { copyOriginalText, copyFormatText, downloadOriginalText, downloadFormatText },
});

const languageLocales = {
    ar: locale(
        "تنزيل الصورة",
        "نسخ البيانات الأصلية",
        "نسخ البيانات المنسقة",
        "تنزيل البيانات الأصلية",
        "تنزيل البيانات المنسقة"
    ),
    az: locale(
        "Şəkli endir",
        "Orijinal məlumatları kopyala",
        "Formatlanmış məlumatları kopyala",
        "Orijinal məlumatları endir",
        "Formatlanmış məlumatları endir"
    ),
    bg: locale(
        "Изтегляне на изображение",
        "Копиране на оригиналните данни",
        "Копиране на форматираните данни",
        "Изтегляне на оригиналните данни",
        "Изтегляне на форматираните данни"
    ),
    bn: locale(
        "ছবি ডাউনলোড করুন",
        "মূল ডেটা কপি করুন",
        "ফরম্যাট করা ডেটা কপি করুন",
        "মূল ডেটা ডাউনলোড করুন",
        "ফরম্যাট করা ডেটা ডাউনলোড করুন"
    ),
    by: locale(
        "Спампаваць выяву",
        "Скапіяваць зыходныя даныя",
        "Скапіяваць фарматаваныя даныя",
        "Спампаваць зыходныя даныя",
        "Спампаваць фарматаваныя даныя"
    ),
    ca: locale(
        "Baixa la imatge",
        "Copia les dades originals",
        "Copia les dades formatades",
        "Baixa les dades originals",
        "Baixa les dades formatades"
    ),
    cs: locale(
        "Stáhnout obrázek",
        "Kopírovat původní data",
        "Kopírovat formátovaná data",
        "Stáhnout původní data",
        "Stáhnout formátovaná data"
    ),
    da: locale(
        "Download billede",
        "Kopiér originale data",
        "Kopiér formaterede data",
        "Download originale data",
        "Download formaterede data"
    ),
    de: locale(
        "Bild herunterladen",
        "Originaldaten kopieren",
        "Formatierte Daten kopieren",
        "Originaldaten herunterladen",
        "Formatierte Daten herunterladen"
    ),
    el: locale(
        "Λήψη εικόνας",
        "Αντιγραφή αρχικών δεδομένων",
        "Αντιγραφή μορφοποιημένων δεδομένων",
        "Λήψη αρχικών δεδομένων",
        "Λήψη μορφοποιημένων δεδομένων"
    ),
    en: locale(
        "Download image",
        "Copy original data",
        "Copy formatted data",
        "Download original data",
        "Download formatted data"
    ),
    es: locale(
        "Descargar imagen",
        "Copiar datos originales",
        "Copiar datos con formato",
        "Descargar datos originales",
        "Descargar datos con formato"
    ),
    et: locale(
        "Laadi pilt alla",
        "Kopeeri algandmed",
        "Kopeeri vormindatud andmed",
        "Laadi algandmed alla",
        "Laadi vormindatud andmed alla"
    ),
    eu: locale(
        "Deskargatu irudia",
        "Kopiatu jatorrizko datuak",
        "Kopiatu formateatutako datuak",
        "Deskargatu jatorrizko datuak",
        "Deskargatu formateatutako datuak"
    ),
    fa: locale(
        "دانلود تصویر",
        "کپی داده‌های اصلی",
        "کپی داده‌های قالب‌بندی‌شده",
        "دانلود داده‌های اصلی",
        "دانلود داده‌های قالب‌بندی‌شده"
    ),
    fi: locale(
        "Lataa kuva",
        "Kopioi alkuperäiset tiedot",
        "Kopioi muotoillut tiedot",
        "Lataa alkuperäiset tiedot",
        "Lataa muotoillut tiedot"
    ),
    fr: locale(
        "Télécharger l’image",
        "Copier les données d’origine",
        "Copier les données formatées",
        "Télécharger les données d’origine",
        "Télécharger les données formatées"
    ),
    ga: locale(
        "Íoslódáil an íomhá",
        "Cóipeáil na sonraí bunaidh",
        "Cóipeáil na sonraí formáidithe",
        "Íoslódáil na sonraí bunaidh",
        "Íoslódáil na sonraí formáidithe"
    ),
    gl: locale(
        "Descargar imaxe",
        "Copiar os datos orixinais",
        "Copiar os datos formatados",
        "Descargar os datos orixinais",
        "Descargar os datos formatados"
    ),
    he: locale(
        "הורדת תמונה",
        "העתקת נתונים מקוריים",
        "העתקת נתונים מעוצבים",
        "הורדת נתונים מקוריים",
        "הורדת נתונים מעוצבים"
    ),
    hi: locale(
        "छवि डाउनलोड करें",
        "मूल डेटा कॉपी करें",
        "फ़ॉर्मैट किया गया डेटा कॉपी करें",
        "मूल डेटा डाउनलोड करें",
        "फ़ॉर्मैट किया गया डेटा डाउनलोड करें"
    ),
    hr: locale(
        "Preuzmi sliku",
        "Kopiraj izvorne podatke",
        "Kopiraj oblikovane podatke",
        "Preuzmi izvorne podatke",
        "Preuzmi oblikovane podatke"
    ),
    hu: locale(
        "Kép letöltése",
        "Eredeti adatok másolása",
        "Formázott adatok másolása",
        "Eredeti adatok letöltése",
        "Formázott adatok letöltése"
    ),
    hy: locale(
        "Ներբեռնել պատկերը",
        "Պատճենել սկզբնական տվյալները",
        "Պատճենել ձևաչափված տվյալները",
        "Ներբեռնել սկզբնական տվյալները",
        "Ներբեռնել ձևաչափված տվյալները"
    ),
    id: locale("Unduh gambar", "Salin data asli", "Salin data berformat", "Unduh data asli", "Unduh data berformat"),
    is: locale(
        "Sækja mynd",
        "Afrita upprunaleg gögn",
        "Afrita sniðin gögn",
        "Sækja upprunaleg gögn",
        "Sækja sniðin gögn"
    ),
    it: locale(
        "Scarica immagine",
        "Copia dati originali",
        "Copia dati formattati",
        "Scarica dati originali",
        "Scarica dati formattati"
    ),
    ja: locale(
        "画像をダウンロード",
        "元のデータをコピー",
        "書式付きデータをコピー",
        "元のデータをダウンロード",
        "書式付きデータをダウンロード"
    ),
    ka: locale(
        "სურათის ჩამოტვირთვა",
        "საწყისი მონაცემების კოპირება",
        "ფორმატირებული მონაცემების კოპირება",
        "საწყისი მონაცემების ჩამოტვირთვა",
        "ფორმატირებული მონაცემების ჩამოტვირთვა"
    ),
    kk: locale(
        "Суретті жүктеп алу",
        "Бастапқы деректерді көшіру",
        "Пішімделген деректерді көшіру",
        "Бастапқы деректерді жүктеп алу",
        "Пішімделген деректерді жүктеп алу"
    ),
    km: locale(
        "ទាញយករូបភាព",
        "ចម្លងទិន្នន័យដើម",
        "ចម្លងទិន្នន័យដែលបានធ្វើទ្រង់ទ្រាយ",
        "ទាញយកទិន្នន័យដើម",
        "ទាញយកទិន្នន័យដែលបានធ្វើទ្រង់ទ្រាយ"
    ),
    kmr: locale(
        "Wêneyê dakêşin",
        "Daneyên orîjînal kopî bike",
        "Daneyên formatkirî kopî bike",
        "Daneyên orîjînal dakêşin",
        "Daneyên formatkirî dakêşin"
    ),
    ku: locale(
        "وێنە دابگرە",
        "داتای ڕەسەن لەبەر بگرەوە",
        "داتای فۆرماتکراو لەبەر بگرەوە",
        "داتای ڕەسەن دابگرە",
        "داتای فۆرماتکراو دابگرە"
    ),
    kn: locale(
        "ಚಿತ್ರವನ್ನು ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ",
        "ಮೂಲ ಡೇಟಾವನ್ನು ನಕಲಿಸಿ",
        "ಫಾರ್ಮ್ಯಾಟ್ ಮಾಡಿದ ಡೇಟಾವನ್ನು ನಕಲಿಸಿ",
        "ಮೂಲ ಡೇಟಾವನ್ನು ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ",
        "ಫಾರ್ಮ್ಯಾಟ್ ಮಾಡಿದ ಡೇಟಾವನ್ನು ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ"
    ),
    ko: locale(
        "이미지 다운로드",
        "원본 데이터 복사",
        "서식 있는 데이터 복사",
        "원본 데이터 다운로드",
        "서식 있는 데이터 다운로드"
    ),
    lt: locale(
        "Atsisiųsti vaizdą",
        "Kopijuoti pradinius duomenis",
        "Kopijuoti formatuotus duomenis",
        "Atsisiųsti pradinius duomenis",
        "Atsisiųsti formatuotus duomenis"
    ),
    lv: locale(
        "Lejupielādēt attēlu",
        "Kopēt sākotnējos datus",
        "Kopēt formatētos datus",
        "Lejupielādēt sākotnējos datus",
        "Lejupielādēt formatētos datus"
    ),
    mk: locale(
        "Преземи слика",
        "Копирај оригинални податоци",
        "Копирај форматирани податоци",
        "Преземи оригинални податоци",
        "Преземи форматирани податоци"
    ),
    ml: locale(
        "ചിത്രം ഡൗൺലോഡ് ചെയ്യുക",
        "യഥാർത്ഥ ഡാറ്റ പകർത്തുക",
        "ഫോർമാറ്റ് ചെയ്ത ഡാറ്റ പകർത്തുക",
        "യഥാർത്ഥ ഡാറ്റ ഡൗൺലോഡ് ചെയ്യുക",
        "ഫോർമാറ്റ് ചെയ്ത ഡാറ്റ ഡൗൺലോഡ് ചെയ്യുക"
    ),
    mn: locale(
        "Зургийг татах",
        "Эх өгөгдлийг хуулах",
        "Форматласан өгөгдлийг хуулах",
        "Эх өгөгдлийг татах",
        "Форматласан өгөгдлийг татах"
    ),
    mr: locale(
        "प्रतिमा डाउनलोड करा",
        "मूळ डेटा कॉपी करा",
        "स्वरूपित डेटा कॉपी करा",
        "मूळ डेटा डाउनलोड करा",
        "स्वरूपित डेटा डाउनलोड करा"
    ),
    ms: locale(
        "Muat turun imej",
        "Salin data asal",
        "Salin data berformat",
        "Muat turun data asal",
        "Muat turun data berformat"
    ),
    my: locale(
        "ပုံကို ဒေါင်းလုဒ်လုပ်ပါ",
        "မူရင်းဒေတာကို ကူးယူပါ",
        "ဖော်မတ်ချထားသော ဒေတာကို ကူးယူပါ",
        "မူရင်းဒေတာကို ဒေါင်းလုဒ်လုပ်ပါ",
        "ဖော်မတ်ချထားသော ဒေတာကို ဒေါင်းလုဒ်လုပ်ပါ"
    ),
    nb: locale(
        "Last ned bilde",
        "Kopier originaldata",
        "Kopier formaterte data",
        "Last ned originaldata",
        "Last ned formaterte data"
    ),
    ne: locale(
        "तस्बिर डाउनलोड गर्नुहोस्",
        "मूल डेटा प्रतिलिपि गर्नुहोस्",
        "ढाँचाबद्ध डेटा प्रतिलिपि गर्नुहोस्",
        "मूल डेटा डाउनलोड गर्नुहोस्",
        "ढाँचाबद्ध डेटा डाउनलोड गर्नुहोस्"
    ),
    nl: locale(
        "Afbeelding downloaden",
        "Oorspronkelijke gegevens kopiëren",
        "Opgemaakte gegevens kopiëren",
        "Oorspronkelijke gegevens downloaden",
        "Opgemaakte gegevens downloaden"
    ),
    pl: locale(
        "Pobierz obraz",
        "Kopiuj dane oryginalne",
        "Kopiuj dane sformatowane",
        "Pobierz dane oryginalne",
        "Pobierz dane sformatowane"
    ),
    pt: locale(
        "Transferir imagem",
        "Copiar dados originais",
        "Copiar dados formatados",
        "Transferir dados originais",
        "Transferir dados formatados"
    ),
    ro: locale(
        "Descarcă imaginea",
        "Copiază datele originale",
        "Copiază datele formatate",
        "Descarcă datele originale",
        "Descarcă datele formatate"
    ),
    ru: locale(
        "Скачать изображение",
        "Копировать исходные данные",
        "Копировать форматированные данные",
        "Скачать исходные данные",
        "Скачать форматированные данные"
    ),
    si: locale(
        "රූපය බාගන්න",
        "මුල් දත්ත පිටපත් කරන්න",
        "හැඩතල ගැන්වූ දත්ත පිටපත් කරන්න",
        "මුල් දත්ත බාගන්න",
        "හැඩතල ගැන්වූ දත්ත බාගන්න"
    ),
    sk: locale(
        "Stiahnuť obrázok",
        "Kopírovať pôvodné údaje",
        "Kopírovať formátované údaje",
        "Stiahnuť pôvodné údaje",
        "Stiahnuť formátované údaje"
    ),
    sl: locale(
        "Prenesi sliko",
        "Kopiraj izvirne podatke",
        "Kopiraj oblikovane podatke",
        "Prenesi izvirne podatke",
        "Prenesi oblikovane podatke"
    ),
    sq: locale(
        "Shkarko imazhin",
        "Kopjo të dhënat origjinale",
        "Kopjo të dhënat e formatuara",
        "Shkarko të dhënat origjinale",
        "Shkarko të dhënat e formatuara"
    ),
    sr: locale(
        "Преузми слику",
        "Копирај оригиналне податке",
        "Копирај форматиране податке",
        "Преузми оригиналне податке",
        "Преузми форматиране податке"
    ),
    sv: locale(
        "Ladda ned bild",
        "Kopiera originaldata",
        "Kopiera formaterade data",
        "Ladda ned originaldata",
        "Ladda ned formaterade data"
    ),
    ta: locale(
        "படத்தைப் பதிவிறக்கவும்",
        "அசல் தரவை நகலெடுக்கவும்",
        "வடிவமைக்கப்பட்ட தரவை நகலெடுக்கவும்",
        "அசல் தரவைப் பதிவிறக்கவும்",
        "வடிவமைக்கப்பட்ட தரவைப் பதிவிறக்கவும்"
    ),
    th: locale(
        "ดาวน์โหลดรูปภาพ",
        "คัดลอกข้อมูลต้นฉบับ",
        "คัดลอกข้อมูลที่จัดรูปแบบ",
        "ดาวน์โหลดข้อมูลต้นฉบับ",
        "ดาวน์โหลดข้อมูลที่จัดรูปแบบ"
    ),
    tk: locale(
        "Suraty ýükläp al",
        "Asyl maglumatlary göçür",
        "Formatlanan maglumatlary göçür",
        "Asyl maglumatlary ýükläp al",
        "Formatlanan maglumatlary ýükläp al"
    ),
    tr: locale(
        "Görseli indir",
        "Orijinal verileri kopyala",
        "Biçimlendirilmiş verileri kopyala",
        "Orijinal verileri indir",
        "Biçimlendirilmiş verileri indir"
    ),
    uk: locale(
        "Завантажити зображення",
        "Копіювати вихідні дані",
        "Копіювати форматовані дані",
        "Завантажити вихідні дані",
        "Завантажити форматовані дані"
    ),
    ur: locale(
        "تصویر ڈاؤن لوڈ کریں",
        "اصل ڈیٹا کاپی کریں",
        "فارمیٹ شدہ ڈیٹا کاپی کریں",
        "اصل ڈیٹا ڈاؤن لوڈ کریں",
        "فارمیٹ شدہ ڈیٹا ڈاؤن لوڈ کریں"
    ),
    uz: locale(
        "Rasmni yuklab olish",
        "Asl maʼlumotlarni nusxalash",
        "Formatlangan maʼlumotlarni nusxalash",
        "Asl maʼlumotlarni yuklab olish",
        "Formatlangan maʼlumotlarni yuklab olish"
    ),
    vi: locale(
        "Tải xuống hình ảnh",
        "Sao chép dữ liệu gốc",
        "Sao chép dữ liệu đã định dạng",
        "Tải xuống dữ liệu gốc",
        "Tải xuống dữ liệu đã định dạng"
    ),
    zh: locale("导出为图片", "复制原始数据", "复制格式化数据", "下载原始数据", "下载格式化数据"),
} satisfies Record<ExtensionLanguage, ExtensionLocaleValue>;

const localeOverrides: Partial<Record<ExtensionLocaleCode, ExtensionLocaleValue>> = {
    "pt-br": locale(
        "Baixar imagem",
        "Copiar dados originais",
        "Copiar dados formatados",
        "Baixar dados originais",
        "Baixar dados formatados"
    ),
    "zh-hk": locale("匯出為圖片", "複製原始資料", "複製格式化資料", "下載原始資料", "下載格式化資料"),
    "zh-tw": locale("匯出為圖片", "複製原始資料", "複製格式化資料", "下載原始資料", "下載格式化資料"),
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
