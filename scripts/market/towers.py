"""Building pages (/buildings/ and /buildings/<slug>/): Dubai's most traded ready buildings and off-plan projects.

Built at every publish from the valuation files (valuation/data.json and valuation/areas/<slug>.json), which come from
Dubai Land Department open data. Building figures cover registered sales since 1 January; rents are the area's Ejari
figures, because DLD rent records do not name every building. Nothing here is typed by hand.
"""
import datetime as dt
import glob
import html
import json
import os
import re
import shutil
import urllib.parse

esc = lambda s: html.escape(str(s), quote=True)
DLD = 'https://dubailand.gov.ae/en/open-data/real-estate-data/'
N_EACH = 10            # buildings per list
MIN_SALES = 40         # a building needs this many sales since January to get a page
SKIP = re.compile(r'\bPLOT\b|EMARATI|\bR\d{3}\b|^\W*$', re.I)
SMALL = {'by', 'of', 'the', 'at', 'and', 'in', 'on', 'de', 'la'}
KEEP_UP = {'II', 'III', 'IV', 'VI', 'VII', 'VIII', 'IX', 'X', 'JVC', 'JLT', 'DIFC', 'MBR', 'UAE', 'AED', 'DLD', 'ORO24', 'MAG', 'DAMAC'}


def nice(name):
    name = ' '.join(name.split())
    if not (name.isupper() or name.islower()):
        return name
    out = []
    for i, w in enumerate(name.split(' ')):
        if w.upper() in KEEP_UP: out.append(w.upper())
        elif i and w.lower() in SMALL: out.append(w.lower())
        else: out.append('-'.join(p[:1].upper() + p[1:].lower() for p in w.split('-')))
    return ' '.join(out)


def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def fnum(x):
    return format(round(x), ',')


def dshort(iso):
    d = dt.date.fromisoformat(iso[:10])
    return f'{d.day} {d:%b %Y}'


def dlong(iso):
    d = dt.date.fromisoformat(iso[:10])
    return f'{d.day} {d:%B %Y}'


CSS = '''
.bd-kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);border-radius:16px;overflow:hidden;margin:6px 0 10px}
.bd-kpis div{background:#fff;padding:14px 16px}
.bd-kpis dt{font-size:11.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--saffron-text);font-weight:600}
.bd-kpis dd{margin:4px 0 0;font-size:22px;font-weight:800;letter-spacing:-.03em}
.bd-kpis dd small{display:block;font-size:12.5px;font-weight:400;letter-spacing:0;color:var(--muted);margin-top:2px}
.bd-t{width:100%;border-collapse:collapse;font-size:14.5px}
.bd-t th,.bd-t td{text-align:right;padding:9px 8px;border-bottom:1px solid var(--line);white-space:nowrap}
.bd-t th:first-child,.bd-t td:first-child{text-align:left;white-space:normal}
.bd-t.bd-list th:nth-child(2),.bd-t.bd-list td:nth-child(2){text-align:left}
.bd-t th{font-size:11.5px;letter-spacing:.1em;text-transform:uppercase;color:var(--saffron-text);font-weight:600}
.bd-t a{color:inherit}
.bd-scroll{overflow-x:auto}
.bd-card{background:#fff;border-radius:24px;padding:clamp(20px,3.4vw,36px);box-shadow:0 18px 50px rgba(47,42,37,.06);margin-bottom:22px}
.bd-card h2{font-size:clamp(1.3rem,2.4vw,1.7rem);letter-spacing:-.04em;margin:0 0 12px}
.bd-card p{color:#3D3731;font-size:15.5px;margin:0 0 12px}
.bd-note{font-size:13px;color:var(--muted)}
.bd-cta{display:flex;flex-wrap:wrap;gap:12px;margin-top:8px}
.bd-scroll+p{margin-top:14px}
.bd-up{color:#2F6B3A}.bd-down{color:#9A3B2E}
'''


