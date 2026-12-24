"""Homepage news banner: a slim scrolling band under the header with the week's biggest home sales (from Dubai Land
Department data in valuation/areas/*.json) and the latest Dubai and UAE property headlines (from news/data.json).

Called by scripts/market/render.py (market items, previous headlines) and by scripts/news/news.py (fresh headlines),
so the band is rebuilt at every publish. It writes between <!--HOTNEWS--> and <!--/HOTNEWS--> in index.html.
"""
import datetime as dt
import glob
import html
import json
import os
import re

esc = lambda s: html.escape(str(s), quote=True)
SMALL = {'by', 'of', 'the', 'at', 'and', 'in', 'on'}
KEEP_UP = {'II', 'III', 'IV', 'JVC', 'JLT', 'DIFC', 'MBR', 'UAE', 'DAMAC', 'MAG'}


def nice(name):
    name = ' '.join(str(name).split())
    if not name.isupper():
        return name
    out = []
    for i, w in enumerate(name.split(' ')):
        if w.upper() in KEEP_UP: out.append(w.upper())
        elif i and w.lower() in SMALL: out.append(w.lower())
        else: out.append('-'.join(p[:1].upper() + p[1:].lower() for p in w.split('-')))
    return ' '.join(out)


def money(x):
    return f'AED {x / 1e6:,.1f}m' if x >= 1e6 else f'AED {x:,.0f}'


def market_items():
    """The biggest ready and off-plan home sales in the latest week of DLD data, and the 90-day totals."""
    out = []
    try:
        v = json.load(open('valuation/data.json'))
        label = {a['slug']: a.get('label') or a['name'] for a in v.get('areas', []) if a.get('slug')}
        rows = []
        for f in glob.glob('valuation/areas/*.json'):
            slug = os.path.basename(f)[:-5]
            for r in json.load(open(f)).get('comps', []):
                d, proj, k, beds, sqft, price, st = r
                if d and sqft and price and 100 <= price / sqft <= 30000 and price < 2e9:
                    rows.append((d, proj, k, beds, price, st, label.get(slug, slug)))
        if rows:
            end = max(r[0] for r in rows)
            start = (dt.date.fromisoformat(end) - dt.timedelta(days=6)).isoformat()
            week = [r for r in rows if r[0] >= start]
            wk = f'{dt.date.fromisoformat(end):%-d %b}'
            for status, word in (('r', 'Biggest ready sale'), ('o', 'Biggest off-plan sale')):
                pool = [r for r in week if r[5] == status]
                if not pool: continue
                d, proj, k, beds, price, st, area = max(pool, key=lambda r: r[4])
                kind = 'Villa' if k == 'V' else 'Apartment'
                bed = 'Studio' if str(beds).lower() == 'studio' else (f'{beds}-bed {kind.lower()}' if str(beds).isdigit() else kind)
                name = nice(proj) if proj and 'PLOT' not in str(proj).upper() else ''
                where = name if name and area.lower() in name.lower() else ', '.join(x for x in (name, area) if x)
                out.append({'tag': 'DLD', 'text': f'{word}, week to {wk}: <b>{money(price)}</b> · {esc(bed)} · {esc(where)}', 'url': '/market/'})
    except Exception as e:
        print('banner: sales skipped:', e)
    try:
        m = json.load(open('market/data.json')) if os.path.exists('market/data.json') else json.load(open('market-data/data.json'))
        d = m['dubai']
        out.append({'tag': 'DLD', 'text': f'Dubai, last 90 days: <b>{d["sales_count"]:,} sales</b> worth AED {d["sales_value"] / 1e9:,.1f}bn, {d["offplan_share"]}% off-plan', 'url': '/market/'})
    except Exception as e:
        print('banner: totals skipped:', e)
    return out


def news_items(items, k=6):
    if items is None:
        try:
            items = json.load(open('news/data.json')).get('items', [])
        except Exception:
            items = []
    now = dt.datetime.now(dt.timezone.utc)
    recent = [i for i in items if i.get('title') and i.get('url') and (now - dt.datetime.fromisoformat(i['date'])).days <= 7]
    uae = [i for i in recent if i.get('country') == 'UAE']
    pick = (uae + [i for i in recent if i not in uae])[:k]
    return [{'tag': i.get('source') or 'News', 'text': esc(i['title']), 'url': i['url'], 'ext': True} for i in pick]


def build(items=None):
    if not os.path.exists('index.html'):
        return
    s = open('index.html').read()
    if '<!--HOTNEWS-->' not in s:
        print('banner: no markers on the homepage'); return
    entries = market_items()
    news = news_items(items)
    # alternate: a market fact, then two headlines
    mixed, n = [], list(news)
    for m in entries:
        mixed.append(m); mixed += n[:2]; n = n[2:]
    mixed += n
    if not mixed:
        block = ''
    else:
        def one(e, hidden=False):
            attrs = ' target="_blank" rel="noopener"' if e.get('ext') else ''
            tab = ' tabindex="-1"' if hidden else ''
            return f'<a class="hn-i" href="{esc(e["url"])}"{attrs}{tab}><span class="hn-tag">{esc(e["tag"])}</span><span>{e["text"]}</span></a>'
        track = ''.join(one(e) for e in mixed)
        copy = ''.join(one(e, True) for e in mixed)
        secs = max(30, 7 * len(mixed))
        block = (f'<section class="hotnews" aria-label="Dubai property news"><div class="hn-label"><span class="hn-dot"></span>Today</div>'
                 f'<div class="hn-view"><div class="hn-track" style="animation-duration:{secs}s"><div class="hn-set">{track}</div>'
                 f'<div class="hn-set" aria-hidden="true">{copy}</div></div></div>' + ('<a class="hn-all" href="/news/">All news</a>' if news else '') + '</section>')
    s = re.sub(r'<!--HOTNEWS-->.*?<!--/HOTNEWS-->', lambda _: '<!--HOTNEWS-->' + block + '<!--/HOTNEWS-->', s, flags=re.S)
    open('index.html', 'w').write(s)
    print(f'homepage banner: {len(entries)} market items, {len(news)} headlines')


if __name__ == '__main__':
    build()
