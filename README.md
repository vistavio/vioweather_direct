# VioWeather link

The one link the VioWeather app shares: Android opens Google Play (the `?c=` campaign goes on as the install referrer), iPhone the App Store once it is out (`APP_STORE_URL` in `index.html`), anything else shows the buttons.

Served by GitHub Pages: https://vistavio.github.io/vioweather_direct/

## Preview cards (one per language)

Preview readers (WhatsApp, Telegram, X) do not run JavaScript, so each language has its own static page and card: `/tr/` → `og_tr.jpg`, … `/pl/` → `og_pl.jpg`; the root `/` uses the English card. The app shares the page of its own language.

- `template.html` is the one source. Do not edit the pages by hand: change the template and run `python tools/build_pages.py`.
- `python tools/build_cards.py` draws the cards from the app's logo and weather art (`D:\Weather\assets\icons`) and WhatsApp-style samples into `_onizleme/` (not committed).
- Texts for both live in `tools/langs.py`. New language: add it there and run both scripts.
