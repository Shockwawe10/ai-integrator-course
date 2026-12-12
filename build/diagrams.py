"""HTML diagrams for the web course. Keys match the caption start of D1/D2 widget placeholders."""
import json

def flow(cls, steps):
    return '<ol class="' + cls + '">' + ''.join(
        '<li' + (' class="hl"' if s.get('hl') else '') + '><b>' + s['n'] + '</b>' + ''.join('<span>' + x + '</span>' for x in s['d']) + '</li>' for s in steps) + '</ol>'

GEN = (
    '<figure class="dia"><figcaption><b>Модель щоразу передбачає лише один наступний токен</b>'
    '<span>Цикл повторюється для кожного токена відповіді, тому довга відповідь дорожча й повільніша.</span></figcaption>'
    + flow('flow', [
        {'n': 'Промпт', 'd': ['системний промпт, історія, документи']},
        {'n': 'Токенізатор', 'd': ['текст → номери токенів']},
        {'n': 'Модель', 'd': ['десятки шарів трансформера'], 'hl': 1},
        {'n': 'Розподіл', 'd': ['ймовірність кожного токена словника']},
        {'n': 'Вибір токена', 'd': ['залежить від temperature']},
    ])
    + '<div class="loop"><div><b>Ще не кінець</b><span>додати обраний токен у кінець контексту → знову крок «Модель»</span></div>'
      '<div><b>Стоп</b><span>кінець відповіді або max_tokens → токени назад у текст</span></div></div>'
    + '<div class="sim" data-sim="gen"><div class="simhead"><b>Спробуй сам</b><span>навчальний приклад, ймовірності умовні</span></div>'
      '<p class="simtext" aria-live="polite"></p><div class="cands"></div>'
      '<div class="simctl"><label>temperature <output>0.7</output><input type="range" min="0.2" max="1.6" step="0.1" value="0.7" aria-label="temperature"></label>'
      '<button type="button" class="btn sm" data-act="step">Обрати токен</button><button type="button" class="btn ghost sm" data-act="reset">Спочатку</button></div></div>'
    '</figure>')

SIM = {'gen': {
    'prompt': 'Інвертор перетворює постійний струм на',
    'steps': [
        [['змінний', 78], ['електричний', 9], ['напругу', 5], ['енергію', 4], ['світло', 4]],
        [['струм', 92], ['напругу', 4], ['сигнал', 2], ['потік', 1], ['режим', 1]],
        [['.', 55], [' для', 25], [',', 12], [' мережі', 5], [' 220', 3]],
        [['[кінець]', 85], [' Це', 10], [' Так', 3], [' Він', 1], [' А', 1]],
    ]}}

TRAIN = (
    '<figure class="dia"><figcaption><b>Знання з’являються на першому етапі, поведінка асистента — на наступних</b>'
    '<span>Спрощена схема навчання сучасного LLM-асистента.</span></figcaption>'
    + flow('flow f4', [
        {'n': 'Претрейн', 'd': ['тексти й код', 'мета: наступний токен', '→ базова модель'], 'hl': 1},
        {'n': 'Інструкції (SFT)', 'd': ['приклади діалогів', 'вчиться виконувати прохання']},
        {'n': 'Вирівнювання', 'd': ['RLHF і принципи', 'корисність і безпека']},
        {'n': 'Міркування (RL)', 'd': ['задачі з перевіркою: код, математика', '→ reasoning-моделі']},
    ])
    + '<p class="res">Результат: асистент зі знаннями на дату зрізу. Нові факти йому дають через контекст, RAG або інструменти, а не навчанням.</p></figure>')

# positions in % of the map box: x, y
EMB_PTS = [
    ('w1', 8, 14, 'Батарея — 10 років або 6000 циклів', 'near'),
    ('w2', 16, 38, 'Панелі — 25 років на потужність', 'near'),
    ('p1', 60, 12, '«Дім 10» — 329 000 грн', ''),
    ('p2', 56, 34, 'Додаткова батарея — 62 000 грн', ''),
    ('h1', 56, 82, 'Підтримка: пн–пт 9:00–19:00', ''),
]
EMB_Q = (6, 66)

