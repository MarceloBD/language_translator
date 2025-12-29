"""Enums for the application."""

from enum import Enum


class SubscriptionTier(str, Enum):
    """Subscription tier options."""
    FREE = "free"
    BASIC = "basic"
    PRO = "pro"


class SubscriptionStatus(str, Enum):
    """Subscription status options."""
    ACTIVE = "active"
    CANCELED = "canceled"
    PAST_DUE = "past_due"
    TRIALING = "trialing"


class TransactionType(str, Enum):
    """Credit transaction types."""
    SUBSCRIPTION_QUOTA = "subscription_quota"
    CREDIT_PURCHASE = "credit_purchase"
    USAGE = "usage"
    REFUND = "refund"
    BONUS = "bonus"


class SupportedLanguage(str, Enum):
    """Supported language codes for translation."""
    # Major World Languages
    EN = "en"  # English
    ES = "es"  # Spanish
    PT = "pt"  # Portuguese
    FR = "fr"  # French
    DE = "de"  # German
    IT = "it"  # Italian
    NL = "nl"  # Dutch
    RU = "ru"  # Russian
    ZH = "zh"  # Chinese (Simplified)
    ZH_TW = "zh-TW"  # Chinese (Traditional)
    JA = "ja"  # Japanese
    KO = "ko"  # Korean
    AR = "ar"  # Arabic
    HI = "hi"  # Hindi
    BN = "bn"  # Bengali
    PA = "pa"  # Punjabi
    UR = "ur"  # Urdu
    TA = "ta"  # Tamil
    TE = "te"  # Telugu
    MR = "mr"  # Marathi
    GU = "gu"  # Gujarati
    KN = "kn"  # Kannada
    ML = "ml"  # Malayalam
    OR = "or"  # Odia
    AS = "as"  # Assamese
    NE = "ne"  # Nepali
    SI = "si"  # Sinhala
    
    # European Languages
    TR = "tr"  # Turkish
    PL = "pl"  # Polish
    UK = "uk"  # Ukrainian
    RO = "ro"  # Romanian
    HU = "hu"  # Hungarian
    CS = "cs"  # Czech
    SK = "sk"  # Slovak
    BG = "bg"  # Bulgarian
    SR = "sr"  # Serbian
    HR = "hr"  # Croatian
    BS = "bs"  # Bosnian
    SL = "sl"  # Slovenian
    MK = "mk"  # Macedonian
    SQ = "sq"  # Albanian
    EL = "el"  # Greek
    BE = "be"  # Belarusian
    LT = "lt"  # Lithuanian
    LV = "lv"  # Latvian
    ET = "et"  # Estonian
    KA = "ka"  # Georgian
    HY = "hy"  # Armenian
    AZ = "az"  # Azerbaijani
    
    # Scandinavian Languages
    SV = "sv"  # Swedish
    DA = "da"  # Danish
    NO = "no"  # Norwegian
    IS = "is"  # Icelandic
    FO = "fo"  # Faroese
    
    # Southeast Asian Languages
    TH = "th"  # Thai
    VI = "vi"  # Vietnamese
    ID = "id"  # Indonesian
    MS = "ms"  # Malay
    TL = "tl"  # Tagalog
    LO = "lo"  # Lao
    MY = "my"  # Burmese
    KM = "km"  # Khmer
    
    # Middle Eastern & African Languages
    FA = "fa"  # Persian
    HE = "he"  # Hebrew
    SW = "sw"  # Swahili
    AM = "am"  # Amharic
    SO = "so"  # Somali
    HA = "ha"  # Hausa
    YO = "yo"  # Yoruba
    IG = "ig"  # Igbo
    ZU = "zu"  # Zulu
    XH = "xh"  # Xhosa
    AF = "af"  # Afrikaans
    
    # Latin American Languages
    CA = "ca"  # Catalan
    GL = "gl"  # Galician
    EU = "eu"  # Basque
    
    # Other Languages
    MT = "mt"  # Maltese
    LB = "lb"  # Luxembourgish
    FY = "fy"  # Frisian
    MI = "mi"  # Maori
    HAW = "haw"  # Hawaiian
    SM = "sm"  # Samoan
    TO = "to"  # Tongan
    FJ = "fj"  # Fijian
    QU = "qu"  # Quechua
    AY = "ay"  # Aymara
    GN = "gn"  # Guarani
    HT = "ht"  # Haitian Creole
    EO = "eo"  # Esperanto
    LA = "la"  # Latin
    YI = "yi"  # Yiddish
    SD = "sd"  # Sindhi
    SA = "sa"  # Sanskrit
