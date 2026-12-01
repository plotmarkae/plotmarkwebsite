"""Gulf property news for plotmark.ae/news/.

Every publish (and every few hours on a schedule) this script reads the property feeds of Gulf
publications, keeps real estate stories from the GCC, sorts them by topic and country, and builds
/news/ with the headline, source, date and a short teaser. Every item links to the original article.

Rules: headlines and short teasers only (never full articles); each item names its source and links
out; nothing is invented. If a feed fails, the previous items stay (merged from the live data.json).
"""
import datetime as dt
import email.utils
import html
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'market'))

UA = 'Mozilla/5.0 (compatible; PlotmarkNewsBot/1.0; +https://plotmark.ae/news/)'
KEEP_DAYS = 21
MAX_ITEMS = 90

# (source name, feed url, property_only)  property_only=True: every item is about property.
FEEDS = [
    ('The National', 'https://www.thenationalnews.com/arc/outboundfeeds/rss/category/business/property/?outputType=xml', True),
    ('Khaleej Times', 'https://www.khaleejtimes.com/arc/outboundfeeds/rss/category/business/realty/?outputType=xml', True),
    ('Khaleej Times', 'https://www.khaleejtimes.com/arc/outboundfeeds/rss/?outputType=xml', False),
    ('Arabian Business', 'https://www.arabianbusiness.com/industries/real-estate/feed', True),
    ('Gulf Business', 'https://gulfbusiness.com/section/industry/real-estate/feed/', True),
    ('Gulf Business', 'https://gulfbusiness.com/feed/', False),
    ('Gulf News', 'https://gulfnews.com/api/v1/collections/property.rss', True),
    ('Gulf News', 'https://gulfnews.com/feed', False),
    ('Al Arabiya English', 'https://english.alarabiya.net/business/property/sitemap.xml', True),
    ('Zawya', 'https://www.zawya.com/sitemaps/en/real-estate/news.xml', True),
    ('Arab News', 'https://www.arabnews.com/cat/3/rss.xml', False),
    ('Times of Oman', 'https://timesofoman.com/feed/business-property', True),
    ('Gulf Times', 'https://www.gulf-times.com/rss/business', False),
    ('The Peninsula', 'https://thepeninsulaqatar.com/rss/business', False),
    ('Construction Week', 'https://www.constructionweekonline.com/feed', False),
]
# Google News searches fill gaps (each item still opens the original publisher's article).
GOOGLE = [
    'Dubai real estate', 'Dubai property prices', 'Abu Dhabi real estate', 'UAE property market',
    'Saudi Arabia real estate', 'Riyadh housing', 'Qatar real estate', 'Oman real estate', 'Bahrain real estate',
]
GOOGLE_URL = 'https://news.google.com/rss/search?q={q}+when:7d&hl=en-AE&gl=AE&ceid=AE:en'

PROPERTY = re.compile(r"\b(propert(y|ies)|real estate|realty|housing|homes?|villas?|apartments?|off-plan|off plan|rents?|rental|tenants?|landlords?|"
                      r"mortgages?|land department|DLD|RERA|Ejari|developers?|master ?plan|townhouses?|freehold|"
                      r"Emaar|Aldar|Damac|DAMAC|Nakheel|Sobha|Binghatti|Meraas|Dubai Holding|Ellington|Azizi|Danube|Omniyat|Select Group|Imkan|Modon|"
                      r"ROSHN|Roshn|Dar Global|Dar Al Arkan|Retal|Arada|Bloom|Q Properties|Barwa|Lusail|Diyar|Eagle Hills|Cityscape)\b", re.I)
NOT_PROPERTY = re.compile(r"\b(cricket|football|recipe|horoscope|celebrity|movie|film|weather forecast|gold rate|prayer times?)\b", re.I)