def load():
    v = json.load(open('valuation/data.json'))
    areas = {a['slug']: a for a in v.get('areas', []) if a.get('slug')}
    detail = {}
    for f in glob.glob('valuation/areas/*.json'):
        try:
            detail[os.path.basename(f)[:-5]] = json.load(open(f))
        except Exception:
            pass
    return v, areas, detail


def pick(areas, detail):
    """The most traded ready buildings and off-plan projects since January."""
    cands = []
    for sl, d in detail.items():
        a = areas.get(sl)
        if not a: continue
        for name, e in (d.get('projects') or {}).items():
            raw = re.sub(r' \((Apartment|Villa)\)$', '', name)
            if SKIP.search(raw) or e.get('n', 0) < MIN_SALES: continue
            s = e.get('s') or {}
            ready = s.get('ready', {}).get('n') if s.get('ready') else (e['n'] if e.get('off', 1) <= 0.2 else 0)
            off = s.get('offplan', {}).get('n') if s.get('offplan') else (e['n'] if e.get('off', 0) >= 0.8 else 0)
            cands.append({'key': name, 'raw': raw, 'name': nice(raw), 'area': a, 'slug_area': sl, 'e': e,
                          'ready_n': ready or 0, 'off_n': off or 0})
    used, lists = set(), {}
    for kind in ('ready', 'off'):
        pool = sorted((c for c in cands if c[f'{kind}_n'] >= MIN_SALES and (c['slug_area'], c['key']) not in used
                       and (c['ready_n'] >= c['off_n'] if kind == 'ready' else c['off_n'] > c['ready_n'])),
                      key=lambda c: -c[f'{kind}_n'])[:N_EACH]
        for c in pool: used.add((c['slug_area'], c['key']))
        lists[kind] = pool
    slugs = set()
    for c in lists['ready'] + lists['off']:
        s = slugify(c['raw'])
        if s in slugs: s = f"{s}-{c['slug_area']}"
        slugs.add(s); c['slug'] = s
    return lists


def comps_for(detail, c, k=10):
    """Latest registered sales in this building; records far from the building's usual price per sq ft (under half or over
    double the median, usually transfers that are not open-market sales) are left out of the list."""
    med = c['e']['med']
    rows = [r for r in (detail.get(c['slug_area']) or {}).get('comps', []) if r[1] == c['raw']]
    keep = [r for r in rows if r[4] and 0.5 * med <= r[5] / r[4] <= 2 * med]
    return keep[:k], len(rows) - len(keep)


