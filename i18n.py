import json, os
from utils.logger import logger

LOCALES = {}
for lang in ["fa", "en"]:
    try:
        with open(f"locales/{lang}.json", "r", encoding="utf-8") as f:
            LOCALES[lang] = json.load(f)
    except Exception as e:
        logger.error(f"Failed to load locale {lang}: {e}")

def t(key, lang="fa", **kwargs):
    text = LOCALES.get(lang, LOCALES.get("fa", {})).get(key, key)
    try:
        return text.format(**kwargs)
    except:
        return text
