"""Build the three language versions of the team site from src/index.html.

    python3 team/tools/build.py

Writes index.html (Italian), en/index.html and ar/index.html inside team/.
The folder is self-contained: to move the site to its own domain, copy it and change BASE_URL.
"""
import html
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from i18n import TR  # noqa: E402

BASE_URL = 'https://asabatini89-del.github.io/EFR/team/'
LANGS = {'it': ('IT', '', 'ltr'), 'en': ('EN', 'en/', 'ltr'), 'ar': ('عربي', 'ar/', 'rtl')}
ATTR_RE = re.compile(r'\b(alt|aria-label|placeholder|content|data-add)="([^"]+)"')
TAG_RE = re.compile(r'(<[^>]+>)')
MODEL_RE = re.compile(r'(?<![A-Za-z0-9])((?:Porsche )?911(?: GT3 R| Cup| Challenge))')
KEEP = {'Enrico Fulgenzi Racing', 'info@enricofulgenzi.com', '911 GT3 R', '911 Cup', '911 Challenge', '(FREE) Porsche 911 Carrera 4S, Karol Miklas', 'CC BY-SA 4.0', 'IT', 'EN'}


def translate(src, lang):
    if lang == 'it':
        return src, set()
    table = {row[0]: row[1 if lang == 'en' else 2] for row in TR}
    used, missing, out, skip = set(), set(), [], False

    def tr(text):
        key = html.unescape(text.strip())
        if key in table:
            used.add(key)
            return table[key]
        if re.search(r'[A-Za-zÀ-ÿ]{3,}', key) and key not in KEEP:
            missing.add(key)
        return None

    def attr(m):
        if m.group(1) == 'content' and not m.group(2).count(' ') > 4 or 'width=device' in m.group(2):
            return m.group(0)
        new = tr(m.group(2))
        return f'{m.group(1)}="{html.escape(new)}"' if new else m.group(0)

    for part in TAG_RE.split(src):
        if part.startswith('<'):
            low = part.lower()
            if low.startswith(('<script', '<style')):
                skip = True
            elif low.startswith(('</script', '</style')):
                skip = False
            out.append(ATTR_RE.sub(attr, part))
        elif skip or not part.strip():
            out.append(part)
        else:
            new = tr(part)
            out.append(part.replace(part.strip(), html.escape(new, quote=False)) if new else part)
    missing |= {f'unused: {k}' for k in table if k not in used}
    return ''.join(out), missing


def build():
    shutil.copyfile(ROOT / 'src/3d/sequenza.js', ROOT / 'assets/sequenza.js')
    src = (ROOT / 'src/index.html').read_text(encoding='utf-8')
    for lang, (_, path, direction) in LANGS.items():
        page, missing = translate(src, lang)
        if lang == 'ar':  # keep model names in left-to-right order inside Arabic text
            page = MODEL_RE.sub('\u2066\\1\u2069', page)
        up = '../' if path else ''
        switch = '<nav class="lang" aria-label="Lingua · Language · اللغة">' + ''.join(
            f'<a href="{up}{p}index.html" lang="{l}" hreflang="{l}"' + (' aria-current="page"' if l == lang else '') + f'>{label}</a>'
            for l, (label, p, _d) in LANGS.items()) + '</nav>'
        links = [f'<link rel="alternate" hreflang="{l}" href="{BASE_URL}{p}">' for l, (_l, p, _d) in LANGS.items()]
        links += [f'<link rel="alternate" hreflang="x-default" href="{BASE_URL}">', f'<link rel="canonical" href="{BASE_URL}{path}">']
        for k, v in {'{{LANG}}': lang, '{{DIR}}': direction, '{{LANGSWITCH}}': switch, '{{HREFLANG}}': '\n'.join(links)}.items():
            page = page.replace(k, v)
        page = page.replace('"assets/', f'"{up}assets/')
        out = ROOT / path / 'index.html'
        out.parent.mkdir(exist_ok=True)
        out.write_text(page, encoding='utf-8')
        print(f'{lang}: {out.relative_to(ROOT)}', *sorted(missing), sep='\n  ')


if __name__ == '__main__':
    build()
