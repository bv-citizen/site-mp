# Сайт ГО «Майстерня політик»

Статичний сайт [policyworkshop.info](https://www.policyworkshop.info/), перенесений з Wix на GitHub Pages.

## Структура

- `index.html` — головна сторінка (усі розділи)
- `vplyvai/`, `zakhyst-ukrainy/`, `nauka-dlia-oborony/`, `posibnyk/` — окремі сторінки проєктів
- `tools/build-projects.py` — генерує сторінки проєктів з розділів `index.html`
- `tools/extra/<slug>.html` — додаткові блоки, які є лише на сторінці проєкту
- `assets/css/styles.css` — стилі (кольори бренду в `:root`)
- `assets/js/main.js` — мобільне меню
- `assets/img/` — логотипи, фото партнерів і проєктів

## Як редагувати

Тексти лежать прямо в `index.html`. Після змін у розділі проєкту запустіть `python3 tools/build-projects.py`, щоб оновити його окрему сторінку. Після злиття змін у гілку `main` сайт автоматично
публікується через GitHub Actions (`.github/workflows/pages.yml`).

Локальний перегляд: `python3 -m http.server` у корені репозиторію й відкрити http://localhost:8000.

## Власний домен

Коли все буде готово: додати файл `CNAME` з доменом і налаштувати DNS
(Settings → Pages → Custom domain).

Після змін у CSS/JS оновіть параметр `?v=...` у посиланнях на `styles.css` і `main.js` в `index.html`, щоб браузери не брали стару версію з кешу.
