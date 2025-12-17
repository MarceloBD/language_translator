from typing import List
from ..models import LanguageInfo


SUPPORTED_LANGUAGES: List[LanguageInfo] = [
    # Major World Languages
    LanguageInfo(code="en", name="English", native_name="English"),
    LanguageInfo(code="es", name="Spanish", native_name="Español"),
    LanguageInfo(code="pt", name="Portuguese", native_name="Português"),
    LanguageInfo(code="fr", name="French", native_name="Français"),
    LanguageInfo(code="de", name="German", native_name="Deutsch"),
    LanguageInfo(code="it", name="Italian", native_name="Italiano"),
    LanguageInfo(code="nl", name="Dutch", native_name="Nederlands"),
    LanguageInfo(code="ru", name="Russian", native_name="Русский"),
    LanguageInfo(code="zh", name="Chinese (Simplified)", native_name="简体中文"),
    LanguageInfo(code="zh-TW", name="Chinese (Traditional)", native_name="繁體中文"),
    LanguageInfo(code="ja", name="Japanese", native_name="日本語"),
    LanguageInfo(code="ko", name="Korean", native_name="한국어"),
    LanguageInfo(code="ar", name="Arabic", native_name="العربية"),
    LanguageInfo(code="hi", name="Hindi", native_name="हिन्दी"),
    LanguageInfo(code="bn", name="Bengali", native_name="বাংলা"),
    LanguageInfo(code="pa", name="Punjabi", native_name="ਪੰਜਾਬੀ"),
    LanguageInfo(code="ur", name="Urdu", native_name="اردو"),
    LanguageInfo(code="ta", name="Tamil", native_name="தமிழ்"),
    LanguageInfo(code="te", name="Telugu", native_name="తెలుగు"),
    LanguageInfo(code="mr", name="Marathi", native_name="मराठी"),
    LanguageInfo(code="gu", name="Gujarati", native_name="ગુજરાતી"),
    LanguageInfo(code="kn", name="Kannada", native_name="ಕನ್ನಡ"),
    LanguageInfo(code="ml", name="Malayalam", native_name="മലയാളം"),
    LanguageInfo(code="or", name="Odia", native_name="ଓଡ଼ିଆ"),
    LanguageInfo(code="as", name="Assamese", native_name="অসমীয়া"),
    LanguageInfo(code="ne", name="Nepali", native_name="नेपाली"),
    LanguageInfo(code="si", name="Sinhala", native_name="සිංහල"),
    
    # European Languages
    LanguageInfo(code="tr", name="Turkish", native_name="Türkçe"),
    LanguageInfo(code="pl", name="Polish", native_name="Polski"),
    LanguageInfo(code="uk", name="Ukrainian", native_name="Українська"),
    LanguageInfo(code="ro", name="Romanian", native_name="Română"),
    LanguageInfo(code="hu", name="Hungarian", native_name="Magyar"),
    LanguageInfo(code="cs", name="Czech", native_name="Čeština"),
    LanguageInfo(code="sk", name="Slovak", native_name="Slovenčina"),
    LanguageInfo(code="bg", name="Bulgarian", native_name="Български"),
    LanguageInfo(code="sr", name="Serbian", native_name="Српски"),
    LanguageInfo(code="hr", name="Croatian", native_name="Hrvatski"),
    LanguageInfo(code="bs", name="Bosnian", native_name="Bosanski"),
    LanguageInfo(code="sl", name="Slovenian", native_name="Slovenščina"),
    LanguageInfo(code="mk", name="Macedonian", native_name="Македонски"),
    LanguageInfo(code="sq", name="Albanian", native_name="Shqip"),
    LanguageInfo(code="el", name="Greek", native_name="Ελληνικά"),
    LanguageInfo(code="be", name="Belarusian", native_name="Беларуская"),
    LanguageInfo(code="lt", name="Lithuanian", native_name="Lietuvių"),
    LanguageInfo(code="lv", name="Latvian", native_name="Latviešu"),
    LanguageInfo(code="et", name="Estonian", native_name="Eesti"),
    LanguageInfo(code="ka", name="Georgian", native_name="ქართული"),
    LanguageInfo(code="hy", name="Armenian", native_name="Hayeren"),
    LanguageInfo(code="az", name="Azerbaijani", native_name="Azərbaycan"),
    
    # Scandinavian Languages
    LanguageInfo(code="sv", name="Swedish", native_name="Svenska"),
    LanguageInfo(code="da", name="Danish", native_name="Dansk"),
    LanguageInfo(code="no", name="Norwegian", native_name="Norsk"),
    LanguageInfo(code="fi", name="Finnish", native_name="Suomi"),
    LanguageInfo(code="is", name="Icelandic", native_name="Íslenska"),
    LanguageInfo(code="fo", name="Faroese", native_name="Føroyskt"),
    
    # Celtic Languages
    LanguageInfo(code="ga", name="Irish", native_name="Gaeilge"),
    LanguageInfo(code="cy", name="Welsh", native_name="Cymraeg"),
    LanguageInfo(code="gd", name="Scottish Gaelic", native_name="Gàidhlig"),
    LanguageInfo(code="br", name="Breton", native_name="Brezhoneg"),
    
    # Middle Eastern & Central Asian Languages
    LanguageInfo(code="he", name="Hebrew", native_name="עברית"),
    LanguageInfo(code="fa", name="Persian (Farsi)", native_name="فارسی"),
    LanguageInfo(code="ps", name="Pashto", native_name="پښتو"),
    LanguageInfo(code="ku", name="Kurdish", native_name="Kurdî"),
    LanguageInfo(code="uz", name="Uzbek", native_name="Oʻzbekcha"),
    LanguageInfo(code="kk", name="Kazakh", native_name="Қазақша"),
    LanguageInfo(code="ky", name="Kyrgyz", native_name="Кыргызча"),
    LanguageInfo(code="tg", name="Tajik", native_name="Тоҷикӣ"),
    LanguageInfo(code="tk", name="Turkmen", native_name="Türkmen"),
    LanguageInfo(code="mn", name="Mongolian", native_name="Монгол"),
    
    # Southeast Asian Languages
    LanguageInfo(code="vi", name="Vietnamese", native_name="Tiếng Việt"),
    LanguageInfo(code="th", name="Thai", native_name="ไทย"),
    LanguageInfo(code="id", name="Indonesian", native_name="Bahasa Indonesia"),
    LanguageInfo(code="ms", name="Malay", native_name="Bahasa Melayu"),
    LanguageInfo(code="tl", name="Filipino (Tagalog)", native_name="Tagalog"),
    LanguageInfo(code="my", name="Burmese (Myanmar)", native_name="မြန်မာဘာသာ"),
    LanguageInfo(code="km", name="Khmer (Cambodian)", native_name="ភាសាខ្មែរ"),
    LanguageInfo(code="lo", name="Lao", native_name="ລາວ"),
    LanguageInfo(code="jv", name="Javanese", native_name="Basa Jawa"),
    LanguageInfo(code="su", name="Sundanese", native_name="Basa Sunda"),
    LanguageInfo(code="ceb", name="Cebuano", native_name="Cebuano"),
    
    # East Asian Languages
    LanguageInfo(code="bo", name="Tibetan", native_name="བོད་སྐད"),
    LanguageInfo(code="ug", name="Uyghur", native_name="ئۇيغۇرچە"),
    
    # African Languages
    LanguageInfo(code="sw", name="Swahili", native_name="Kiswahili"),
    LanguageInfo(code="am", name="Amharic", native_name="አማርኛ"),
    LanguageInfo(code="ha", name="Hausa", native_name="Hausa"),
    LanguageInfo(code="yo", name="Yoruba", native_name="Yorùbá"),
    LanguageInfo(code="ig", name="Igbo", native_name="Igbo"),
    LanguageInfo(code="zu", name="Zulu", native_name="isiZulu"),
    LanguageInfo(code="xh", name="Xhosa", native_name="isiXhosa"),
    LanguageInfo(code="af", name="Afrikaans", native_name="Afrikaans"),
    LanguageInfo(code="st", name="Sesotho", native_name="Sesotho"),
    LanguageInfo(code="sn", name="Shona", native_name="chiShona"),
    LanguageInfo(code="rw", name="Kinyarwanda", native_name="Ikinyarwanda"),
    LanguageInfo(code="so", name="Somali", native_name="Soomaali"),
    LanguageInfo(code="mg", name="Malagasy", native_name="Malagasy"),
    LanguageInfo(code="ny", name="Chichewa", native_name="Chichewa"),
    LanguageInfo(code="lg", name="Luganda", native_name="Luganda"),
    LanguageInfo(code="ti", name="Tigrinya", native_name="ትግርኛ"),
    LanguageInfo(code="om", name="Oromo", native_name="Afaan Oromoo"),
    
    # Other European Languages
    LanguageInfo(code="ca", name="Catalan", native_name="Català"),
    LanguageInfo(code="gl", name="Galician", native_name="Galego"),
    LanguageInfo(code="eu", name="Basque", native_name="Euskara"),
    LanguageInfo(code="mt", name="Maltese", native_name="Malti"),
    LanguageInfo(code="lb", name="Luxembourgish", native_name="Lëtzebuergesch"),
    LanguageInfo(code="fy", name="Frisian", native_name="Frysk"),
    
    # Pacific & Oceanian Languages
    LanguageInfo(code="mi", name="Maori", native_name="Te Reo Māori"),
    LanguageInfo(code="haw", name="Hawaiian", native_name="ʻŌlelo Hawaiʻi"),
    LanguageInfo(code="sm", name="Samoan", native_name="Gagana Samoa"),
    LanguageInfo(code="to", name="Tongan", native_name="Lea Faka-Tonga"),
    LanguageInfo(code="fj", name="Fijian", native_name="Vosa Vakaviti"),
    
    # Americas Indigenous Languages
    LanguageInfo(code="qu", name="Quechua", native_name="Runasimi"),
    LanguageInfo(code="ay", name="Aymara", native_name="Aymar aru"),
    LanguageInfo(code="gn", name="Guarani", native_name="Avañeʼẽ"),
    LanguageInfo(code="ht", name="Haitian Creole", native_name="Kreyòl Ayisyen"),
    
    # Constructed & Classical Languages
    LanguageInfo(code="eo", name="Esperanto", native_name="Esperanto"),
    LanguageInfo(code="la", name="Latin", native_name="Latina"),
    
    # Additional Languages
    LanguageInfo(code="yi", name="Yiddish", native_name="ייִדיש"),
    LanguageInfo(code="sd", name="Sindhi", native_name="سنڌي"),
    LanguageInfo(code="sa", name="Sanskrit", native_name="संस्कृतम्"),
]


def get_language_name(code: str) -> str:
    """
    Get the English name of a language by its ISO code.
    
    Args:
        code: ISO 639-1 language code
        
    Returns:
        Language name in English, or the code itself if not found
    """
    for language in SUPPORTED_LANGUAGES:
        if language.code == code:
            return language.name
    return code


def get_language_by_code(code: str) -> LanguageInfo | None:
    """
    Get full language info by its ISO code.
    
    Args:
        code: ISO 639-1 language code
        
    Returns:
        LanguageInfo if found, None otherwise
    """
    for language in SUPPORTED_LANGUAGES:
        if language.code == code:
            return language
    return None


def search_languages(query: str) -> List[LanguageInfo]:
    """
    Search languages by name or native name.
    
    Args:
        query: Search query string
        
    Returns:
        List of matching languages
    """
    query_lower = query.lower()
    return [
        language for language in SUPPORTED_LANGUAGES
        if query_lower in language.name.lower() 
        or query_lower in language.native_name.lower()
        or query_lower in language.code.lower()
    ]
