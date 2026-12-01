"""Fetch Dubai Land Department open data and write market-data/data.json.
Runs weekly in GitHub Actions. Polite: one request at a time, with pauses."""
import json, os, sys, time, statistics, urllib.request, datetime as dt

GATE = 'https://gateway.dubailand.gov.ae/open-data/'
HEAD = {'User-Agent': 'Mozilla/5.0 (compatible; plotmark.ae market page; weekly)',
        'Accept': 'application/json, text/plain, */*', 'Content-Type': 'application/json',
        'Origin': 'https://dubailand.gov.ae', 'Referer': 'https://dubailand.gov.ae/'}
SQM_TO_SQFT = 10.7639
COMMUNITIES = {  # display name -> DLD area names (lower case)
    'Dubai Marina': ['dubai marina', 'marsa dubai'],
    'Palm Jumeirah': ['palm jumeirah', 'nakhlat jumeira'],
    'Jumeirah Village Circle': ['jumeirah village circle', 'al barsha south fourth'],
    'Dubai Hills Estate': ['dubai hills', 'dubai hills estate', 'hadaeq sheikh mohammed bin rashid'],
    'Downtown Dubai': ['burj khalifa', 'downtown dubai'],
    'Business Bay': ['business bay'],
    'Dubai Creek Harbour': ['dubai creek harbour', 'al khairan first'],
    'Dubai South': ['dubai south', 'madinat al mataar'],
}
LOOKUP = {a: c for c, names in COMMUNITIES.items() for a in names}

