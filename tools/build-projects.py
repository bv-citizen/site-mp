"""Генерує окремі сторінки проєктів (vplyvai/, zakhyst-ukrainy/, ...) з розділів index.html.

Запуск з кореня репозиторію:  python3 tools/build-projects.py
Додаткові блоки, яких немає на головній, лежать у tools/extra/<slug>.html.
"""
import re, sys, os
root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(root, 'index.html'), encoding='utf-8').read()

def section(sid):
    m = re.search(r'(    <section class="[^"]*" id="%s">.*?\n    </section>\n)' % sid, src, re.S)
    return m.group(1)

def between(a, b):
    i = src.index(a); j = src.index(b, i) + len(b)
    return src[i:j]

contacts = section('contacts')
footer = between('  <footer class="site-footer">', '</footer>')
fonts = between('  <link rel="preconnect" href="https://fonts.googleapis.com">', 'display=swap" rel="stylesheet">')
ver = re.search(r'styles\.css\?v=([^"]+)', src).group(1)

PROJECTS = [
  dict(slug='vplyvai', sid='vplyvai', name='«Впливай»', short='Освітня програма громадянської дії',
       title='«Впливай»: освітня програма громадянської дії — Майстерня політик',
       desc='Освітня програма громадянської дії «Впливай» — грантова підтримка ініціатив учительства і молоді в закладах освіти та громадах. Майстерня політик за підтримки Razom for Ukraine.'),
  dict(slug='zakhyst-ukrainy', sid='reform', name='Реформа курсу «Захист України»', short='Курс громадянської, оборонної та медичної підготовки',
       title='Реформа курсу «Захист України» — Майстерня політик',
       desc='Разом із МОН трансформуємо шкільний курс «Захист України» на справжній курс громадянської, оборонної та медичної підготовки. Тренінг для тренерів.'),
  dict(slug='nauka-dlia-oborony', sid='science', name='Наука для оборони', short='Центри передового досвіду в університетах',
       title='Наука для оборони — Майстерня політик',
       desc='Разом із МОН створюємо Центри передового досвіду в українських університетах: інновації, фахівці й оборонні технології.'),
  dict(slug='posibnyk', sid='guide', name='Посібник для вчителів', short='Сценарії уроків предмета «Захист України»',
       title='Посібник зі сценаріями уроків «Захист України» — Майстерня політик',
       desc='Посібник для вчителів зі сценаріями уроків предмета «Захист України»: планування, сценарії, вправи, ігри та презентації.'),
]

def up(html):
    html = re.sub(r'(src|href|srcset)="assets/', r'\1="../assets/', html)
    return html

def other_projects(cur):
    items = []
    for p in PROJECTS:
        if p['slug'] == cur: continue
        items.append(f'''          <li><a class="pcard pcard-{p['slug']}" href="../{p['slug']}/">
            <span class="pcard-name">{p['name']}</span>
            <span class="pcard-short">{p['short']}</span>
            <span class="pcard-go" aria-hidden="true">→</span>
          </a></li>''')
    return '''    <section class="section more-projects" aria-labelledby="more-title">
      <div class="container">
        <p class="eyebrow">Інші проєкти</p>
        <h2 class="h2" id="more-title">Що ще ми робимо</h2>
        <ul class="pcards pcards-3">
%s
        </ul>
      </div>
    </section>
''' % '\n'.join(items)

for p in PROJECTS:
    body = section(p['sid'])
    body = re.sub(r'\n\s*<a class="more-link"[^\n]*</a>', '', body)
    # головний заголовок секції стає h1 сторінки
    body = re.sub(r'<h2 class="h1([^"]*)"(.*?)</h2>', r'<h1 class="h1\1"\2</h1>', body, count=1, flags=re.S)
    body = body.replace('id="%s">' % p['sid'], 'id="%s">' % p['sid'], 1)
    if p['slug'] == 'vplyvai':
        # на сторінці проєкту замість наліпки — широкий рядок логотипів партнерів
        body = re.sub(r'\n\s*<img class="vplyvai-badge"[^\n]*', '', body)
        body = body.replace('<ul class="partners partners-light"', '<ul class="partners partners-light vplyvai-partners-m"', 1)
        body = body.replace('<div class="container vplyvai-inner">', '''<div class="container">
        <img class="vplyvai-banner" src="assets/img/vplyvai-partners.webp" alt="Майстерня політик × Razom for Ukraine" width="835" height="142">
      </div>
      <div class="container vplyvai-inner">''', 1)
        # рухомий логотип «Впливаааай»: праворуч від опису й кнопки, на телефоні — над назвою (рух — у main.js)
        logo = open(os.path.join(root, 'tools', 'extra', 'vplyvai-logo.svg'), encoding='utf-8').read().rstrip()
        logo = '\n'.join('            ' + l for l in logo.split('\n'))
        body = re.sub(r'(<a class="btn btn-light btn-lg"[^\n]*</a>)', lambda m: m.group(1) + '\n          <div class="vplyvai-wordmark">\n' + logo + '\n          </div>', body, count=1)
    extra = ''
    extra_path = os.path.join(root, 'tools', 'extra', p['slug'] + '.html')
    if os.path.exists(extra_path):
        extra = open(extra_path, encoding='utf-8').read()
    page = f'''<!doctype html>
<html lang="uk">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{p['title']}</title>
  <meta name="description" content="{p['desc']}">
  <meta property="og:title" content="{p['title']}">
  <meta property="og:description" content="{p['desc']}">
  <meta property="og:type" content="website">
  <meta property="og:image" content="../assets/img/og-image.png">
  <meta name="theme-color" content="#242424">
  <link rel="canonical" href="https://policyworkshop.info/{p['slug']}/">
  <link rel="icon" href="../assets/img/favicon.svg" type="image/svg+xml">
{fonts}
  <link rel="stylesheet" href="../assets/css/styles.css?v={ver}">
</head>
<body class="page-project">
  <a class="skip" href="#main">Перейти до основного контенту</a>

  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="../" aria-label="Майстерня політик — на головну">
        <img src="../assets/img/logo-mp-white.png" alt="" width="88" height="45">
      </a>
      <button class="nav-toggle" aria-expanded="false" aria-controls="nav" aria-label="Меню">
        <span></span><span></span>
      </button>
      <nav id="nav" class="nav">
        <a href="../#about">Про нас</a>
        <a href="../#projects">Проєкти</a>
        <a href="../posibnyk/">Посібник</a>
        <a href="#contacts">Контакти</a>
      </nav>
    </div>
  </header>

  <main id="main">
    <nav class="crumbs" aria-label="Навігація">
      <div class="container">
        <a href="../">Головна</a> <span aria-hidden="true">/</span> <a href="../#projects">Проєкти</a> <span aria-hidden="true">/</span> <span aria-current="page">{p['name']}</span>
      </div>
    </nav>

    <!-- Цей файл згенеровано з index.html скриптом tools/build-projects.py. Правте тексти в index.html і запускайте скрипт. -->
{up(body)}{up(extra)}{other_projects(p['slug'])}
{up(contacts)}  </main>

{up(footer)}

  <script src="../assets/js/main.js?v={ver}" defer></script>
</body>
</html>
'''
    d = os.path.join(root, p['slug']); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page)
    print('wrote', p['slug'])