COUNTRIES = [
    ('UAE', r"Dubai|Abu Dhabi|Sharjah|Ajman|Ras Al Khaimah|RAK\b|Fujairah|Umm Al Quwain|UAE|Emirat|Emaar|Aldar|Nakheel|DLD\b|RERA|Ejari"),
    ('Saudi Arabia', r"Saudi|Riyadh|Jeddah|Makkah|Mecca|Madinah|Dammam|Khobar|NEOM|Red Sea Global|Diriyah|ROSHN|Roshn|Qiddiya|KSA"),
    ('Qatar', r"Qatar|Doha|Lusail|Pearl Island|Barwa"),
    ('Oman', r"Oman|Muscat|Salalah|Duqm"),
    ('Bahrain', r"Bahrain|Manama"),
    ('Kuwait', r"Kuwait"),
]
# Publications shown (Gulf newspapers and business titles, plus major international business press).
TRUSTED = ['khaleej times', 'gulf news', 'the national', 'arabian business', 'gulf business', 'zawya', 'gulf today', 'emirates 24',
           'wam', 'emirates news agency', 'construction week', 'meed', 'agbi', 'arab news', 'saudi gazette', 'argaam', 'asharq al-awsat',
           'al arabiya', 'gulf times', 'the peninsula', 'qatar tribune', 'times of oman', 'muscat daily', 'oman observer', 'oman daily observer',
           'gulf daily news', 'daily tribune', 'news of bahrain', 'arab times', 'kuwait times', 'bloomberg', 'reuters', 'financial times',
           'cnbc', 'forbes middle east', 'property finder', 'bayut', 'dubai land department', 'dubai media office', 'esquire middle east',
           'time out dubai', 'what\'s on', 'the national news', 'gulf insider', 'trade arabia', 'tradearabia', 'semafor', 'economy middle east',
           'entrepreneur middle east', 'arabian gulf business insight', 'mubasher', 'al bawaba', 'alkhaleej', 'al khaleej', 'al bayan', 'al ittihad',
           'emarat al youm', 'aleqtisadiah', 'okaz', 'al riyadh', 'sabq', 'al-watan', 'al watan', 'al raya', 'al sharq', 'al rai']


def trusted(src):
    s = (src or '').lower()
    return any(t in s for t in TRUSTED)


GCC_HINT = re.compile(r"\b(GCC|Gulf|Middle East|MENA)\b", re.I)

TOPICS = [
    ('Rents', r"\brents?\b|rental|tenan|landlord|lease|Ejari|eviction"),
    ('Mortgages & rules', r"mortgage|home loan|interest rate|central bank|\blaws?\b|\brules?\b|regulat|decree|visa|\btax|\bfees?\b|RERA|reform|policy|licen[cs]"),
    ('Companies', r"profit|revenue|earnings|\bshares\b|\bIPO\b|\bbonds?\b|sukuk|\bQ[1-4]\b|acquir|\bstake\b|\bfund\b|results"),
    ('Prices & sales', r"\bprices?\b|\bsales\b|\bsold\b|transaction|record|valuation|\bdeals?\b|index"),
    ('Launches & projects', r"launch|unveil|off-plan|off plan|project|tower|master ?plan|handover|construction|groundbreak|community|residences"),
]