def page(shell, v, c, detail, others):
    e, a = c['e'], c['area']
    area_name = a.get('label') or a['name']
    year = v['period_ytd'][0][:4]
    upd = v['generated_at'][:10] if v.get('generated_at') else v['period_ytd'][1]
    kind = 'Villa' if e['k'] == 'Villa' else 'Apartment'
    url = f"https://plotmark.ae/buildings/{c['slug']}/"
    title = f"{c['name']} Prices per Sq Ft & Sales | Plotmark"
    if len(title) > 60: title = f"{c['name']} Prices & Sales | Plotmark"
    if len(title) > 60: title = f"{c['name']} | Plotmark"
    desc = (f"{c['name']}, {area_name}: {e['n']:,} registered sales since January, median AED {fnum(e['med'])} per sq ft. "
            f"Recent sales and area rents from DLD data.")
    if len(desc) > 155: desc = f"{c['name']}: {e['n']:,} registered sales since January, median AED {fnum(e['med'])} per sq ft, from Dubai Land Department data."
    if len(desc) > 155: desc = desc[:152].rsplit(' ', 1)[0] + '…'

    g = (a.get('g') or {}).get(f'{kind}|any|all')
    cmp_html = ''
    if g and g.get('med'):
        diff = round(100 * (e['med'] - g['med']) / g['med'])
        word = 'above' if diff > 0 else 'below' if diff < 0 else 'level with'
        cls = 'bd-up' if diff > 0 else 'bd-down' if diff < 0 else ''
        cmp_html = (f'<p>The median price per sq ft here is <b class="{cls}">{abs(diff)}% {word}</b> the {area_name} median for '
                    f'{kind.lower()}s (AED {fnum(g["med"])} per sq ft over the last 90 days, {g["n"]:,} sales).</p>' if diff else
                    f'<p>The median price per sq ft here is level with the {area_name} median for {kind.lower()}s (AED {fnum(g["med"])}).</p>')

    split = ''
    s = e.get('s') or {}
    if s:
        rows = ''.join(f"<tr><td>{'Ready' if st == 'ready' else 'Off-plan'}</td><td>{x['n']:,}</td><td>{fnum(x['med'])}</td>"
                       f"<td>{fnum(x['p25'])} – {fnum(x['p75'])}</td><td>{fnum(x['size'])}</td></tr>" for st, x in s.items())
        split = (f'<div class="bd-scroll"><table class="bd-t" style="margin-top:14px"><thead><tr><th>Status</th><th>Sales</th><th>AED / sq ft, median</th>'
                 f'<th>Middle half</th><th>Typical size, sq ft</th></tr></thead><tbody>{rows}</tbody></table></div>')

    comps, dropped = comps_for(detail, c)
    if comps:
        crow = ''.join(f"<tr><td style=\"white-space:nowrap\">{dshort(r[0]) if r[0] else '–'}</td><td>{esc(r[3])}</td><td>{fnum(r[4])}</td><td>{fnum(r[5])}</td>"
                       f"<td>{fnum(r[5] / r[4]) if r[4] else '–'}</td><td>{'Off-plan' if r[6] == 'o' else 'Ready'}</td></tr>" for r in comps)
        comps_html = (f'<div class="bd-scroll"><table class="bd-t"><thead><tr><th>Date</th><th>Bedrooms</th><th>Size, sq ft</th><th>Price, AED</th>'
                      f'<th>AED / sq ft</th><th>Status</th></tr></thead><tbody>{crow}</tbody></table></div>'
                      f'<p class="bd-note" style="margin-top:10px">The latest registered sales in this building over the last 90 days, newest first.'
                      + (' Records far from the building\'s usual price per sq ft, usually transfers that are not open-market sales, are not listed.' if dropped else '') + '</p>')
    else:
        comps_html = '<p>No sales in this building were registered in the last 90 days.</p>'

    rent_html = ''
    r = a.get('r') or {}
    rrows = []
    for b, lab in (('Studio', 'Studio'), ('1', '1 bedroom'), ('2', '2 bedrooms'), ('3', '3 bedrooms'), ('4', '4 bedrooms'), ('any', 'All ' + kind.lower() + 's')):
        x = r.get(f'{kind}|{b}')
        if x and x.get('n', 0) >= 10: rrows.append(f"<tr><td>{lab}</td><td>{fnum(x['med'])}</td><td>{x['n']:,}</td></tr>")
    ra = r.get(f'{kind}|any')
    if rrows:
        yld = ''
        if ra and ra.get('psf') and e.get('med'):
            y = 100 * ra['psf'] / e['med']
            if 1 <= y <= 15:
                yld = (f'<p>At this building\'s median price, the area\'s typical rent of AED {ra["psf"]:,.0f} per sq ft a year means a '
                       f'<b>gross yield of about {y:.1f}%</b>, before service charges and fees.</p>')
        rent_html = (f'<div class="bd-card"><h2>Rents in {esc(area_name)}</h2>'
                     f'<div class="bd-scroll"><table class="bd-t"><thead><tr><th>Home</th><th>Median rent, AED a year</th><th>Ejari contracts</th></tr></thead>'
                     f'<tbody>{"".join(rrows)}</tbody></table></div>{yld}'
                     f'<p class="bd-note">Rents are for {esc(area_name)} as a whole, from Ejari contracts over the last 30 days (new and renewed), because DLD rent records do not name every building.</p></div>')

    others_html = ''.join(f'<li><a href="/buildings/{o["slug"]}/">{esc(o["name"])}</a> · {esc(o["area"].get("label") or o["area"]["name"])}</li>' for o in others)
    q = urllib.parse.quote(a['name'])
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "@id": url, "name": title.replace(' | Plotmark', ''), "url": url, "description": desc,
           "dateModified": upd, "inLanguage": "en-AE", "isPartOf": {"@id": "https://plotmark.ae/#website"}, "publisher": {"@id": "https://plotmark.ae/#agency"},
           "isBasedOn": DLD,
           "about": {"@type": "ApartmentComplex" if kind == 'Apartment' else "Residence", "name": c['name'],
                     "address": {"@type": "PostalAddress", "addressLocality": area_name, "addressRegion": "Dubai", "addressCountry": "AE"},
                     "containedInPlace": {"@type": "Place", "name": f"{area_name}, Dubai"}}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://plotmark.ae/"},
              {"@type": "ListItem", "position": 2, "name": "Buildings", "item": "https://plotmark.ae/buildings/"},
              {"@type": "ListItem", "position": 3, "name": c['name'], "item": url}]}]
    top, bottom = shell(title, desc, url, f"{c['name']}: prices and sales", ld, CSS, None)
    last = dlong(e['last']) if e.get('last') else '–'
    main = f'''<main id="top">
<div class="wrap crumbs"><a href="/">Home</a> / <a href="/buildings/">Buildings</a> / {esc(c['name'])}</div>
<section class="m-hero" aria-labelledby="bd-title">
  <div class="wrap">
    <h1 class="eyebrow" id="bd-title">{esc(c['name'])}, {esc(area_name)}: prices and sales</h1>
    <p class="display">{esc(c['name'])}<span style="color:var(--saffron)">.</span></p>
    <p class="lead">Registered sales since 1 January {year}, from Dubai Land Department data. Updated {dlong(upd)}.</p>
  </div>
</section>
<section class="block" style="padding-top:0"><div class="wrap">
  <div class="bd-card">
    <h2>The numbers</h2>
    <dl class="bd-kpis">
      <div><dt>Sales since January</dt><dd>{e['n']:,}</dd></div>
      <div><dt>Median price per sq ft</dt><dd>AED {fnum(e['med'])}<small>Middle half: {fnum(e['p25'])} – {fnum(e['p75'])}</small></dd></div>
      <div><dt>Typical size</dt><dd>{fnum(e['size'])} sq ft</dd></div>
      <div><dt>Off-plan share</dt><dd>{round(100 * e.get('off', 0))}%</dd></div>
      <div><dt>Last recorded sale</dt><dd style="font-size:17px">{last}</dd></div>
    </dl>
    {split}
    {cmp_html}
  </div>
  <div class="bd-card"><h2>Recent sales</h2>{comps_html}</div>
  {rent_html}
  <div class="bd-card"><h2>Buying or selling here?</h2>
    <p>See what a specific home in {esc(c['name'])} is worth, from its size and the sales above, or ask us for a deal sheet.</p>
    <div class="bd-cta"><a class="btn btn-ink" href="/valuation/?area={q}">Value a home</a><a class="btn btn-line" href="/price-check/?area={q}">Check an asking price</a><a class="btn btn-line" href="https://wa.me/971522881983?text={urllib.parse.quote('Hello Plotmark, I would like the numbers for ' + c['name'])}" rel="noopener">WhatsApp us</a></div>
  </div>
  <div class="bd-card"><h2>Other buildings</h2><ul style="margin:0;padding-left:20px;line-height:1.9">{others_html}</ul>
    <p style="margin-top:12px"><a href="/buildings/">All of Dubai's most traded buildings</a> · <a href="/market/">Dubai market trends</a></p></div>
  <p class="method">Source: <a href="{DLD}" rel="noopener">Dubai Land Department open data</a>. Building figures are registered sales since 1 January {year} under this project name in DLD records; prices per sq ft use the registered value and actual area, and medians reduce the effect of unusual deals. Recent records can still be added after publication. This is market information, not a valuation or investment advice.</p>
</div></section>
</main>'''
    os.makedirs(f"buildings/{c['slug']}", exist_ok=True)
    out = top + main + bottom
    if 'advisor.js' not in out: out = out.replace('</body>', '<script src="/advisor.js" defer></script>\n</body>', 1)
    open(f"buildings/{c['slug']}/index.html", 'w').write(out)


