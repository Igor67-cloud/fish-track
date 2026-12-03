from difflib import SequenceMatcher
from urllib.parse import urlparse

# Настоящие сайты. Слово до точки (sber, avito...) считаем брендом.
REAL_SITES = ["sberbank.ru", "sber.ru", "gosuslugi.ru", "avito.ru", "ozon.ru",
              "wildberries.ru", "yandex.ru", "tbank.ru", "telegram.org"]
BRANDS = [site.split(".")[0] for site in REAL_SITES]

SHORTENERS = ["bit.ly", "clck.ru", "vk.cc", "cutt.ly", "tinyurl.com", "t.co"]
BAD_ZONES = ["xyz", "top", "click", "buzz", "icu", "tk"]
BAD_WORDS = ["login", "verify", "secure", "bonus", "gift", "wallet", "vhod"]

# Русские буквы и цифры, которые выглядят как английские
LOOKALIKES = str.maketrans("аеорсху01", "aeopcxyol")


def analyze(url):
    if "://" not in url:
        url = "https://" + url
    host = urlparse(url).hostname or ""

    # Адрес, где похожие русские буквы заменены на английские
    latin_host = host.translate(LOOKALIKES)
    parts = latin_host.split(".")
    name = parts[-2] if len(parts) >= 2 else latin_host  # sberbank из www.sberbank.ru

    is_real = any(host == s or host.endswith("." + s) for s in REAL_SITES)
    has_brand = any(b in latin_host for b in BRANDS)
    has_typo = any(0.8 <= SequenceMatcher(None, name, b).ratio() < 1 for b in BRANDS)
    has_ru = any("а" <= c <= "я" or c == "ё" for c in host)
    has_en = any("a" <= c <= "z" for c in host)

    found = []  # пары: (баллы, причина)
    if (has_brand or has_typo) and not is_real:
        found.append((60, "Адрес похож на известный сайт, но это не он"))
    if has_ru and has_en:
        found.append((60, "В адресе смешаны русские и английские буквы"))
    if host.replace(".", "").isdigit():
        found.append((45, "Вместо названия сайта указан IP-адрес"))
    if host in SHORTENERS:
        found.append((35, "Сокращённая ссылка скрывает настоящий адрес"))
    if "xn--" in host:
        found.append((30, "В адресе спрятаны необычные символы"))
    if "@" in url:
        found.append((20, "В ссылке есть @, он скрывает настоящий сайт"))
    if not url.startswith("https"):
        found.append((15, "Нет защищённого соединения (HTTPS)"))
    if host.split(".")[-1] in BAD_ZONES:
        found.append((15, "Подозрительная доменная зона"))
    if host.count(".") >= 3:
        found.append((15, "Слишком много поддоменов"))
    if not is_real and any(w in host for w in BAD_WORDS):
        found.append((15, "В адресе есть слова вроде login или bonus"))
    if host.count("-") >= 3:
        found.append((10, "Слишком много дефисов"))
    if len(url) > 75:
        found.append((10, "Слишком длинная ссылка"))

    score = min(100, sum(points for points, reason in found))
    reasons = [reason for points, reason in sorted(found, reverse=True)[:5]]
    if not reasons:
        reasons = ["Явных признаков обмана не найдено"]

    if score >= 60:
        level = "high"
    elif score >= 30:
        level = "medium"
    else:
        level = "low"
    return {"risk_score": score, "level": level, "reasons": reasons}


if __name__ == "__main__":
    print(analyze(input("Ссылка: ")))
