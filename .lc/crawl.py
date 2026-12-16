import re, sys, json, urllib.request, urllib.parse, concurrent.futures as cf, html, ssl
BASE = 'https://plotmark.ae'
UA = {'User-Agent': 'Mozilla/5.0 (compatible; PlotmarkLinkCheck/1.0)'}
def get(u, method='GET'):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA, method=method), timeout=25)
        body = r.read() if method == 'GET' else b''
        return r.status, r.headers.get('Content-Type', ''), body, r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, '', b'', u
    except Exception as e:
        return 'ERR ' + type(e).__name__, '', b'', u
seen, pages, links = set(), [], {}   # links: url -> set(source pages)
sm = get(BASE + '/sitemap.xml')[2].decode('utf-8', 'replace')
queue = re.findall(r'<loc>([^<]+)</loc>', sm) + [BASE + '/']
while queue:
    u = queue.pop().split('#')[0]
    if u in seen: continue
    seen.add(u)
    st, ct, body, final = get(u)
    pages.append((u, st))
    if 'html' not in ct: continue
    s = body.decode('utf-8', 'replace')
    for attr, v in re.findall(r'''\b(href|src|content)=["']([^"']+)["']''', s):
        v = html.unescape(v.strip())
        if attr == 'content' and not v.startswith(('http://', 'https://', '/')): continue
        if attr == 'content' and not re.search(r'\.(png|jpe?g|svg|webp|ico)$', v): continue
        if v.startswith(('mailto:', 'tel:', 'javascript:', 'data:', '#', '{', '$')) or '${' in v or "'+" in v: continue
        full = urllib.parse.urljoin(u, v).split('#')[0]
        links.setdefault(full, set()).add(u)
        if full.startswith(BASE) and full not in seen and (full.endswith('/') or full.endswith('.html')):
            queue.append(full)
def check(url):
    if url.startswith(BASE):
        st = get(url)[0] if not url.endswith('/') else dict(pages).get(url) or get(url)[0]
    else:
        st = get(url, 'HEAD')[0]
        if st != 200: st = get(url)[0]
    return url, st
with cf.ThreadPoolExecutor(12) as ex:
    res = dict(ex.map(check, links))
bad = {u: st for u, st in res.items() if st != 200}
print('PAGES CRAWLED', len(pages), 'LINKS CHECKED', len(res), 'INTERNAL', sum(u.startswith(BASE) for u in res))
print('RESULT_JSON ' + json.dumps({u: [str(st), sorted(links[u])[:5], len(links[u])] for u, st in bad.items()}))