def index_page(shell, v, lists):
    year = v['period_ytd'][0][:4]
    upd = v['generated_at'][:10] if v.get('generated_at') else v['period_ytd'][1]
    url = 'https://plotmark.ae/buildings/'
    title = "Dubai's Most Traded Buildings: Price per Sq Ft | Plotmark"
    desc = "Dubai's most traded ready buildings and off-plan projects this year: registered sales, price per sq ft and off-plan share, from Dubai Land Department data."
    def table(items):
        rows = ''.join(f"<tr><td><a href=\"/buildings/{c['slug']}/\">{esc(c['name'])}</a></td><td>{esc(c['area'].get('label') or c['area']['name'])}</td>"
                       f"<td>{c['e']['n']:,}</td><td>{fnum(c['e']['med'])}</td><td>{round(100 * c['e'].get('off', 0))}%</td></tr>" for c in items)
        return (f'<div class="bd-scroll"><table class="bd-t bd-list"><thead><tr><th>Building</th><th>Area</th><th>Sales since January</th>'
                f'<th>AED / sq ft, median</th><th>Off-plan share</th></tr></thead><tbody>{rows}</tbody></table></div>')
    for kk in ('ready', 'off'): lists[kk] = sorted(lists[kk], key=lambda c: -c['e']['n'])
    items = lists['ready'] + lists['off']
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Dubai's most traded buildings", "url": url, "description": desc,
           "dateModified": upd, "isPartOf": {"@id": "https://plotmark.ae/#website"}, "publisher": {"@id": "https://plotmark.ae/#agency"}, "isBasedOn": DLD,
           "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": c['name'], "url": f"https://plotmark.ae/buildings/{c['slug']}/"} for i, c in enumerate(items)]}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://plotmark.ae/"},
              {"@type": "ListItem", "position": 2, "name": "Buildings", "item": url}]}]
    top, bottom = shell(title, desc, url, "Dubai's most traded buildings", ld, CSS, None)
    main = f'''<main id="top">
<div class="wrap crumbs"><a href="/">Home</a> / Buildings</div>
<section class="m-hero" aria-labelledby="bi-title">
  <div class="wrap">
    <h1 class="eyebrow" id="bi-title">Dubai's most traded buildings</h1>
    <p class="display">Building by building, <span class="l">in numbers.</span></p>
    <p class="lead">The ready buildings and off-plan projects with the most registered sales since 1 January {year}, from Dubai Land Department data. Updated {dlong(upd)}.</p>
  </div>
</section>
<section class="block" style="padding-top:0"><div class="wrap">
  <div class="bd-card"><h2>Ready buildings</h2><p>Resales in completed buildings.</p>{table(lists['ready'])}</div>
  <div class="bd-card"><h2>Off-plan projects</h2><p>Sales registered before completion, mostly from the developer.</p>{table(lists['off'])}</div>
  <p class="method">Building names follow DLD project names. A building is listed when it has at least {MIN_SALES} registered sales since January. Looking for another building? <a href="/valuation/">Value a home</a> or <a href="https://wa.me/971522881983" rel="noopener">WhatsApp us</a> for its numbers.</p>
</div></section>
</main>'''
    os.makedirs('buildings', exist_ok=True)
    out = top + main + bottom
    if 'advisor.js' not in out: out = out.replace('</body>', '<script src="/advisor.js" defer></script>\n</body>', 1)
    open('buildings/index.html', 'w').write(out)


def build(shell):
    v, areas, detail = load()
    lists = pick(areas, detail)
    if len(lists['ready']) + len(lists['off']) < 5:
        print('building pages skipped: too few buildings'); return []
    if os.path.isdir('buildings'): shutil.rmtree('buildings')
    items = lists['ready'] + lists['off']
    for c in items:
        others = [o for o in (lists['ready'] if c in lists['ready'] else lists['off']) if o is not c][:6]
        page(shell, v, c, detail, others)
    index_page(shell, v, lists)
    print('rendered building pages:', len(items))
    return [f"/buildings/{c['slug']}/" for c in items]
