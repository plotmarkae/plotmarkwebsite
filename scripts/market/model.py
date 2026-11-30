"""Plotmark valuation model.

Turns cleaned Dubai Land Department sales into estimates that are as specific as
the evidence allows:

1. Same building / project: median price per sq ft of its recent sales (3+ sales).
2. Size-aware curve: log(price) = a + b * log(size), fitted per area, home type,
   bedrooms and ready/off-plan. Larger homes sell for less per sq ft, so a flat
   price per sq ft over-values big homes and under-values small ones.
3. Wider groups when a group is thin.

The range shown to visitors is the middle half of how real sales differ from the
curve (residual quartiles), so it narrows wherever sales are consistent.
Every week the model is tested on the most recent three weeks of sales, using
only the sales before them, and the result is published with the figures.
"""
import datetime as dt
import math
import re
import statistics
from collections import Counter, defaultdict

SQM_TO_SQFT = 10.7639
B_DEFAULT = 0.88          # typical size elasticity of price in Dubai when a group is too small to fit its own
B_MIN, B_MAX = 0.55, 1.05


def parse_date(x):
    s = str(x or '')
    m = re.search(r'(\d{4})-(\d{2})-(\d{2})', s)
    if m: return dt.date(int(m[1]), int(m[2]), int(m[3]))
    m = re.search(r'(\d{1,2})[-/](\d{1,2})[-/](\d{4})', s)
    if m:
        d, mo, y = int(m[1]), int(m[2]), int(m[3])
        if mo > 12: d, mo = mo, d
        return dt.date(y, mo, d)
    m = re.search(r'/Date\((\d+)', s)
    if m: return dt.datetime.utcfromtimestamp(int(m[1]) / 1000).date()
    return None


def quantile(v, q):
    v = sorted(v)
    if not v: return None
    i = (len(v) - 1) * q
    lo, hi = math.floor(i), math.ceil(i)
    return v[lo] + (v[hi] - v[lo]) * (i - lo)


def mad(v):
    m = statistics.median(v)
    return statistics.median([abs(x - m) for x in v]) * 1.4826 or 1e-9


EXCLUDE_PROC = ('development', 'portfolio', 'gift', 'grant', 'mortgage', 'lease', 'inherit', 'court', 'auction')


def is_market_sale(x):
    p = (x.get('PROCEDURE_EN') or '').lower()
    return not p or not any(w in p for w in EXCLUDE_PROC)


def clean(sales, akey, kind, beds):
    """Residential sales with a usable size and price, as plain tuples."""
    rows, proc = [], Counter()
    for x in sales:
        proc[x.get('PROCEDURE_EN') or '?'] += 1
    for x in sales:
        area, k = akey(x), kind(x)
        a = x.get('ACTUAL_AREA') or x.get('PROCEDURE_AREA') or 0
        v = x.get('TRANS_VALUE') or 0
        if not area or not k or not a or a < 15 or v < 100000: continue
        sqft = a * SQM_TO_SQFT
        psf = v / sqft
        if psf < 150 or psf > 20000: continue
        rows.append({'area': area, 'k': k, 'b': beds(x) or 'any', 's': 'offplan' if x.get('IS_OFFPLAN') == 1 else 'ready',
                     'sqft': sqft, 'price': v, 'psf': psf, 'date': parse_date(x.get('INSTANCE_DATE')),
                     'proj': ' '.join((x.get('PROJECT_EN') or '').split()),
                     'fh': (x.get('IS_FREE_HOLD_EN') or '').lower(), 'mkt': is_market_sale(x)})
    kept = [r for r in rows if r['mkt']]
    if len(kept) < 0.6 * len(rows):      # safety: never let an unexpected procedure name wipe out the data
        print('procedure filter skipped (would drop too much)', flush=True)
        kept = rows
    print('sale procedures:', proc.most_common(12), '| residential usable:', len(rows), '| market sales kept:', len(kept), flush=True)
    return trim(kept)


def trim(rows):
    """Remove price-per-sq-ft outliers within each area, type and status (3 robust deviations from the median)."""
    by = defaultdict(list)
    for r in rows: by[(r['area'], r['k'], r['s'])].append(r)
    out, dropped = [], 0
    for grp in by.values():
        if len(grp) < 8:
            out += grp; continue
        lp = [math.log(r['psf']) for r in grp]
        m, d = statistics.median(lp), mad(lp)
        for r, l in zip(grp, lp):
            if abs(l - m) <= 3 * d: out.append(r)
            else: dropped += 1
    print('outliers removed:', dropped, flush=True)
    return out