def emb():
    lines = ''.join('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (EMB_Q[0], EMB_Q[1], x, y) for _, x, y, _, n in EMB_PTS if n)
    pts = ''.join('<span class="pt%s" style="left:%d%%;top:%d%%;max-width:%d%%"><i></i><em>%s</em></span>' % (' near' if n else '', x, y, min(40, 97 - x), t) for _, x, y, t, n in EMB_PTS)
    return ('<figure class="dia"><figcaption><b>Близькі за змістом тексти мають близькі вектори</b>'
            '<span>Умовна ілюстрація у 2D: справжні вектори мають сотні чи тисячі вимірів.</span></figcaption>'
            '<div class="emap"><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">' + lines + '</svg>'
            + pts + '<span class="pt qry" style="left:%d%%;top:%d%%;max-width:40%%"><i></i><em>Запит: «яка гарантія на акумулятор?»</em></span></div>' % EMB_Q
            + '<p class="note">Пунктир веде до двох найближчих фрагментів — саме їх пошук передасть моделі, хоча слова «акумулятор» у них немає.</p></figure>')

# cost per 1000 requests: 4000 input (3000 of them cacheable), 500 output. Prices $/1M, checked 11 Dec 2026.
PRICES = [('Fable 5.2', 8, 40, 0.20), ('Opus 5.5', 4, 20, 0.20), ('Sonnet 5.5', 2, 10, 0.10), ('Haiku 5.5', 0.10, 0.50, 0.01)]

def cost():
    rows = []
    for n, i, o, r in PRICES:
        std = (4000 * i + 500 * o) / 1e6 * 1000
        cac = (3000 * r + 1000 * i + 500 * o) / 1e6 * 1000
        rows.append((n, std, cac))
    hi = max(r[1] for r in rows)
    money = lambda v: '$' + (('%.2f' % v) if v < 1 else ('%.1f' % v))
    body = ''.join(
        '<div class="crow"><span class="cn">%s</span><div class="cb"><i class="s" style="width:calc((100%% - 8.5em) * %.4f)"></i><em>%s</em></div>'
        '<div class="cb"><i class="c" style="width:calc((100%% - 8.5em) * %.4f)"></i><em>%s · −%d%%</em></div></div>'
        % (n, max(s / hi, 0.006), money(s), max(c / hi, 0.006), money(c), round((1 - c / s) * 100)) for n, s, c in rows)
    lo = min(r[1] for r in rows)
    return ('<figure class="dia"><figcaption><b>Ціна 1000 однакових запитів: від %s до %s, різниця у %d разів</b>'
            '<span>4000 токенів входу і 500 виходу на запит; з кешем 3000 вхідних токенів читаються з кешу. Ціни Anthropic на 11 грудня 2026, запис у кеш не враховано. Batch API знімає ще 50%%.</span></figcaption>'
            '<div class="clegend"><span><i class="s"></i>без кешу</span><span><i class="c"></i>з кешем</span></div>%s</figure>'
            % (money(lo), money(hi), round(hi / lo), body))

CC = (
    '<figure class="dia"><figcaption><b>Claude закінчує, коли перевірка пройшла</b>'
    '<span>Агент сам читає проєкт, діє і перевіряє себе. Якщо перевірки немає, тестом стаєш ти.</span></figcaption>'
    + flow('flow f4', [
        {'n': 'Твій запит', 'd': ['задача і критерій готовності']},
        {'n': 'Читає код', 'd': ['репозиторій, CLAUDE.md']},
        {'n': 'Діє', 'd': ['редагує файли, запускає команди']},
        {'n': 'Перевіряє', 'd': ['тести, збірка, скриншот'], 'hl': 1},
    ])
    + '<div class="loop"><div><b>Не пройшла</b><span>виправляє і знову діє — без твоєї участі</span></div>'
      '<div><b>Пройшла</b><span>ти дивишся diff і докази, тоді — коміт або pull request</span></div></div></figure>')

CTX = (
    '<figure class="dia"><figcaption><b>Що лежить у вікні контексту</b>'
    '<span>Модель читає все це щоразу з нуля. Угорі — те, що ти пишеш один раз; унизу — те, що змінюється на кожному кроці.</span></figcaption>'
    '<ol class="stack">'
    '<li><b>Системний промпт</b><em>сталий · кешується</em><span>роль, правила, формат, межі</span></li>'
    '<li><b>Описи інструментів</b><em>сталий · кешується</em><span>які дії доступні агенту</span></li>'
    '<li><b>Документи і знання</b><em>змінюється між задачами</em><span>договір, фрагменти з бази знань</span></li>'
    '<li><b>Історія діалогу</b><em>росте з кожним кроком</em><span>попередні повідомлення user і assistant</span></li>'
    '<li class="hl"><b>Поточний запит і результати інструментів</b><em>новий щоразу</em><span>питання клієнта, відповідь API</span></li>'
    '</ol><p class="note">Порядок «стабільне вгорі, змінне внизу» дає і кращу якість, і дешевший кеш.</p></figure>')

LOOP = (
    '<figure class="dia"><figcaption><b>Цикл покращення промпту</b>'
    '<span>Одна зміна за коло і повний прогін того самого набору: видно і виграш, і те, що зламалося.</span></figcaption>'
    + flow('flow f4', [
        {'n': '1. Критерії числом', 'd': ['«≥ 95% правильних»']},
        {'n': '2. Eval-набір', 'd': ['30–100 входів з еталоном']},
        {'n': '3. Перша версія', 'd': ['проста; це базова лінія']},
        {'n': '4. Прогін і оцінка', 'd': ['усі приклади, той самий набір'], 'hl': 1},
    ])
    + flow('flow f3', [
        {'n': '5. Аналіз провалів', 'd': ['прочитати й згрупувати причини']},
        {'n': '6. Одна зміна', 'd': ['під найбільшу групу провалів']},
        {'n': '7. Реліз', 'd': ['лише коли умова нижче виконана'], 'hl': 1},
    ])
    + '<div class="loop"><div><b>Поріг не пройдено або щось зламалося</b><span>крок 5 → 6 → знову крок 4</span></div>'
      '<div><b>Поріг пройдено, жоден успішний приклад не зламався</b><span>реліз версії з номером і записом у журналі</span></div></div></figure>')

DIAGRAMS = {
    'склад вікна контексту': CTX,
    'цикл покращення промпту': LOOP,
    'робочий цикл Claude Code': CC,
    'генерація відповіді': GEN,
    'етапи навчання LLM': TRAIN,
    'умовна карта embeddings': emb(),
    'Розрахунок за цінами Anthropic': cost(),
}