def get(url, timeout=25):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/rss+xml, application/xml;q=0.9, */*;q=0.8'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def clean(text, words=None):
    text = html.unescape(re.sub(r'<[^>]+>', ' ', text or ''))
    text = ' '.join(text.split())
    if words:
        w = text.split()
        if len(w) > words:
            text = ' '.join(w[:words]).rstrip(',;:.') + '…'
    return text


def when(s):
    if not s:
        return None
    s = s.strip()
    try:
        d = email.utils.parsedate_to_datetime(s)
    except Exception:
        try:
            d = dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
        except Exception:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d.astimezone(dt.timezone.utc)


def local(tag):
    return tag.rsplit('}', 1)[-1]


def parse(raw):
    """Items from RSS 2.0, Atom or a Google News sitemap: dicts with title, link, date, desc, source."""
    root = ET.fromstring(raw)
    out = []
    name = local(root.tag)
    if name == 'urlset':   # news sitemap
        for u in root:
            d = {local(c.tag): c for c in u.iter()}
            title = d.get('title')
            out.append({'title': title.text if title is not None else '', 'link': (d['loc'].text if 'loc' in d else ''),
                        'date': (d['publication_date'].text if 'publication_date' in d else (d['lastmod'].text if 'lastmod' in d else '')),
                        'desc': (d['keywords'].text if 'keywords' in d and d['keywords'].text else '')})
        return out
    for it in root.iter():
        if local(it.tag) not in ('item', 'entry'):
            continue
        f = {}
        src = None
        for c in it:
            k = local(c.tag)
            if k == 'link' and c.get('href'):
                f.setdefault('link', c.get('href'))
            elif k == 'source':
                src = (c.text or '').strip()
            elif c.text and k not in f:
                f[k] = c.text
        out.append({'title': f.get('title', ''), 'link': f.get('link', ''), 'date': f.get('pubDate') or f.get('published') or f.get('updated') or f.get('date', ''),
                    'desc': f.get('description') or f.get('summary') or '', 'source': src})
    return out


def country_of(text):
    hits = [c for c, rx in COUNTRIES if re.search(rx, text)]
    return hits[0] if hits else ('GCC' if GCC_HINT.search(text) else None)


def topic_of(title, text):
    for name, rx in TOPICS:   # the headline decides first, then the teaser
        if re.search(rx, title, re.I):
            return name
    for name, rx in TOPICS:
        if re.search(rx, text, re.I):
            return name
    return 'Market'


def norm(title):
    return re.sub(r'[^a-z0-9]+', ' ', title.lower()).strip()


def collect():
    now = dt.datetime.now(dt.timezone.utc)
    items, log = [], []
    sources = [(n, u, p, False) for n, u, p in FEEDS] + [(None, GOOGLE_URL.format(q=urllib.request.quote(q)), False, True) for q in GOOGLE]
    import time
    for name, url, prop_only, google in sources:
        if google:
            time.sleep(3)
        try:
            got = parse(get(url))
        except Exception as e:
            log.append(f'  - {name or "Google News"}: failed ({type(e).__name__} {getattr(e, "code", "")}) {url[:90]}')
            continue
        kept = 0
        for x in got:
            title = clean(x['title'])
            link = (x['link'] or '').strip()
            if not title or not link.startswith('http'):
                continue
            src = name
            if google:   # Google titles end with " - Publisher"
                m = re.match(r'^(.*)\s+-\s+([^-]{2,60})$', title)
                if m:
                    title, src = m.group(1).strip(), m.group(2).strip()
                src = x.get('source') or src or 'News'
                src = re.sub(r'\.(com|ae|net|org)$', '', src.strip(), flags=re.I)
                if re.search(r'plotmark', src, re.I) or not trusted(src):
                    continue
            d = when(x['date'])
            if not d or (now - d).days > KEEP_DAYS or d > now + dt.timedelta(hours=6):
                continue
            desc = '' if google else clean(x['desc'], 32)
            text = f'{title} {desc}'
            if NOT_PROPERTY.search(title) or (not prop_only and not PROPERTY.search(text)):
                continue
            country = country_of(text)
            if not country:
                continue   # GCC stories only
            if desc and norm(desc).startswith(norm(title)[:40]):
                desc = ''
            items.append({'title': title, 'url': link, 'source': src, 'date': d.isoformat(), 'teaser': desc,
                          'country': country, 'topic': topic_of(title, text)})
            kept += 1
        log.append(f'  - {name or "Google News"}: {len(got)} items, kept {kept}' + ('' if not google else f' ({url.split("q=")[1].split("+when")[0]})'))
    print('news feeds:\n' + '\n'.join(log))
    return items


def similar(a, b):
    a, b = set(norm(a).split()), set(norm(b).split())
    return bool(a and b) and len(a & b) / len(a | b) >= 0.7


def merge(new, old):
    now = dt.datetime.now(dt.timezone.utc)
    out = []
    # publisher links win over Google redirect links for the same headline; near-identical headlines appear once
    for it in sorted(new + old, key=lambda i: 'news.google.com' in i['url']):
        if (now - dt.datetime.fromisoformat(it['date'])).days > KEEP_DAYS or not trusted(it['source']):
            continue
        if any(similar(it['title'], o['title']) for o in out):
            continue
        out.append(it)
    out.sort(key=lambda i: i['date'], reverse=True)
    return out[:MAX_ITEMS]


def previous():
    try:
        with urllib.request.urlopen(urllib.request.Request('https://plotmark.ae/news/data.json', headers={'User-Agent': UA}), timeout=20) as r:
            return json.load(r).get('items', [])
    except Exception as e:
        print('no previous news:', e)
        return []


# ------------------------------------------------------------------ page
CSS = '''
.nw-hero{padding:clamp(34px,6vw,70px) 0 10px}
.nw-hero .display{font-size:clamp(2.2rem,5vw,3.6rem)}
.nw-bar{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 8px}
.nw-bar button{border:1px solid var(--line);background:rgba(255,255,255,.75);border-radius:999px;padding:8px 14px;font:600 13px Sora,system-ui,sans-serif;color:var(--charcoal);cursor:pointer}
.nw-bar button[aria-pressed=true]{background:var(--charcoal);color:#F7F2EE;border-color:var(--charcoal)}
.nw-bar .sep{width:1px;background:var(--line);margin:0 4px}
.nw-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin:14px 0 10px}
.nw{display:flex;flex-direction:column;gap:8px;padding:20px 22px;border-radius:20px;background:rgba(255,255,255,.82);box-shadow:0 14px 40px rgba(47,42,37,.06);text-decoration:none;color:inherit;transition:transform .2s,box-shadow .2s}
.nw:hover{transform:translateY(-2px);box-shadow:0 18px 46px rgba(47,42,37,.1)}
.nw .meta{display:flex;flex-wrap:wrap;gap:6px 10px;font-size:12px;color:var(--muted);align-items:center}
.nw .tag{font-size:11px;letter-spacing:.08em;text-transform:uppercase;font-weight:700;color:var(--saffron-text)}
.nw h3{font-size:17px;line-height:1.35;letter-spacing:-.01em;margin:0}
.nw p{font-size:14px;line-height:1.55;color:var(--muted);margin:0}
.nw .go{margin-top:auto;font-size:13px;font-weight:600;color:var(--charcoal)}
.nw-day{grid-column:1/-1;font-size:12px;letter-spacing:.14em;text-transform:uppercase;font-weight:700;color:var(--muted);margin:14px 0 -4px}
.nw-note{font-size:13px;color:var(--muted);max-width:48rem;line-height:1.6}
.nw-empty{padding:30px;border-radius:20px;background:rgba(255,255,255,.7)}
.nw[hidden],.nw-day[hidden],.nw-empty[hidden]{display:none}
@media (max-width:760px){.nw-list{grid-template-columns:1fr}.nw{padding:18px}}
'''

JS = r'''
(function(){
  var list=document.getElementById('nw-list'); if(!list) return;
  var cards=[].slice.call(list.querySelectorAll('.nw')), days=[].slice.call(list.querySelectorAll('.nw-day'));
  var f={c:'',t:''};
  function apply(){
    cards.forEach(function(a){a.hidden=!((!f.c||a.dataset.c===f.c)&&(!f.t||a.dataset.t===f.t))});
    days.forEach(function(d){var n=d.nextElementSibling,any=false;while(n&&!n.classList.contains('nw-day')){if(!n.hidden)any=true;n=n.nextElementSibling}d.hidden=!any});
    var none=cards.every(function(a){return a.hidden}); document.getElementById('nw-none').hidden=!none;
  }
  document.querySelectorAll('.nw-bar button').forEach(function(b){b.addEventListener('click',function(){
    var k=b.dataset.k; f[k]=b.dataset.v;
    document.querySelectorAll('.nw-bar button[data-k="'+k+'"]').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});
    apply();
  })});
})();
'''


def build(items):
    import pages
    esc = lambda s: html.escape(str(s or ''), quote=True)
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=4)))
    title = 'Gulf Property News: Dubai, UAE and Saudi Real Estate Headlines | Plotmark'
    desc = 'The latest real estate news from Gulf publications in one place: Dubai, Abu Dhabi, Saudi Arabia and Qatar. Each headline links to the original source.'
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Gulf property news", "url": "https://plotmark.ae/news/",
           "description": desc, "dateModified": now.isoformat(timespec='minutes'), "isPartOf": {"@id": "https://plotmark.ae/#website"},
           "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": it['url'], "name": it['title']} for i, it in enumerate(items[:20])]}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://plotmark.ae/"},
              {"@type": "ListItem", "position": 2, "name": "Gulf property news", "item": "https://plotmark.ae/news/"}]}]
    top, bottom = pages.shell('en', 'news', title, desc, '/news/', ld, extra_css=CSS, og_title='Gulf property news, updated through the day | Plotmark')
    top = top.replace('<a href="/news/">', '<a href="/news/" aria-current="page">', 1)
    countries = [c for c, _ in COUNTRIES if any(i['country'] == c for i in items)] + (['GCC'] if any(i['country'] == 'GCC' for i in items) else [])
    topics = [t for t in [x for x, _ in TOPICS] + ['Market'] if any(i['topic'] == t for i in items)]
    btn = lambda k, v, label, on=False: f'<button type="button" data-k="{k}" data-v="{esc(v)}" aria-pressed="{"true" if on else "false"}">{esc(label)}</button>'
    bar = ('<div class="nw-bar" role="group" aria-label="Filter by country">' + btn('c', '', 'All countries', True) + ''.join(btn('c', c, c) for c in countries) + '</div>'
           '<div class="nw-bar" role="group" aria-label="Filter by topic">' + btn('t', '', 'All topics', True) + ''.join(btn('t', t, t) for t in topics) + '</div>')
    cards, last_day = [], None
    for it in items:
        d = dt.datetime.fromisoformat(it['date']).astimezone(dt.timezone(dt.timedelta(hours=4)))
        day = d.strftime('%A %-d %B')
        if day != last_day:
            cards.append(f'<p class="nw-day">{esc(day)}</p>')
            last_day = day
        teaser = f'<p>{esc(it["teaser"])}</p>' if it.get('teaser') else ''
        cards.append(f'''<a class="nw" href="{esc(it["url"])}" target="_blank" rel="noopener nofollow" data-c="{esc(it["country"])}" data-t="{esc(it["topic"])}">
  <span class="meta"><span class="tag">{esc(it["topic"])}</span><span>{esc(it["country"])}</span><span>· {esc(it["source"])}</span><span>· {d.strftime("%H:%M")}</span></span>
  <h3>{esc(it["title"])}</h3>{teaser}
  <span class="go">Read on {esc(it["source"])} ↗</span>
</a>''')
    body = '\n'.join(cards) if cards else '<p class="nw-empty">Headlines are being collected. Please check back shortly.</p>'
    main = f'''<main id="top">
<div class="wrap crumbs"><a href="/">Home</a> / Gulf property news</div>
<section class="nw-hero" aria-labelledby="nw-title">
  <div class="wrap">
    <h1 class="eyebrow" id="nw-title">Gulf property news</h1>
    <p class="display">Today's real estate headlines<span style="color:var(--saffron)">.</span></p>
    <p class="lead">Dubai, the UAE, Saudi Arabia and the wider Gulf, from the region's newspapers and business titles. Tap a story to read it at the source. Updated {esc(now.strftime("%-d %B %Y, %H:%M"))} Dubai time.</p>
    {bar}
  </div>
</section>
<section class="block" style="padding-top:0" aria-label="Headlines">
  <div class="wrap">
    <div class="nw-list" id="nw-list">
{body}
    </div>
    <p class="nw-empty" id="nw-none" hidden>No headlines for this filter in the last three weeks.</p>
    <p class="nw-note">Headlines and short excerpts belong to the publishers named on each story and link to their websites. Plotmark selects Gulf real estate stories automatically and does not edit them. For registered prices and rents, see <a href="/market/">Dubai market data</a> and this week's <a href="/market-pulse/">Market Pulse</a>.</p>
  </div>
</section>
</main>'''
    os.makedirs('news', exist_ok=True)
    with open('news/index.html', 'w') as f:
        f.write(top + main + '\n<script>' + JS + '</script>' + bottom)
    with open('news/data.json', 'w') as f:
        json.dump({'updated': now.isoformat(timespec='minutes'), 'items': items}, f, ensure_ascii=False)
    print(f'news page: {len(items)} headlines')


def hide_news():
    """No headlines: remove the News page and every link to it, so visitors never see an empty section."""
    import glob, shutil
    shutil.rmtree('news', ignore_errors=True)
    n = 0
    for f in glob.glob('**/*.html', recursive=True):
        if f.startswith(('scripts/', '.git/', '_site/')):
            continue
        s = open(f, encoding='utf-8').read()
        o = s
        s = re.sub(r'\n\s*<a href="/news/"( aria-current="page")?>News</a>', '', s)
        s = s.replace('<li><a href="/news/">Gulf property news</a></li>', '')
        s = s.replace(', or read today\'s <a href="/news/">Gulf property news</a>', '')
        if s != o:
            open(f, 'w', encoding='utf-8').write(s)
            n += 1
    for f, rx in (('sitemap.xml', r'\s*<url>\s*<loc>https://plotmark\.ae/news/</loc>.*?</url>'), ('llms.txt', r'\n- \[Gulf property news\][^\n]*')):
        if os.path.exists(f):
            s = open(f, encoding='utf-8').read()
            open(f, 'w', encoding='utf-8').write(re.sub(rx, '', s, flags=re.S))
    print(f'news: no headlines, News hidden on {n} pages')


def main():
    fresh = []
    try:
        fresh = collect()
    except Exception as e:
        print('news collection failed:', e)
    items = merge(fresh, previous())
    from collections import Counter
    print('by source:', dict(Counter(i['source'] for i in items).most_common(25)))
    print('by country:', dict(Counter(i['country'] for i in items)), '| by topic:', dict(Counter(i['topic'] for i in items)))
    for i in items[:40]:
        print('  ', i['date'][:16], '|', i['country'], '|', i['topic'], '|', i['source'], '|', i['title'][:110])
    if not items:
        hide_news()
        return
    build(items)


if __name__ == '__main__':
    main()
