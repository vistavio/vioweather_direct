# Draws the share preview cards (og_<lang>.jpg, repo root) and WhatsApp-style
# mockups (_onizleme/, not committed) from the app's own logo and weather art.
# Run from the repo root: python tools/build_cards.py
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from langs import LANGS

APP = "D:/Weather/assets/icons/"
ART = APP + "hava durumu ikonları/day/"
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs("_onizleme", exist_ok=True)

# The card's call to action. No store named: it fits every phone, and there is
# no App Store page yet (the page itself says "coming soon" to iPhones).
BTN = {
    "tr": "Ücretsiz indir", "en": "Download free", "de": "Kostenlos laden",
    "fr": "Télécharger gratuitement", "zh": "免费下载", "es": "Descargar gratis",
    "it": "Scarica gratis", "ru": "Скачать бесплатно", "ja": "無料でダウンロード",
    "ko": "무료 다운로드", "pl": "Pobierz za darmo",
}
# WhatsApp mockup only: a friend's message.
MSG = {"tr": ("Bu uygulamayı dene, çok iyi!", "Ayşe"), "en": ("Try this app, it's great!", "Emma")}

CJK = {"zh": "msyhbd.ttc", "ja": "YuGothB.ttc", "ko": "malgunbd.ttf"}


def font(lang, size, weight):
    if lang in CJK:
        return ImageFont.truetype("C:/Windows/Fonts/" + CJK[lang], size)
    f = ImageFont.truetype(os.path.join(HERE, "fonts", "Nunito-VF.ttf"), size)
    f.set_variation_by_axes([weight])
    return f