def post(ep, body, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(GATE + ep, data=json.dumps(body).encode(), headers=HEAD, method='POST')
            with urllib.request.urlopen(req, timeout=180) as f:
                return json.load(f)['response']['result'] or []
        except Exception as e:
            print('retry', ep, i, e, flush=True); time.sleep(5 * (i + 1))
    raise RuntimeError('DLD request failed: ' + ep)

def us(d): return d.strftime('%m/%d/%Y')

def tx_body(f, t, take, skip, offplan=''):
    return {"P_FROM_DATE": us(f), "P_TO_DATE": us(t), "P_GROUP_ID": "1", "P_IS_OFFPLAN": offplan, "P_IS_FREE_HOLD": "",
            "P_AREA_ID": "", "P_USAGE_ID": "", "P_PROP_TYPE_ID": "", "P_SORT": "TRANSACTION_NUMBER_ASC",
            "P_TAKE": str(take), "P_SKIP": str(skip)}

def rent_body(f, t, take, skip):
    return {"P_DATE_TYPE": "0", "P_FROM_DATE": us(f), "P_TO_DATE": us(t), "P_VERSION": "", "P_IS_FREE_HOLD": "",
            "P_USAGE_ID": "", "P_AREA_ID": "", "P_PROP_TYPE_ID": "", "P_SORT": "REGISTRATION_DATE_ASC",
            "P_TAKE": str(take), "P_SKIP": str(skip)}

def count(ep, body):
    r = post(ep, body); time.sleep(1.5)
    return int(r[0]['TOTAL']) if r else 0

def fetch_all(ep, mk, f, t, page=5000, max_pages=40):
    rows, seen, skip = [], set(), 0
    for _ in range(max_pages):
        r = post(ep, mk(f, t, page, skip)); time.sleep(1.5)
        if not r: break
        total = int(r[0]['TOTAL'])
        for x in r:
            k = (x.get('TRANSACTION_NUMBER') or x.get('REGISTRATION_DATE'), x.get('RN'), x.get('AREA_EN'), x.get('TRANS_VALUE') or x.get('ANNUAL_AMOUNT'), x.get('ACTUAL_AREA'))
            if k not in seen: seen.add(k); rows.append(x)
        skip += len(r)
        print(ep, skip, '/', total, flush=True)
        if skip >= total: break
    return rows

def med(v): return round(statistics.median(v)) if v else None

# ---------- valuation statistics (by area, type, bedrooms, ready/off-plan) ----------
def first(x, *keys):
    for k in keys:
        v = x.get(k)
        if v not in (None, ''): return v
    return None

def beds(x):
    r = str(first(x, 'ROOMS_EN', 'ROOMS', 'ROOMS_AR') or '').strip().lower()
    if not r: return None
    if 'studio' in r: return 'Studio'
    digits = ''.join(ch for ch in r if ch.isdigit())
    if not digits: return None
    n = int(digits)
    return None if n <= 0 or n > 9 else ('5+' if n >= 5 else str(n))

def kind(x):
    pt = (first(x, 'PROP_TYPE_EN') or '').lower()
    sub = (first(x, 'PROP_SB_TYPE_EN', 'PROP_SUB_TYPE_EN') or '').lower()
    use = (first(x, 'USAGE_EN') or '').lower()
    if use and 'resid' not in use: return None
    if 'villa' in pt or 'villa' in sub or 'town' in sub: return 'Villa'
    if 'flat' in sub or 'apartment' in sub or (pt == 'unit' and not sub): return 'Apartment'
    return None

def quart(v):
    v = sorted(v)
    if len(v) < 4: return None
    q = statistics.quantiles(v, n=4)
    return round(q[0]), round(statistics.median(v)), round(q[2])

def valuation(sales, rents, period, ytd=None):
    """Valuation figures per area. `sales` = last 90 days; `ytd` = all sales this year (for quiet areas and buildings)."""
    import model
    from collections import Counter, defaultdict
    names = {}
    def akey(x):
        # DLD spells some areas two ways ('Business Bay' / 'BUSINESS BAY'): merge them, keep the nicer spelling
        raw = ' '.join((x.get('AREA_EN') or '').split())
        if not raw: return ''
        if raw.lower() in LOOKUP: raw = LOOKUP[raw.lower()]   # e.g. Marsa Dubai + DUBAI MARINA -> Dubai Marina
        k = raw.upper()
        if k not in names or (names[k].isupper() and not raw.isupper()): names[k] = raw
        return k
    rows90 = model.clean(sales, akey, kind, beds)
    rowsy = model.clean(ytd, akey, kind, beds) if ytd else rows90
    n90 = Counter(r['area'] for r in rows90)
    ny = Counter(r['area'] for r in rowsy)
    # quiet areas (under 10 sales in 90 days) use every sale since January instead
    quiet = {a for a, n in ny.items() if n90.get(a, 0) < 10 and n >= 10}
    rows = [r for r in rows90 if r['area'] not in quiet] + [r for r in rowsy if r['area'] in quiet]
    print('areas: 90-day', sum(1 for a, n in n90.items() if n >= 10), '| quiet areas using sales since January:', len(quiet), flush=True)

    idnames, projnames = defaultdict(Counter), defaultdict(Counter)
    for x in (ytd or sales):
        area = akey(x)
        aid = str(x.get('AREA_ID') or '').strip()
        if area and aid and aid not in ('0', 'None'): idnames[aid][area] += 1
        pj = ' '.join((x.get('PROJECT_EN') or '').split()).upper()
        if area and pj: projnames[pj][area] += 1
    ids = {aid: c.most_common(1)[0][0] for aid, c in idnames.items() if c.most_common(1)[0][1] >= 0.9 * sum(c.values())}
    projs = {pj: c.most_common(1)[0][0] for pj, c in projnames.items() if c.most_common(1)[0][1] >= 0.9 * sum(c.values())}

    # price-per-sq-ft groups (kept for the pages that show quartiles)
    groups = defaultdict(list)
    for r in rows:
        for bb in ({r['b'], 'any'}):
            for ss in (r['s'], 'all'):
                groups[(r['area'], r['k'], bb, ss)].append(r)

    # rents: join to sales areas by name, then building, then area id; otherwise keep the rental area's own name
    rgroups, rrows, rfh = defaultdict(list), [], defaultdict(Counter)
    by_name = by_id = by_proj = own = 0
    for x in rents:
        raw = ' '.join((x.get('AREA_EN') or '').split())
        area = (LOOKUP.get(raw.lower()) or raw).upper()
        if area in ny: by_name += 1
        else:
            a2 = projs.get(' '.join((x.get('PROJECT_EN') or '').split()).upper()) or ids.get(str(x.get('AREA_ID') or '').strip())
            if a2: area = a2; by_proj += 1
            else:
                own += 1
                if area and (area not in names or (names[area].isupper() and not raw.isupper())): names[area] = LOOKUP.get(raw.lower()) or raw
        k, b = kind(x), beds(x)
        amt = x.get('ANNUAL_AMOUNT') or 0
        if not area or not k or amt < 5000 or amt > 5000000: continue
        sz = (x.get('ACTUAL_AREA') or 0) * SQM_TO_SQFT
        rpsf = amt / sz if sz >= 150 and 10 <= amt / sz <= 1000 else None   # annual rent per sq ft
        for bb in (b, 'any') if b else ('any',):
            rgroups[(area, k, bb)].append((amt, rpsf))
        if rpsf: rrows.append({'area': area, 'k': k, 'b': b or 'any', 'sqft': sz, 'price': amt})
        fhv = (x.get('IS_FREE_HOLD_EN') or '').lower()
        if fhv: rfh[(area, k)]['no' if 'non' in fhv else 'yes'] += 1
    rcount = Counter(r['area'] for r in rrows)

    ms, rms = model.models(rows), model.rent_models(rrows)
    # thin groups (e.g. luxury villas): add curves fitted on every sale since January, marked 'y'
    if ytd:
        msy = model.models(rowsy)
        added = 0
        for area, d in msy.items():
            for key, m in d.items():
                if key not in ms.get(area, {}):
                    m = dict(m); m['y'] = 1
                    ms.setdefault(area, {})[key] = m; added += 1
        print('size curves added from sales since January:', added, flush=True)
    try:   # freehold field check (diagnostic): raw values in a few known areas
        diag = Counter()
        for x in (ytd or sales):
            ar = (x.get('AREA_EN') or '').upper()
            if any(w in ar for w in ('SUQ', 'JUMEIRA FIRST', 'JUMEIRAH FIRST', 'MANARA', 'BARSHA FIRST', 'MARSA DUBAI', 'MIRDIF', 'SAFA')):
                diag[(ar, x.get('IS_FREE_HOLD_EN'), x.get('IS_FREE_HOLD'))] += 1
        print('freehold field by area:', diag.most_common(20), flush=True)
        rdiag = Counter(((x.get('AREA_EN') or '').upper(), x.get('IS_FREE_HOLD_EN')) for x in rents if any(w in (x.get('AREA_EN') or '').upper() for w in ('MANARA', 'SUQ', 'JUMEIRA')))
        print('freehold field in rents:', rdiag.most_common(12), flush=True)
    except Exception as e:
        print('freehold check failed:', e, flush=True)
    pjs, cps, fh = model.projects(rowsy), model.comps(rows), model.freehold(rowsy)
    accuracy = model.backtest(rows90)

    areas = {}
    def area_entry(area):
        return areas.setdefault(area, {'name': names.get(area, area), 'label': label(names.get(area, area)), 'sales': ny.get(area, 0) if area in quiet else n90.get(area, 0), 'g': {}, 'r': {}})
    for (area, k, b, st), grp in groups.items():
        if len(grp) < 5: continue
        ps = [r['psf'] for r in grp]
        q = quart(ps)
        if not q: continue
        area_entry(area)['g'][f'{k}|{b}|{st}'] = {'n': len(grp), 'p25': q[0], 'med': q[1], 'p75': q[2],
                                                  'size': round(statistics.median([r['sqft'] for r in grp])),
                                                  'price': round(statistics.median([r['price'] for r in grp]))}
    for (area, k, b), rr in rgroups.items():
        if len(rr) < 5: continue
        if area not in areas and rcount.get(area, 0) < 15: continue
        e = {'n': len(rr), 'med': round(statistics.median([r[0] for r in rr]))}
        ps = [r[1] for r in rr if r[1]]
        if len(ps) >= 5: e['psf'] = round(statistics.median(ps), 1)
        area_entry(area)['r'][f'{k}|{b}'] = e
    detail = {}
    for area, a in areas.items():
        if ms.get(area): a['m'] = ms[area]
        if rms.get(area): a['rm'] = rms[area]
        # freehold by home type, from the rented stock (sales lean to freehold projects); sales only as a fallback
        tags = {}
        for k in ('Apartment', 'Villa'):
            c = rfh.get((area, k))
            if not c or sum(c.values()) < 10:
                c = Counter(('no' if 'non' in r['fh'] else 'yes') for r in rowsy if r['area'] == area and r['k'] == k and r['fh'])
                if sum(c.values()) < 10: continue
            share = c['yes'] / sum(c.values())
            tags[k] = 'yes' if share >= 0.8 else 'no' if share <= 0.2 else 'mixed'
        if tags: a['fh'] = tags
        if area in quiet: a['w'] = 'ytd'
        if not a['g']: a['ro'] = 1            # rental figures only
        a['slug'] = slug(a['name'])
        detail[a['slug']] = {'projects': pjs.get(area, {}), 'comps': cps.get(area, [])}
        if pjs.get(area): a['np'] = len(pjs[area])
    out = sorted((a for a in areas.values() if a['sales'] >= 10 or a.get('ro')), key=lambda a: (-a['sales'], -sum(v['n'] for v in a['r'].values())))
    keep = {a['slug'] for a in out}
    try:
        print('rents joined: by name', by_name, '| by building or id', by_proj, '| own rental area', own, '| of', len(rents),
              '| areas:', len(out), '| rental-only areas:', sum(1 for a in out if a.get('ro')), '| with size curves:', sum(1 for a in out if a.get('m')),
              '| buildings with 3+ sales:', sum(len(v) for v in pjs.values()), flush=True)
        print('freehold tags (apartment/villa):', Counter((a.get('fh') or {}).get('Apartment', '?') + '/' + (a.get('fh') or {}).get('Villa', '?') for a in out).most_common(8),
              '| e.g.', {a['label']: a.get('fh') for a in out if any(w in a['label'] for w in ('Manara', 'Suqaim', 'Jumeirah First', 'Palm Jumeirah', 'Marina'))}, flush=True)
    except Exception:
        pass
    ysince = min((r['date'] for r in rowsy if r['date']), default=None)
    res = {'generated_at': dt.datetime.utcnow().replace(microsecond=0).isoformat() + 'Z',
           'source': 'Dubai Land Department open data', 'period_sales': period[0], 'period_rents': period[1],
           'period_ytd': [ysince.isoformat() if ysince else period[0][0], period[0][1]],
           'accuracy': accuracy, 'areas': out}
    res['_detail'] = {k: v for k, v in detail.items() if k in keep}
    return res

def slug(name):
    import re as _re
    return _re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')

def label(area):
    c = LOOKUP.get(area.lower())
    nice = area.title().replace(' Of ', ' of ') if area.isupper() else area
    return f'{c} ({nice})' if c and c.lower() != area.lower() else (c or nice)

def save_history(out, val):
    """Append this week's figures to market-data/history.json (kept in the repo), one entry per date."""
    path = 'market-data/history.json'
    try:
        hist = json.load(open(path))
    except Exception:
        hist = {'about': 'Weekly snapshots of Dubai Land Department figures, saved by Plotmark every Monday.', 'weeks': []}
    try:   # history uses the same community figures as the community pages
        from align import align_communities
        align_communities(out, val)
    except Exception as e:
        print('community alignment skipped:', e)
    d = out['dubai']
    snap = {'date': out['generated_at'][:10],
            'period_sales': d.get('period_sales'), 'period_rents': d.get('period_rents'),
            'dubai': {k: d.get(k) for k in ('sales_count', 'sales_value', 'offplan_share', 'median_psf_units', 'rent_contracts', 'median_rent_flats')},
            'communities': {c['name']: {'sales': c.get('sales'), 'psf': c.get('median_psf'), 'offplan': c.get('offplan_share'), 'rent_flat': c.get('median_rent_flat')}
                            for c in out.get('communities', [])},
            'months': [{'month': m['month'], 'sales': m['sales'], 'partial': m.get('partial', False)} for m in out.get('months', [])],
            'areas': {}}
    for a in (val or {}).get('areas', []):
        g = a['g']
        row = {'sales': a['sales']}
        for key, name in (('Apartment|any|all', 'apt_psf'), ('Villa|any|all', 'villa_psf'), ('Apartment|1|ready', 'apt1_psf'), ('Apartment|2|ready', 'apt2_psf')):
            if key in g: row[name] = g[key]['med']
        for key, name in (('Apartment|1|ready', 'apt1_price'), ('Apartment|2|ready', 'apt2_price')):
            if key in g and g[key].get('price'): row[name] = g[key]['price']
        for key, name in (('Apartment|1', 'apt1_rent'), ('Apartment|2', 'apt2_rent')):
            if key in a['r']: row[name] = a['r'][key]['med']
        ra, ga = a['r'].get('Apartment|any', {}), g.get('Apartment|any|ready') or g.get('Apartment|any|all')
        if ra.get('psf') and ra['n'] >= 10:
            row['apt_rent_psf'] = ra['psf']
            if ga and ga.get('n', 0) >= 10: row['apt_yield'] = round(100 * ra['psf'] / ga['med'], 2)
        snap['areas'][a['name']] = row
    hist['weeks'] = [w for w in hist['weeks'] if w.get('date') != snap['date']] + [snap]
    hist['weeks'].sort(key=lambda w: w['date'])
    json.dump(hist, open(path, 'w'), separators=(',', ':'))
    print('history weeks saved:', len(hist['weeks']), flush=True)

def main():
    today = dt.date.today()
    year = today.year
    out = {'generated_at': dt.datetime.utcnow().replace(microsecond=0).isoformat() + 'Z', 'source': 'Dubai Land Department open data'}

    # 1) monthly sales counts, year to date (cheap: totals only)
    months = []
    for m in range(1, today.month + 1):
        f = dt.date(year, m, 1)
        t = (dt.date(year, m + 1, 1) - dt.timedelta(days=1)) if m < 12 else dt.date(year, 12, 31)
        t = min(t, today)
        allc = count('transactions', tx_body(f, t, 1, 0))
        offc = count('transactions', tx_body(f, t, 1, 0, offplan='1'))
        months.append({'month': f.strftime('%Y-%m'), 'label': f.strftime('%b'), 'sales': allc,
                       'offplan': offc if 0 < offc < allc else None, 'partial': t >= today})
    out['months'] = months

    # 2) sales detail: every sale this year (all DLD serves); the last 90 days are taken from it
    f90 = max(today - dt.timedelta(days=90), dt.date(year, 1, 1))
    import model
    from concurrent.futures import ThreadPoolExecutor
    f30 = max(today - dt.timedelta(days=30), dt.date(year, 1, 1))
    with ThreadPoolExecutor(max_workers=2) as pool:      # sales and rents download side by side
        fy = pool.submit(fetch_all, 'transactions', tx_body, dt.date(year, 1, 1), today, 5000, 60)
        fr = pool.submit(fetch_all, 'rents', rent_body, f30, today + dt.timedelta(days=1), 5000, 30)
        ytd, rents = fy.result(), fr.result()
    dated = [(model.parse_date(x.get('INSTANCE_DATE')), x) for x in ytd]
    ok_dates = sum(1 for d, _ in dated if d)
    print('year-to-date sales:', len(ytd), '| with a readable date:', ok_dates, '| sample date:', ytd[0].get('INSTANCE_DATE') if ytd else None, flush=True)
    if ytd and ok_dates >= 0.95 * len(ytd):
        sales = [x for d, x in dated if d and d >= f90]
    else:
        sales = fetch_all('transactions', tx_body, f90, today)
    # 3) rents, last 30 days: downloaded above, alongside the sales

    def psf(x):
        a = x.get('ACTUAL_AREA') or x.get('PROCEDURE_AREA') or 0
        v = x.get('TRANS_VALUE') or 0
        return v / (a * SQM_TO_SQFT) if a and a > 15 and v > 100000 else None

    units = [x for x in sales if kind(x) == 'Apartment']   # residential flats only (no offices or shops)
    out['dubai'] = {
        'period_sales': [f90.isoformat(), today.isoformat()],
        'sales_count': len(sales),
        'sales_value': round(sum(x.get('TRANS_VALUE') or 0 for x in sales)),
        'offplan_share': round(100 * sum(1 for x in sales if x.get('IS_OFFPLAN') == 1) / len(sales)) if sales else None,
        'median_psf_units': med([p for p in map(psf, units) if p]),
        'period_rents': [f30.isoformat(), today.isoformat()],
        'rent_contracts': len(rents),
        'median_rent_flats': med([x['ANNUAL_AMOUNT'] for x in rents if (x.get('PROP_SUB_TYPE_EN') or '').lower() == 'flat' and (x.get('ANNUAL_AMOUNT') or 0) > 5000]),
    }
    comm = []
    for c in COMMUNITIES:
        s = [x for x in sales if LOOKUP.get((x.get('AREA_EN') or '').strip().lower()) == c]
        u = [x for x in s if kind(x) == 'Apartment']
        r = [x for x in rents if LOOKUP.get((x.get('AREA_EN') or '').strip().lower()) == c]
        rf = [x['ANNUAL_AMOUNT'] for x in r if (x.get('PROP_SUB_TYPE_EN') or '').lower() == 'flat' and (x.get('ANNUAL_AMOUNT') or 0) > 5000]
        comm.append({'name': c, 'sales': len(s),
                     'median_psf': med([p for p in map(psf, u) if p]) if len(u) >= 10 else None,
                     'offplan_share': round(100 * sum(1 for x in s if x.get('IS_OFFPLAN') == 1) / len(s)) if len(s) >= 10 else None,
                     'median_rent_flat': med(rf) if len(rf) >= 10 else None, 'rent_contracts': len(r)})
    out['communities'] = comm
    os.makedirs('market-data', exist_ok=True)
    json.dump(out, open('market-data/data.json', 'w'), indent=1)
    # valuation figures: never allowed to break the market page
    try:
        if sales: print('sale record fields:', sorted(sales[0].keys()), flush=True)
        if rents: print('rent record fields:', sorted(rents[0].keys()), flush=True)
        val = valuation(sales, rents, ([f90.isoformat(), today.isoformat()], [f30.isoformat(), today.isoformat()]), ytd=ytd)
        detail = val.pop('_detail', {})
        json.dump(val, open('market-data/valuation.json', 'w'), separators=(',', ':'))
        os.makedirs('market-data/areas', exist_ok=True)
        for k, v in detail.items():
            json.dump(v, open(f'market-data/areas/{k}.json', 'w'), separators=(',', ':'))
        print('area detail files:', len(detail), flush=True)
        print('valuation areas:', len(val['areas']), flush=True)
    except Exception as e:
        print('valuation stats skipped:', e, flush=True)
        val = None
    try:
        save_history(out, val)
    except Exception as e:
        print('history not saved:', e, flush=True)
    print(json.dumps({k: out[k] for k in ('generated_at', 'dubai')}, indent=1))
    print(json.dumps(comm, indent=1))

if __name__ == '__main__':
    main()
