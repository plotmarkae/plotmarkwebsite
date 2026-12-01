"""One set of community figures across the site.

The market data (data.json) counts every registered sale in a community; the valuation data cleans
sales first (no development registrations, lease-to-own or outliers). Community pages show the
cleaned apartment price per sq ft and the off-plan share of home sales, so the market table, Market
Pulse, weekly article and llms.txt are aligned to the same figures here. Sales stay "all sales".
"""


def _area(vdata, name):
    for a in (vdata or {}).get('areas') or []:
        if a.get('label') == name or (a.get('name') or '').upper() == name.upper():
            return a
    return None


def align_communities(data, vdata):
    if not data or not vdata:
        return 0
    n = 0
    for c in data.get('communities') or []:
        a = _area(vdata, c.get('name', ''))
        if not a:
            continue
        g = a.get('g') or {}
        apt = g.get('Apartment|any|all') or {}
        if apt.get('med') and apt.get('n', 0) >= 10:
            c['median_psf'] = round(apt['med'])
        homes = sum((g.get(f'{k}|any|all') or {}).get('n', 0) for k in ('Apartment', 'Villa'))
        off = sum((g.get(f'{k}|any|offplan') or {}).get('n', 0) for k in ('Apartment', 'Villa'))
        if homes >= 10:
            c['offplan_share'] = round(100 * off / homes)
            c['home_sales'] = homes
        n += 1
    return n
