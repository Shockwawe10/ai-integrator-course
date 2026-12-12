"""Build content.json for the web course from exported Claude Docs markdown."""
import json, re, markdown, html
from diagrams import DIAGRAMS, SIM

import os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src') + '/'
def src(name):
    return open(SRC + name, encoding='utf-8').read()

d1, d2, d3, d12 = src('d1.md'), src('d2.md'), src('d3.md'), src('d12.md')

def md(text):
    return markdown.markdown(text, extensions=['tables', 'fenced_code', 'sane_lists'])

def split_h2(doc):
    """Return ordered list of (heading, body) for '## ' sections."""
    parts = re.split(r'^## (.+)$', doc, flags=re.M)
    return [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts), 2)]

def clean_reading(body):
    found = []
    def dia(m):
        cap = m.group(1)
        key = next((k for k in DIAGRAMS if cap.startswith(k)), None)
        if not key:
            return ''
        found.append(DIAGRAMS[key])
        return '\n\nDIAGRAMX%dX\n\n' % (len(found) - 1)
    body = re.sub(r'&#91;embedded content: ([^\n]*?)\\?\]\n', dia, body)
    # "Перевір себе" toggles -> <details>
    lines = body.split('\n')
    out, i = [], 0
    while i < len(lines):
        m = re.match(r'^[*-] (Перевір себе.*)$', lines[i])
        if m:
            summary = m.group(1).rstrip(':')
            j, block = i + 1, []
            while j < len(lines) and (lines[j].startswith('  ') or lines[j].strip() == ''):
                if lines[j].strip() == '' and j + 1 < len(lines) and not lines[j + 1].startswith('  '):
                    break
                block.append(lines[j][2:] if lines[j].startswith('  ') else '')
                j += 1
            inner = md('\n'.join(block))
            out.append('\n<details class="check"><summary>' + html.escape(summary) + '</summary>' + inner + '</details>\n')
            i = j
            continue
        out.append(lines[i])
        i += 1
    res = md('\n'.join(out))
    for n, h in enumerate(found):
        res = res.replace('<p>DIAGRAMX%dX</p>' % n, h)
    assert 'DIAGRAMX' not in res
    return res

def reading(doc, names):
    secs = dict(split_h2(doc))
    res = ''
    for n in names:
        key = next(k for k in secs if k.startswith(n))
        res += '<h2>' + html.escape(key) + '</h2>' + clean_reading(secs[key])
    return res

def parse_quiz(test_md, answers_md):
    qs = []
    for line in test_md.strip().split('\n'):
        m = re.match(r'^\d+\.\s+(.*)$', line.strip())
        if not m:
            continue
        body = m.group(1)
        pieces = re.split(r'\s([абвг])\)\s', ' ' + body)
        q = pieces[0].strip()
        opts = [pieces[k + 1].strip().rstrip(';').rstrip('.').strip() for k in range(1, len(pieces), 2)]
        assert len(opts) == 4, (q, opts)
        qs.append({'q': q, 'o': opts})
    for m in re.finditer(r'(\d+) — ([абвг])(?: \(((?:[^()]|\([^()]*\))*)\))?', answers_md):
        n = int(m.group(1)) - 1
        qs[n]['a'] = 'абвг'.index(m.group(2))
        if m.group(3):
            qs[n]['why'] = m.group(3)
    assert all('a' in q for q in qs), 'missing answers'
    return qs

def strip_md(t):
    return re.sub(r'\*\*|\*', '', t).strip()