def wrap(text, f, maxw):
    if f.getlength(text) <= maxw:
        return [text]
    words = text.split(" ")
    if len(words) == 1:  # CJK: break at the comma nearest the middle
        cuts = [i + 1 for i, ch in enumerate(text) if ch in "、，,"]
        best = min(cuts or [len(text) // 2], key=lambda i: abs(f.getlength(text[:i]) - f.getlength(text[i:])))
        return [text[:best], text[best:]]
    for i in range(len(words) - 1, 0, -1):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        if a.endswith(",") and f.getlength(a) <= maxw and f.getlength(b) <= maxw:
            return [a, b]
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        m = max(f.getlength(a), f.getlength(b))
        if best is None or m < best[0]:
            best = (m, [a, b])
    return best[1]


def greedy(text, f, maxw):
    sep = "" if " " not in text else " "
    parts = text.split(" ") if sep else [p + "、" for p in text.split("、")[:-1]] + [text.split("、")[-1]]
    lines = [""]
    for w in parts:
        t = lines[-1] + (sep if lines[-1] else "") + w
        if f.getlength(t) > maxw and lines[-1]:
            lines.append(w)
        else:
            lines[-1] = t
    return lines


def layout(lang, text, maxw=600):
    """Two lines broken at a comma when they fit at a good size, else up to three."""
    for size in (52, 50, 48):
        f = font(lang, size, 900)
        lines = wrap(text, f, maxw)
        if len(lines) <= 2 and all(f.getlength(l) <= maxw for l in lines) and (len(lines) == 1 or lines[0].endswith((",", "、"))):
            return size, lines
    for size in range(48, 30, -2):
        f = font(lang, size, 900)
        lines = greedy(text, f, maxw)
        if len(lines) <= 3 and all(f.getlength(l) <= maxw for l in lines):
            return size, lines
    return size, lines


def gradient(size, top, bottom, diagonal=False):
    w, h = size
    g = Image.new("RGB", size)
    px = g.load()
    for y in range(h):
        for x in range(w) if diagonal else [0]:
            t = ((x / w + y / h) / 2) if diagonal else y / h
            c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
            if diagonal:
                px[x, y] = c
            else:
                ImageDraw.Draw(g).line([(0, y), (w, y)], fill=c)
                break
    return g


def art(name, h):
    im = Image.open(ART + name + ".webp").convert("RGBA")
    im = im.crop(im.split()[3].getbbox())
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)


logo = Image.open(APP + "topbar.png").convert("RGBA")
logo = logo.crop(logo.split()[3].point(lambda a: 255 if a > 24 else 0).getbbox())
logo = logo.resize((560, int(logo.height * 560 / logo.width)), Image.LANCZOS)

W, H = 1200, 630
# The night sky panel, as on the app's home card.
PX, PY, PW, PH = 700, 56, 448, 518
panel = gradient((PW, PH), (0x14, 0x21, 0x3A), (0x2B, 0x41, 0x70), diagonal=True).convert("RGBA")
pm = Image.new("L", (PW, PH), 0)
ImageDraw.Draw(pm).rounded_rectangle((0, 0, PW - 1, PH - 1), 40, fill=255)
big = art("Partly cloudy", 250)
panel.alpha_composite(big, ((PW - big.width) // 2, 52))
small = ["Rain moderate", "Thunderstorm slightmoderate", "Snow fall moderate", "Clear sky"]
tile, gap = 88, 14
x0 = (PW - (4 * tile + 3 * gap)) // 2
tiles = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
pd = ImageDraw.Draw(tiles)
for i in range(len(small)):
    tx, ty = x0 + i * (tile + gap), 360
    pd.rounded_rectangle((tx, ty, tx + tile, ty + tile + 18), 22, fill=(255, 255, 255, 30), outline=(255, 255, 255, 56), width=2)
panel.alpha_composite(tiles)
for i, n in enumerate(small):
    tx, ty = x0 + i * (tile + gap), 360
    a = art(n, 62)
    if a.width > tile - 12:
        a = a.resize((tile - 12, int(a.height * (tile - 12) / a.width)), Image.LANCZOS)
    panel.alpha_composite(a, (tx + (tile - a.width) // 2, ty + 22 + (62 - a.height) // 2))
panel.putalpha(pm)

shadow = Image.new("RGBA", (PW + 80, PH + 80), (0, 0, 0, 0))
ImageDraw.Draw(shadow).rounded_rectangle((40, 50, PW + 40, PH + 40), 40, fill=(27, 43, 72, 70))
shadow = shadow.filter(ImageFilter.GaussianBlur(18))

for lg, (_, tag, desc) in LANGS.items():
    bg = gradient((W, H), (0xF5, 0xF9, 0xFD), (0xE3, 0xEF, 0xFB)).convert("RGBA")
    bg.alpha_composite(shadow, (PX - 40, PY - 40))
    bg.alpha_composite(panel, (PX, PY))
    bg.alpha_composite(logo, (44, 60))
    dr = ImageDraw.Draw(bg)
    size, lines = layout(lg, tag)
    f = font(lg, size, 900)
    y = 300
    for l in lines:
        dr.text((62, y), l, font=f, fill="#1B2B48")
        y += int(size * 1.28)
    fb = font(lg, 30, 800)
    bw = int(fb.getlength(BTN[lg])) + 64
    by = max(y + 34, 470)
    dr.rounded_rectangle((62, by, 62 + bw, by + 66), 33, fill="#1F6FB5")
    dr.text((62 + 32, by + 33), BTN[lg], font=fb, fill="white", anchor="lm")
    bg.convert("RGB").save(f"og_{lg}.jpg", quality=86, optimize=True)

    # WhatsApp-like mockup of the shared link.
    msg, who = MSG.get(lg, MSG["en"])
    seg = lambda n, sz: ImageFont.truetype("C:/Windows/Fonts/" + n, sz)
    tf = lambda sz, bold=False: (ImageFont.truetype("C:/Windows/Fonts/" + CJK[lg], sz) if lg in CJK else seg("segoeuib.ttf" if bold else "segoeui.ttf", sz))
    M = Image.new("RGB", (760, 900), "#E5DDD5")
    md = ImageDraw.Draw(M)
    md.rectangle((0, 0, 760, 90), fill="#075E54")
    md.text((30, 26), who, font=seg("segoeuib.ttf", 34), fill="white")
    bx, by2, bw2 = 150, 140, 580
    card = bg.convert("RGB").resize((bw2 - 20, int((bw2 - 20) * 630 / 1200)), Image.LANCZOS)
    bh = card.height + 330
    md.rounded_rectangle((bx, by2, bx + bw2, by2 + bh), 22, fill="#DCF8C6")
    md.rounded_rectangle((bx + 10, by2 + 10, bx + bw2 - 10, by2 + 10 + card.height + 150), 14, fill="#CFE9BA")
    M.paste(card, (bx + 10, by2 + 10))
    yy = by2 + 20 + card.height
    md.text((bx + 26, yy), "VioWeather", font=seg("segoeuib.ttf", 28), fill="#111")
    fd = tf(23)
    ln = [""]
    for ch in (desc.split(" ") if lg not in CJK else list(desc)):
        t = (ln[-1] + (" " if lg not in CJK and ln[-1] else "") + ch)
        if md.textlength(t, font=fd) > bw2 - 60:
            ln.append(ch)
        else:
            ln[-1] = t
    for i, l in enumerate(ln[:2]):
        md.text((bx + 26, yy + 40 + i * 30), l + ("…" if i == 1 and len(ln) > 2 else ""), font=fd, fill="#444")
    md.text((bx + 26, yy + 104), "vistavio.github.io", font=seg("segoeui.ttf", 21), fill="#777")
    y2 = by2 + 10 + card.height + 165
    md.text((bx + 22, y2), msg, font=seg("segoeui.ttf", 25), fill="#111")
    md.text((bx + 22, y2 + 38), f"https://vistavio.github.io/vioweather_direct/{lg}/?c=settings", font=seg("segoeui.ttf", 20), fill="#2a6ebb")
    md.text((bx + bw2 - 75, by2 + bh - 38), "14:32", font=seg("segoeui.ttf", 19), fill="#5a8")
    M.save(f"_onizleme/whatsapp_{lg}.png")
    print("card", lg, os.path.getsize(f"og_{lg}.jpg") // 1024, "KB")

# Side by side: Turkish and English chats; every card in one sheet.
a, b = Image.open("_onizleme/whatsapp_tr.png"), Image.open("_onizleme/whatsapp_en.png")
c = Image.new("RGB", (1540, 900), "white")
c.paste(a, (0, 0))
c.paste(b, (780, 0))
c.save("_onizleme/whatsapp_tr_en.png")
langs = list(LANGS)
cols, tw = 3, 600
th = int(tw * 630 / 1200)
sheet = Image.new("RGB", (cols * (tw + 20) + 20, ((len(langs) + cols - 1) // cols) * (th + 20) + 20), "#C9D3DF")
for i, lg in enumerate(langs):
    im = Image.open(f"og_{lg}.jpg").resize((tw, th), Image.LANCZOS)
    sheet.paste(im, (20 + (i % cols) * (tw + 20), 20 + (i // cols) * (th + 20)))
sheet.save("_onizleme/tum_kartlar.png")
