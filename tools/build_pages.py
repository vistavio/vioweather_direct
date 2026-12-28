# Builds the share pages from template.html: index.html (root, English card)
# and <lang>/index.html for every language in tools/langs.py. Preview readers
# (WhatsApp, Telegram, X) do not run JavaScript, so each language needs its own
# static page with its own card. Run from the repo root: python tools/build_pages.py
import html, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from langs import LANGS

BASE = "https://vistavio.github.io/vioweather_direct/"
NAME = "VioWeather"


def og(lang, url):
    locale, tag, desc = LANGS[lang]
    img = BASE + "og_" + lang + ".jpg"
    tags = [
        ("property", "og:type", "website"),
        ("property", "og:site_name", NAME),
        ("property", "og:title", NAME),
        ("property", "og:description", desc),
        ("property", "og:url", url),
        ("property", "og:locale", locale),
        ("property", "og:image", img),
        ("property", "og:image:width", "1200"),
        ("property", "og:image:height", "630"),
        ("property", "og:image:alt", NAME + " – " + tag),
        ("name", "description", desc),
        ("name", "twitter:card", "summary_large_image"),
        ("name", "twitter:title", NAME),
        ("name", "twitter:description", desc),
        ("name", "twitter:image", img),
    ]
    return "\n".join('<meta %s="%s" content="%s">' % (k, n, html.escape(v, quote=True)) for k, n, v in tags)


tpl = open("template.html", encoding="utf-8").read()
pages = {"index.html": ("en", BASE)}
for lang in LANGS:
    pages[lang + "/index.html"] = (lang, BASE + lang + "/")
for path, (lang, url) in pages.items():
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    out = tpl.replace("{{LANG}}", lang).replace("{{OG}}", og(lang, url))
    open(path, "w", encoding="utf-8", newline="\n").write(out)
    print("wrote", path)
