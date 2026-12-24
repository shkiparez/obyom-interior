# Собирает HTML-страницы: python render/pages.py (из папки сайта)
F='<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geologica:wght@300..600&display=swap">'
ICO="<link rel=\"icon\" href=\"data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 30 30'><path d='M3 9 13 3v14L3 24zM13 3l14 5v14l-14-5z' fill='%231c4a42'/><path d='M13 17 27 22 17 28 3 24z' fill='%23b5583d'/></svg>\">"
# загрузка: первый заход и обновление, но не возврат с внутренних страниц
LOAD=''';try{const n=performance.getEntriesByType("navigation")[0];if((!sessionStorage.seen2||n&&n.type==="reload")&&!location.hash&&!matchMedia("(prefers-reduced-motion:reduce)").matches){document.documentElement.classList.add("load");history.scrollRestoration="manual"}sessionStorage.seen2=1}catch{}'''
def page(f,title,desc,body):
    open(f+'.html','w',encoding='utf-8',newline='\n').write(f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex">
{ICO}
{F}
<link rel="stylesheet" href="css/style.css">
<script>document.documentElement.classList.add("js"){LOAD if f=="index" else ""}</script>
</head>
<body data-page="{f}">
<header></header>
<main>
{body}
</main>
<footer></footer>
<script src="js/studio.js"></script>
<script src="js/room.js"></script>
<script src="js/app.js"></script>
</body>
</html>
''')
CALC='''<section class="sec calc"><div class="box"><div><h2 class="rv">Сколько это стоит</h2><p class="lead rv">Подвиньте ползунок до площади своей квартиры.</p><div class="opt"></div><div class="area"><label for="m2">Площадь <output id="m2o"></output></label><input class="rg" id="m2" type="range" min="20" max="200" step="5" value="60"></div></div><div class="res"><strong></strong><p class="term" aria-live="polite"></p><a class="btn lamp" target="_blank" rel="noopener">Обсудить эту сумму</a></div></div></section>'''
page('index','Дизайн интерьера в Усть-Каменогорске','Дизайн-проекты квартир и домов в Усть-Каменогорске: планировка, 3D-виды, надзор за ремонтом.',f'''<section class="hero"><div class="stage"><div class="glow"></div>
<div class="room" role="img" aria-label="Макет комнаты: из бетонной коробки собирается гостиная"><svg viewBox="0 0 1000 834.0" preserveAspectRatio="none" aria-hidden="true"></svg><canvas></canvas><span class="hint">Листайте вниз ↓</span></div>
<div class="say"><h1><span class="dy">Был бетон,<br><b>стал дом</b></span><span class="ev" aria-hidden="true">А вечером<br>зажжём свет</span></h1></div>
<div class="foot"><p>Проектируем квартиры в Усть‑Каменогорске и ведём ремонт до последней лампы.</p><a class="btn" data-wa="">Обсудить квартиру</a></div>
<div class="when" role="group" aria-label="Состояние комнаты"><button aria-pressed="true">Бетон</button><button aria-pressed="false">Готово</button><button aria-pressed="false">Вечер</button></div>
<div class="pct" aria-hidden="true">0</div></div></section>
<section class="sec pro"><div class="hd"><h2 class="rv">Комнаты,<br>которые мы собрали</h2><button class="switch" aria-label="Переключить день и вечер"><b></b><span>День</span></button></div><div class="show"><div class="pic"></div><div class="info" aria-live="polite"></div></div><div class="pick"></div></section>
<section class="sec ba"><div class="hd"><h2 class="rv">Одна комната, до и после</h2><p class="lead rv">Потяните за ручку. Стены и окно те же, изменилось всё остальное.</p></div><div class="cmp"><picture><source media="(max-width:600px)" srcset="img/after-m.webp"><img src="img/after.webp" alt="Готовая гостиная: зелёная стена, диван, растение" loading="lazy"></picture><picture><source media="(max-width:600px)" srcset="img/before-m.webp"><img class="bf" src="img/before.webp" alt="Та же комната до ремонта: голый бетон" loading="lazy"></picture><i></i><span class="tag l">До</span><span class="tag r">После</span><input type="range" min="3" max="97" value="52" aria-label="Сравнить до и после"></div></section>
<section class="sec pal"><div class="hd"><h2 class="rv">Примерьте цвет</h2><p class="lead rv">Та же гостиная в четырёх палитрах. Нажмите на образец.</p></div><div class="box"><div class="pic"></div><div class="sw"></div></div></section>
<section class="sec steps"><h2 class="rv">Как мы работаем</h2><ol></ol></section>
{CALC}
<section class="sec faq"><h2 class="rv">Частые вопросы</h2><div id="faq"></div></section>''')
page('projects','Проекты | Дизайн интерьера','Гостиная, кухня, спальня, ванная и кабинет: примеры дизайна интерьера.','<section class="sec page"><h1>Проекты</h1><p class="lead">В каждой комнате можно включить вечер и посмотреть, как работает свет.</p></section><div id="cases"></div>')
page('price','Цены | Дизайн интерьера','Цены на планировку, дизайн-проект и надзор за ремонтом.',f'<section class="sec page"><h1>Цены</h1><p class="lead">Платите за площадь. Выберите, какую часть работы отдать нам.</p></section><section class="sec plans"></section>{CALC}')
page('contacts','Контакты | Дизайн интерьера','Телефон, WhatsApp и адрес студии дизайна.','<section class="sec page"><h1>Контакты</h1><p class="lead">Приходите посмотреть образцы или пришлите план квартиры в WhatsApp.</p></section><section class="sec cont"><dl></dl><img src="img/office.webp" alt="Кабинет с библиотекой"></section>')