def fit(rows):
    """Robust log-log fit of price on size. Returns a, b, residual quartiles and n."""
    n = len(rows)
    if n < 6: return None
    ls = [math.log(r['sqft']) for r in rows]
    lp = [math.log(r['price']) for r in rows]
    spread = max(ls) - min(ls)
    b = B_DEFAULT
    if n >= 15 and spread > math.log(1.35):
        ms, mp = statistics.mean(ls), statistics.mean(lp)
        sxx = sum((s - ms) ** 2 for s in ls)
        if sxx > 0:
            b = sum((s - ms) * (p - mp) for s, p in zip(ls, lp)) / sxx
            b = min(B_MAX, max(B_MIN, b))
    res = [p - b * s for s, p in zip(ls, lp)]
    a = statistics.median(res)
    # one refit without gross misfits
    d = mad(res)
    keep = [(s, p) for s, p, r in zip(ls, lp, res) if abs(r - a) <= 3 * d]
    if len(keep) >= 6:
        a = statistics.median([p - b * s for s, p in keep])
        resid = [p - (a + b * s) for s, p in keep]
    else:
        resid = [r - a for r in res]
    return {'a': round(a, 4), 'b': round(b, 3), 'lo': round(quantile(resid, .25), 4), 'hi': round(quantile(resid, .75), 4), 'n': n}


def predict(m, sqft):
    return math.exp(m['a'] + m['b'] * math.log(sqft))


def models(rows, min_n=12):
    """Curves per area|type|beds|status, with 'any' and 'all' fallbacks."""
    by = defaultdict(list)
    for r in rows:
        for bb in ({r['b'], 'any'}):
            for ss in (r['s'], 'all'):
                by[(r['area'], r['k'], bb, ss)].append(r)
    out = defaultdict(dict)
    for (area, k, b, s), grp in by.items():
        if len(grp) < min_n: continue
        m = fit(grp)
        if m: out[area][f'{k}|{b}|{s}'] = m
    return out


def projects(rows, min_n=3):
    """Median price per sq ft by building / project (3+ sales)."""
    by = defaultdict(list)
    for r in rows:
        if r['proj']: by[(r['area'], r['proj'], r['k'])].append(r)
    out = defaultdict(dict)
    for (area, proj, k), grp in by.items():
        if len(grp) < min_n: continue
        ps = [g['psf'] for g in grp]
        dates = [g['date'] for g in grp if g['date']]
        e = {'k': k, 'n': len(grp), 'med': round(statistics.median(ps)), 'p25': round(quantile(ps, .25)), 'p75': round(quantile(ps, .75)),
             'size': round(statistics.median([g['sqft'] for g in grp])),
             'off': round(sum(1 for g in grp if g['s'] == 'offplan') / len(grp), 2)}
        if dates: e['last'] = max(dates).isoformat()
        bys = {}
        for st in ('ready', 'offplan'):
            sub = [g for g in grp if g['s'] == st]
            if len(sub) >= min_n:
                sp = [g['psf'] for g in sub]
                bys[st] = {'n': len(sub), 'med': round(statistics.median(sp)), 'p25': round(quantile(sp, .25)), 'p75': round(quantile(sp, .75)),
                           'size': round(statistics.median([g['sqft'] for g in sub]))}
        if bys: e['s'] = bys
        key = proj if proj not in out[area] else f'{proj} ({k})'
        out[area][key] = e
    return out


def pick_model(ms, k, b, s):
    for key in (f'{k}|{b}|{s}', f'{k}|{b}|all', f'{k}|any|{s}', f'{k}|any|all'):
        if key in ms: return key, ms[key]
    return None, None


def project_for(pj, k, status):
    """The building's figures for this home type and status: its own ready / off-plan sales, or all of them if nearly all share that status."""
    if not pj or pj['k'] != k: return None
    s = (pj.get('s') or {}).get(status)
    if s and s['n'] >= 3: return s
    share = pj.get('off', 0)
    if pj['n'] >= 3 and ((status == 'offplan' and share >= 0.8) or (status == 'ready' and share <= 0.2)): return pj
    return None


