"""Build the three language versions of the site from src/index.html.

    python3 tools/build.py

Writes index.html (Italian), en/index.html and ar/index.html.
Italian text in the source is replaced with the matching entry in tools/i18n.py.
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from i18n import META, TR  # noqa: E402

BASE_URL = 'https://asabatini89-del.github.io/EFR/'
LANGS = {
    'it': {'dir': 'ltr', 'out': 'index.html', 'prefix': ''},
    'en': {'dir': 'ltr', 'out': 'en/index.html', 'prefix': '../'},
    'ar': {'dir': 'rtl', 'out': 'ar/index.html', 'prefix': '../'},
}
LABELS = {'it': 'IT', 'en': 'EN', 'ar': 'عربي'}
PATHS = {'it': '', 'en': 'en/', 'ar': 'ar/'}

ATTR_RE = re.compile(r'\b(alt|aria-label|placeholder|title|content)="([^"]*)"')
TAG_RE = re.compile(r'(<[^>]+>)')


def table(lang):
    if lang == 'it':
        return {}
    i = 1 if lang == 'en' else 2
    return {row[0]: row[i] for row in TR}


def translate(src, lang):
    t = table(lang)
    missing = set()
    out, skip = [], False
    for part in TAG_RE.split(src):
        if part.startswith('<'):
            low = part.lower()
            if low.startswith('<script') or low.startswith('<style'):
                skip = True
            elif low.startswith('</script') or low.startswith('</style'):
                skip = False

            def attr(m):
                val = html.unescape(m.group(2))
                if val.strip() in t:
                    return f'{m.group(1)}="{html.escape(t[val.strip()], quote=True)}"'
                return m.group(0)
            out.append(ATTR_RE.sub(attr, part) if t else part)
            continue
        if skip or not part.strip() or not t:
            out.append(part)
            continue
        key = html.unescape(part.strip())
        if key in t:
            lead = part[:len(part) - len(part.lstrip())]
            trail = part[len(part.rstrip()):]
            out.append(lead + html.escape(t[key], quote=False) + trail)
        else:
            if re.search(r'[A-Za-zÀ-ÿ]{3,}', key):
                missing.add(key)
            out.append(part)
    return ''.join(out), missing


def build():
    src = (ROOT / 'src/index.html').read_text(encoding='utf-8')
    for lang, cfg in LANGS.items():
        page, missing = translate(src, lang)
        if lang == 'ar':
            # keep Latin model names (e.g. "911 GT3 R") in left-to-right order inside Arabic text
            page = re.sub(r'(?<![A-Za-z0-9\u2066])((?:Porsche )?911(?: [A-Z][A-Za-z0-9]*| \(992\)| R)+)', '\u2066\\1\u2069', page)
        m = META[lang]
        here = PATHS[lang]
        switch = '<nav class="lang" aria-label="Lingua · Language · اللغة">' + ''.join(
            f'<a href="{cfg["prefix"]}{PATHS[l]}" lang="{l}" hreflang="{l}"'
            + (' aria-current="page"' if l == lang else '') + f'>{LABELS[l]}</a>'
            for l in LANGS) + '</nav>'
        hreflang = '\n'.join(
            f'<link rel="alternate" hreflang="{l}" href="{BASE_URL}{PATHS[l]}">' for l in LANGS)
        hreflang += f'\n<link rel="alternate" hreflang="x-default" href="{BASE_URL}">'
        hreflang += f'\n<link rel="canonical" href="{BASE_URL}{here}">'
        font_ar = ('<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400..1000&display=swap" rel="stylesheet">'
                   if lang == 'ar' else
                   '<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@700&text=%D8%B9%D8%B1%D8%A8%D9%8A&display=swap" rel="stylesheet">')
        rep = {'{{LANG}}': lang, '{{DIR}}': cfg['dir'], '{{SEP}}': m['sep'], '{{HQ}}': m['hq'],
               '{{DXB}}': m['dxb'], '{{LANGSWITCH}}': switch, '{{HREFLANG}}': hreflang, '{{FONT_AR}}': font_ar}
        for k, v in rep.items():
            page = page.replace(k, v)
        page = re.sub(r'<title>.*?</title>', f'<title>{html.escape(m["title"])}</title>', page, count=1)
        if cfg['prefix']:
            page = page.replace('"assets/', f'"{cfg["prefix"]}assets/').replace("'assets/", f"'{cfg['prefix']}assets/")
        out = ROOT / cfg['out']
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding='utf-8')
        print(f'{lang}: {out.relative_to(ROOT)}')
        for k in sorted(missing):
            print(f'  untranslated: {k}')


if __name__ == '__main__':
    build()