def build_section(text, k, n, read_map, practice_title, fix_overview=None):
    lessons = []
    overview_md = practice_md = test_md_all = ''
    for head, body in split_h2(text):
        if head.startswith('Огляд'):
            overview_md = fix_overview(body) if fix_overview else body
        elif head.startswith('Урок'):
            m = re.match(r'Урок (\d+\.\d+) (.+)', head)
            lid, title = m.group(1), m.group(2)
            lead = re.search(r'\*\*Головна думка: (.+?)\*\*', body).group(1)
            goals = re.search(r'\*\*Цілі\.\*\*[^\n]*\n\n((?:- .*\n)+)', body).group(1)
            prac = re.search(r'### Мікропрактика(.*?)\n(.*?)### Тест уроку', body, re.S)
            test = re.search(r'### Тест уроку\n(.*?)\n- Відповіді\n(.*?)\n\*\*Рефлексія:\*\* (.*)', body, re.S)
            pre = re.search(r'\*\*Читання[^\n]*\n\n(.*?)### Мікропрактика', body, re.S)
            pre = re.sub(r'\*\*Візуал[^\n]*\n\n?', '', pre.group(1) if pre else '').strip()
            doc, names = read_map[lid]
            lessons.append({
                'id': lid, 't': title, 'lead': lead, 'goals': md(goals),
                'extra': md(pre) if pre else '', 'read': reading(doc, names),
                'pt': prac.group(1).strip(), 'prac': md(prac.group(2)),
                'refl': strip_md(test.group(3)), 'quiz': parse_quiz(test.group(1), test.group(2)),
            })
        elif head.startswith('Практика розділу'):
            practice_md = re.sub(r'- \[ \] ', '- ', body)
        elif head.startswith('Тест розділу'):
            test_md_all = body
    tm = re.search(r'\n(1\. .*?)\n- Відповіді і де повторити\n(.*)', test_md_all, re.S)
    sec = {
        'k': k, 'ready': True, 'n': n, 'over': md(overview_md), 'lessons': lessons,
        'practice': {'t': practice_title, 'html': md(practice_md)},
        'test': {'lead': re.search(r'\*\*Головна думка: (.+?)\*\*', test_md_all).group(1),
                 'quiz': parse_quiz(tm.group(1), tm.group(2)), 'pass': 70},
    }
    print('section', k, len(lessons), 'lessons;', sum(len(l['quiz']) for l in lessons), 'lesson q;', len(sec['test']['quiz']), 'section q')
    for l in lessons:
        print(' ', l['id'], ''.join('абвг'[q['a']] for q in l['quiz']), len(l['read']))
    return sec

def fix1(body):
    body = re.sub(r'Розділ — пілотний у Doc\. Читання — домени Doc і Doc; уроки їх не переписують, а додають цілі, практику й перевірку\.',
                  'Читання для кожного уроку взято з бази знань курсу (домени D1 і D2), уроки додають цілі, практику й перевірку.', body)
    return body.replace('1/3 ', '')

SECTIONS = [
    build_section(src('s1.md'), '1', 'Як працюють LLM і як обрати модель', {
        '1.1': (d1, ['Огляд', '1.1']), '1.2': (d1, ['1.2']), '1.3': (d1, ['1.3']), '1.4': (d1, ['1.4']),
        '1.5': (d1, ['1.5']), '1.6': (d1, ['1.6']), '1.7': (d1, ['1.7']),
        '1.8': (d2, ['2.1']), '1.9': (d2, ['2.2']), '1.10': (d2, ['2.3', '2.4', '2.7']),
    }, 'Порівняльна картка моделей', fix1),
    build_section(src('s2.md'), '2', 'AI-кодинг з Claude Code', {
        '2.1': (d12, ['Огляд', '12.1']), '2.2': (d12, ['12.3']), '2.3': (d12, ['12.6']),
        '2.4': (d12, ['12.2', '12.5']), '2.5': (d12, ['12.4']),
    }, 'Мій перший інструмент'),
    build_section(src('s3.md'), '3', 'Промпти і контекст', {
        '3.1': (d3, ['Огляд', '3.1']), '3.2': (d3, ['3.2']), '3.3': (d3, ['3.3']),
        '3.4': (d3, ['3.4']), '3.5': (d3, ['3.5', '3.6']), '3.6': (d3, ['3.7']),
    }, 'Класифікатор звернень'),
]

json.dump({'built': '2026-12-12', 'sim': SIM, 'sections': SECTIONS},
          open(os.path.join(HERE, '..', 'content.json'), 'w', encoding='utf-8'), ensure_ascii=False)