def estimate(area_models, area_projects, r, b_fallback=B_DEFAULT):
    """Estimate one sale from the evidence available (used by the back-test; mirrors the page's logic)."""
    pj = project_for(area_projects.get(r['proj']) if r['proj'] else None, r['k'], r['s'])
    key, m = pick_model(area_models, r['k'], r['b'], r['s'])
    if pj:
        bb = m['b'] if m else b_fallback
        mid = pj['med'] * pj['size'] * (r['sqft'] / pj['size']) ** bb
        w = max(0.05, min(0.25, math.log(pj['p75'] / pj['p25']) / 2)) if pj['p25'] else 0.1
        return mid, mid * math.exp(-w), mid * math.exp(w), 'building'
    if m:
        mid = predict(m, r['sqft'])
        return mid, mid * math.exp(m['lo']), mid * math.exp(m['hi']), 'model'
    return None


def old_estimate(groups, r):
    for key in (f"{r['k']}|{r['b']}|{r['s']}", f"{r['k']}|{r['b']}|all", f"{r['k']}|any|{r['s']}", f"{r['k']}|any|all"):
        g = groups.get(key)
        if g: return g['med'] * r['sqft'], g['p25'] * r['sqft'], g['p75'] * r['sqft']
    return None


def backtest(rows, days=21):
    """Estimate the last `days` of sales using only earlier sales; compare old and new methods."""
    dated = [r for r in rows if r['date']]
    if len(dated) < 500: return None
    end = max(r['date'] for r in dated)
    cut = end - dt.timedelta(days=days)
    train = [r for r in dated if r['date'] <= cut]
    test = [r for r in dated if r['date'] > cut]
    if len(train) < 500 or len(test) < 200: return None
    ms, ps = models(train), projects(train)
    # old method: area|type|beds|status median price per sq ft x size
    og = defaultdict(lambda: defaultdict(list))
    for r in train:
        for bb in ({r['b'], 'any'}):
            for ss in (r['s'], 'all'):
                og[r['area']][f"{r['k']}|{bb}|{ss}"].append(r['psf'])
    ogq = {a: {k: {'med': statistics.median(v), 'p25': quantile(v, .25), 'p75': quantile(v, .75)} for k, v in d.items() if len(v) >= 5} for a, d in og.items()}
    e_old, e_new, inside, used = [], [], 0, Counter()
    for r in test:
        o = old_estimate(ogq.get(r['area'], {}), r)
        nw = estimate(ms.get(r['area'], {}), ps.get(r['area'], {}), r)
        if not o or not nw: continue
        e_old.append(abs(o[0] / r['price'] - 1))
        e_new.append(abs(nw[0] / r['price'] - 1))
        inside += nw[1] <= r['price'] <= nw[2]
        used[nw[3]] += 1
    if len(e_new) < 100: return None
    res = {'tested': len(e_new), 'from': (cut + dt.timedelta(days=1)).isoformat(), 'to': end.isoformat(),
           'median_error_old': round(100 * statistics.median(e_old), 1), 'median_error': round(100 * statistics.median(e_new), 1),
           'within_10': round(100 * sum(1 for e in e_new if e <= 0.10) / len(e_new)),
           'within_10_old': round(100 * sum(1 for e in e_old if e <= 0.10) / len(e_old)),
           'in_range': round(100 * inside / len(e_new)), 'by_building': used['building'], 'by_model': used['model']}
    print('BACKTEST', res, flush=True)
    return res


def comps(rows, cap=600):
    """Recent sales per area for display: [date, project, type, beds, sqft, price, status]."""
    by = defaultdict(list)
    for r in rows: by[r['area']].append(r)
    out = {}
    for area, grp in by.items():
        grp = sorted(grp, key=lambda r: r['date'] or dt.date.min, reverse=True)[:cap]
        out[area] = [[r['date'].isoformat() if r['date'] else '', r['proj'], r['k'][0], r['b'], round(r['sqft']), round(r['price']), r['s'][0]] for r in grp]
    return out


def freehold(rows):
    by = defaultdict(Counter)
    for r in rows:
        if r['fh']: by[r['area']]['no' if 'non' in r['fh'] else 'yes'] += 1
    out = {}
    for area, c in by.items():
        t = sum(c.values())
        share = c['yes'] / t
        out[area] = 'yes' if share >= 0.8 else 'no' if share <= 0.2 else 'mixed'
    return out


def rent_models(rrows, min_n=10):
    """Rent curves per area|type (and type|beds when contracts record bedrooms)."""
    by = defaultdict(list)
    for r in rrows:
        by[(r['area'], r['k'], 'any')].append(r)
        if r['b'] != 'any': by[(r['area'], r['k'], r['b'])].append(r)
    out = defaultdict(dict)
    for (area, k, b), grp in by.items():
        if len(grp) < min_n: continue
        m = fit([{'sqft': g['sqft'], 'price': g['price']} for g in grp])
        if m: out[area][f'{k}|{b}'] = m
    return out
