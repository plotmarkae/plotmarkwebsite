"""Weekly dated market article for /insights/, built from market-data/history.json.

Usage:  python3 scripts/news/weekly.py [YYYY-MM-DD] [--read "Plotmark's read paragraph"]
Creates insights/dubai-property-market-week-<date>/index.html, adds it to the Insights hub
(first card, "Market" filter) and to the related-guides row. Facts only come from DLD figures in
history.json; the optional "read" paragraph is the owner-approved commentary.
"""
import datetime as dt
import html
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'market'))
os.chdir(ROOT)
TEMPLATE = 'insights/off-plan-vs-ready-property-dubai/index.html'
esc = lambda s: html.escape(str(s), quote=True)


def label(name):
    try:
        from fetch import label as lb
        return lb(name)
    except Exception:
        return name.title()


def nice_date(d):
    return d.strftime('%-d %B %Y')


def build(date=None, read=None):
    weeks = json.load(open('market-data/history.json'))['weeks']
    w = next((x for x in weeks if x['date'] == date), None) if date else weeks[-1]
    if not w:
        sys.exit(f'no week {date} in history.json')
    i = weeks.index(w)
    prev = weeks[i - 1] if i > 0 else None
    d = w['dubai']
    day = dt.date.fromisoformat(w['date'])
    slug = f'dubai-property-market-week-{w["date"]}'
    path = f'/insights/{slug}/'
    title_h = f'Dubai property market this week: {nice_date(day)}'
    s0, s1 = [dt.date.fromisoformat(x) for x in w['period_sales']]

    def chg(key, unit=''):
        if not prev or not prev['dubai'].get(key) or not d.get(key):
            return ''
        pc = 100 * (d[key] - prev['dubai'][key]) / prev['dubai'][key]
        return f' ({"up" if pc >= 0 else "down"} {abs(pc):.1f}% on the week before)'

    months = [m for m in w.get('months', [])]
    full = [m for m in months if not m.get('partial')]
    last_full = full[-1] if full else None
    part = months[-1] if months and months[-1].get('partial') else None
    mname = lambda m: dt.date.fromisoformat(m['month'] + '-01').strftime('%B')

    areas = w.get('areas') or {}
    most = sorted(areas.items(), key=lambda kv: -kv[1].get('sales', 0))[:5]
    ys = sorted(((a['apt_yield'], n) for n, a in areas.items() if a.get('apt_yield') and a.get('sales', 0) >= 300), reverse=True)[:5]

    bullets = [f'<li><strong>{d["sales_count"]:,} sales</strong> registered in the last 90 days ({s0:%-d %b} to {s1:%-d %b}), worth AED {d["sales_value"] / 1e9:.1f} billion{chg("sales_count")}.</li>',
               f'<li><strong>{d["offplan_share"]}% off-plan:</strong> six in ten sales are homes still being built.</li>' if d['offplan_share'] >= 55 else f'<li><strong>{d["offplan_share"]}% off-plan</strong> share of sales.</li>',
               f'<li><strong>AED {d["median_psf_units"]:,} per sq ft</strong> median apartment price; <strong>AED {d["median_rent_flats"]:,} a year</strong> median flat rent on Ejari contracts in the last 30 days.</li>']
    if last_full:
        tail = f'; {mname(part)} so far: {part["sales"]:,} (late registrations still arriving)' if part else ''
        bullets.append(f'<li>{mname(last_full)} closed with <strong>{last_full["sales"]:,} sales</strong>{tail}.</li>')

    comm_rows = ''.join(
        f'<tr><td><a href="/{re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")}/">{esc(n)}</a></td><td>{(c.get("sales") or 0):,}</td>'
        f'<td>{format(c["psf"], ",") if c.get("psf") else "–"}</td><td>{(str(c["offplan"]) + "%") if c.get("offplan") is not None else "–"}</td>'
        f'<td>{format(c["rent_flat"], ",") if c.get("rent_flat") else "–"}</td></tr>'
        for n, c in (w.get('communities') or {}).items())
    most_li = ''.join(f'<li><strong>{esc(label(n))}</strong>: {a.get("sales", 0):,} sales</li>' for n, a in most)
    ys_li = ''.join(f'<li><strong>{esc(label(n))}</strong>: {y:.1f}%</li>' for y, n in ys)
    read_html = f'<h2>Plotmark\'s read</h2>\n<p>{esc(read)}</p>\n' if read else ''

    article = f'''<article class="prose">
<div class="takeaways"><h2>In short</h2><ul>
{chr(10).join(bullets)}</ul></div>
{read_html}<h2>The eight communities we cover</h2>
<div style="overflow-x:auto"><table><thead><tr><th>Community</th><th>All sales, 90 days</th><th>AED / sq ft, apartments</th><th>Off-plan, homes</th><th>Flat rent, AED / year</th></tr></thead><tbody>
{comm_rows}
</tbody></table></div>
<h2>Most traded areas (home sales)</h2>
<ol>{most_li}</ol>
<h2>Highest gross yields</h2>
<p style="font-size:14px;color:#6B6259;margin-top:-6px">Apartments, areas with 300 or more sales in 90 days.</p>
<ol>{ys_li}</ol>
<p>Next: check a price with the <a href="/price-check/">price check</a>, value your home with the <a href="/valuation/">instant valuation</a>, see the full <a href="/market-pulse/">Market Pulse</a>, or read today's <a href="/news/">Gulf property news</a>.</p>
<p class="disclaimer">Source: Dubai Land Department open data. Sales are registered transactions in the last 90 days; rents are Ejari contracts in the last 30 days. Medians and gross yields (median rent per sq ft divided by median price per sq ft). Recent figures can change as late registrations arrive. Market information, not a valuation or investment advice.</p>
'''
    dek = f'{d["sales_count"]:,} sales in 90 days, {d["offplan_share"]}% off-plan, and where prices, rents and yields stand, from Dubai Land Department data.'
    desc = f'Dubai property market for the week to {nice_date(day)}: {d["sales_count"]:,} sales in 90 days, {d["offplan_share"]}% off-plan, AED {d["median_psf_units"]:,}/sq ft, rents and yields.'
    desc = desc if len(desc) <= 155 else desc[:152].rsplit(' ', 1)[0] + '…'

    s = open(TEMPLATE).read()
    s = re.sub(r'<title>.*?</title>', f'<title>{esc(title_h)} | Plotmark</title>', s, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">', s)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(title_h)}">', s)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(desc)}">', s)
    s = s.replace('https://plotmark.ae/insights/off-plan-vs-ready-property-dubai/', f'https://plotmark.ae{path}')
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": title_h, "description": desc, "datePublished": w['date'], "dateModified": w['date'],
           "author": {"@type": "Organization", "name": "Plotmark Real Estate", "url": "https://plotmark.ae/"}, "publisher": {"@id": "https://plotmark.ae/#agency"},
           "image": "https://plotmark.ae/og-image.png", "mainEntityOfPage": f"https://plotmark.ae{path}", "inLanguage": "en-AE", "about": "Dubai property market",
           "isBasedOn": "https://dubailand.gov.ae/en/open-data/real-estate-data/"},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://plotmark.ae/"},
              {"@type": "ListItem", "position": 2, "name": "Insights", "item": "https://plotmark.ae/insights/"},
              {"@type": "ListItem", "position": 3, "name": title_h, "item": f"https://plotmark.ae{path}"}]}]
    lds = iter(ld)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(next(lds), ensure_ascii=False) + '</script>', s, flags=re.S)
    head = f'''<div class="wrap crumbs"><a href="/">Home</a> / <a href="/insights/">Insights</a> / Market this week</div>
<header class="wrap art-head">
  <p class="eyebrow">Market · weekly</p>
  <h1>{esc(title_h)}</h1>
  <p class="dek">{esc(dek)}</p>
  <p class="art-meta"><span>By Plotmark Real Estate</span><span><time datetime="{w['date']}">{nice_date(day)}</time></span><span>2 min read</span></p>
</header>
'''
    s = re.sub(r'<div class="wrap crumbs">.*?</header>\n', lambda m: head, s, count=1, flags=re.S)
    s = re.sub(r'<div class="art-cover">.*?</div>\n', '', s, count=1, flags=re.S)
    s = re.sub(r'<article class="prose">.*?(?=</article>)', lambda m: article, s, count=1, flags=re.S)
    os.makedirs(f'insights/{slug}', exist_ok=True)
    open(f'insights/{slug}/index.html', 'w').write(s)

    # Insights hub: newest weekly article first, with a "Market" filter
    hub = open('insights/index.html').read()
    hub = re.sub(r'<a class="card" href="/insights/dubai-property-market-week-[^"]+/" data-cat="Market">.*?</a>', '', hub, flags=re.S)  # one weekly card at a time
    card = (f'<a class="card" href="{path}" data-cat="Market"><div class="cover" style="display:flex;align-items:center;justify-content:center;background:#2F2A25;color:#F7F2EE">'
            f'<div style="text-align:center;padding:18px"><div style="font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:#E8A33D;font-weight:700">Week to {day:%-d %b}</div>'
            f'<div style="font-size:34px;font-weight:800;letter-spacing:-.03em;margin-top:6px">{d["sales_count"]:,}</div><div style="font-size:13px;opacity:.8">sales in 90 days · {d["offplan_share"]}% off-plan</div></div></div>'
            f'<div class="body"><p class="meta">Market · <time datetime="{w["date"]}">{day:%-d %b %Y}</time> · 2 min</p><h3>{esc(title_h)}</h3><p>{esc(dek)}</p><span class="more">Read →</span></div></a>')
    hub = hub.replace('<div class="cards" id="cards">', '<div class="cards" id="cards">' + card, 1)
    if 'data-filter="Market"' not in hub:
        hub = hub.replace('<button type="button" data-filter="Mortgages" aria-pressed="false">Mortgages</button>',
                          '<button type="button" data-filter="Mortgages" aria-pressed="false">Mortgages</button><button type="button" data-filter="Market" aria-pressed="false">Market</button>', 1)
    open('insights/index.html', 'w').write(hub)
    print('weekly article:', path)
    return path


if __name__ == '__main__':
    args = sys.argv[1:]
    read = None
    if '--read' in args:
        k = args.index('--read'); read = args[k + 1]; args = args[:k] + args[k + 2:]
    build(args[0] if args else None, read)
