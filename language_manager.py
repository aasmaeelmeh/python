languages = {
    "ar": {
        "start": "ابدأ",
        "settings": "الإعدادات",
        "camera": "الكاميرا تعمل..."
    },
    "fr": {
        "start": "Démarrer",
        "settings": "Paramètres",
        "camera": "Caméra en cours..."
    },
    "en": {
        "start": "Start",
        "settings": "Settings",
        "camera": "Camera running..."
    },
    "es": {
        "start": "Comenzar",
        "settings": "Configuración",
        "camera": "Cámara activa..."
    }
}
current_lang = "ar"

def set_lang(lang):
    global current_lang
    current_lang = lang

def tr(key):
    return languages[current_lang][key]  