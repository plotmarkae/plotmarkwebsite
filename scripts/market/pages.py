"""Generated, translatable pages for plotmark.ae.

  /valuation/ and /price-check/ (+ /ar/ /ru/ /zh/ versions) with the email-gated report
  /market-pulse/ (+ dated archive pages, + /ar/ /ru/ /zh/ latest)
  /ar/ /ru/ /zh/ landing pages

Everything is built from the weekly DLD data (valuation data + market-data/history.json),
so all languages stay in sync. Interface text lives in i18n.py.
"""
import datetime as dt
import html
import json
import os
import re
import urllib.parse

from i18n import LANGS, META, S, t, fdate, area_tr, AR_AREAS

SITE = 'https://plotmark.ae'
PATHS = {'home': '/', 'valuation': '/valuation/', 'price-check': '/price-check/', 'rent-check': '/rent-check/', 'market-pulse': '/market-pulse/'}
FORMSPREE = 'https://formspree.io/f/xvkadeey'
CRM_URL = 'https://xkyxwfdgnkvmmwanegax.supabase.co'
CRM_KEY = 'sb_publishable_haAnDdVKW9zlIZZa32TQHw_lWCAjMmF'  # public, add-only through submit_website_lead


def url(lang, page):
    p = PATHS[page]
    return (META[lang]['prefix'] + p) if lang != 'en' else p


def esc(s):
    return html.escape(str(s), quote=True)


def aed(n):
    return 'AED ' + f'{round(n):,}'


def aed_short(n):
    return f'AED {n / 1e9:.1f}bn' if n >= 1e9 else (f'AED {n / 1e6:.2f}M'.replace('.00M', 'M') if n >= 1e6 else aed(n))


# ------------------------------------------------------------------ shared CSS
CSS = '''
.v-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:22px;align-items:start}
.v-card{background:rgba(255,255,255,.86);border-radius:28px;padding:clamp(20px,3vw,32px);box-shadow:0 18px 50px rgba(47,42,37,.06)}
.v-card h2{font-size:clamp(1.3rem,2.2vw,1.7rem);letter-spacing:-.035em;margin:0 0 4px}
.v-card .sub{color:var(--muted);font-size:14px;margin:0 0 18px}
.vf{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.vf label{display:flex;flex-direction:column;gap:6px;font-size:13px;font-weight:600;color:var(--charcoal)}
.vf .full{grid-column:1/-1}
.vf input,.vf select,.vf textarea{font:inherit;font-weight:400;font-size:15.5px;padding:13px 14px;border:1px solid var(--line);border-radius:14px;background:#fff;color:var(--charcoal);width:100%}
.vf textarea{min-height:110px;resize:vertical}
.vf input:focus,.vf select:focus,.vf textarea:focus{outline:2px solid var(--saffron);outline-offset:1px}
.lbl{font-size:13px;font-weight:600}
.seg2{display:flex;gap:6px;flex-wrap:wrap;margin-top:6px}
.seg2 button{font:inherit;font-size:14px;padding:10px 14px;border-radius:999px;border:1px solid var(--line);background:#fff;cursor:pointer;color:var(--charcoal)}
.seg2 button[aria-pressed=true]{background:var(--charcoal);color:var(--paper);border-color:var(--charcoal)}
.v-est .range{font-size:clamp(1.9rem,4vw,2.8rem);font-weight:800;letter-spacing:-.045em;line-height:1.05;margin:6px 0 4px}
.v-est .mid{font-size:15px;color:var(--muted)}
.v-bar{position:relative;height:10px;border-radius:6px;background:linear-gradient(90deg,#EDE7DF,#D2C5B3 35%,#E8A33D 50%,#D2C5B3 65%,#EDE7DF);margin:18px 0 6px}
.v-bar i{position:absolute;top:-5px;width:4px;height:20px;border-radius:2px;background:var(--charcoal);left:50%}
.v-scale,.pc-scale{display:flex;justify-content:space-between;font-size:12px;color:var(--muted)}
.v-facts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:20px 0 0;padding:0}
.v-facts div{background:var(--paper);border-radius:16px;padding:12px 14px}
.v-facts dt{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--saffron-text);font-weight:600}
.v-facts dd{margin:4px 0 0;font-weight:700;font-size:15.5px}
.v-basis{font-size:13px;color:var(--muted);margin:14px 0 0;line-height:1.6}
.mfaq-list{display:grid;gap:10px}.mfaq{background:rgba(255,255,255,.6);border:1px solid var(--line);border-radius:16px;padding:16px 20px}
.mfaq summary{cursor:pointer;font-weight:700;font-size:16px;list-style:none}.mfaq summary::-webkit-details-marker{display:none}
.mfaq summary::after{content:"+";float:right;color:var(--saffron);font-weight:400}.mfaq[open] summary::after{content:"–"}
.mfaq p{margin:10px 0 0;color:var(--muted);line-height:1.65}
.v-conf{display:inline-block;margin-inline-start:8px;padding:3px 10px;border-radius:999px;font-size:11px;letter-spacing:.04em;text-transform:none;font-weight:600;vertical-align:1px}
.v-conf-high{background:#E6F0E4;color:#2F5D2A}.v-conf-medium{background:#F6EBD6;color:#7A5413}.v-conf-low{background:#EFE9E4;color:#6B6159}
.v-acc{color:var(--ink);opacity:.8}
.v-fh{padding:10px 14px;border-radius:12px;background:rgba(232,163,61,.10);color:var(--ink)}
.v-for{margin:0 0 12px;padding:10px 14px;border-radius:12px;background:rgba(47,42,37,.05);font-size:13.5px;font-weight:600}
.v-comps{margin-top:22px;padding-top:18px;border-top:1px solid var(--line)}
.v-comps .eyebrow{margin:0 0 10px}
.v-comps-t{overflow-x:auto}
.v-comps table{width:100%;border-collapse:collapse;font-size:13px}
.v-comps th{text-align:start;font-weight:600;color:var(--muted);font-size:11.5px;letter-spacing:.03em;padding:8px 8px 8px 0;border-bottom:1px solid var(--line);white-space:nowrap}
.v-comps td{padding:9px 8px 9px 0;border-bottom:1px solid var(--line);white-space:nowrap}
.v-comps tbody tr:last-child td{border-bottom:0}
.v-comps td.cb{white-space:normal;max-width:220px}
.v-comps td.cf{color:var(--muted)}
.v-comps th:last-child,.v-comps td:last-child{padding-inline-end:0}
@media (max-width:640px){
  .v-comps thead{display:none}.v-comps table,.v-comps tbody{display:block;width:100%}
  .v-comps tr{display:grid;grid-template-columns:1fr auto;gap:2px 12px;padding:10px 0;border-bottom:1px solid var(--line)}
  .v-comps tbody tr:last-child{border-bottom:0}
  .v-comps td{border:0;padding:0;white-space:normal}
  .v-comps td.cb{grid-column:1;grid-row:1;font-weight:700;max-width:none}
  .v-comps td.cd{grid-column:2;grid-row:1;color:var(--muted);font-size:12px;text-align:end}
  .v-comps td.cs{grid-column:1;grid-row:2;color:var(--muted)}
  .v-comps td.cp{grid-column:2;grid-row:2;font-weight:600;text-align:end}
  .v-comps td.cf{grid-column:2;grid-row:3;font-size:12px;text-align:end}
}
.v-empty{color:var(--muted);font-size:15px;line-height:1.7}
.v-lead{margin-top:22px;padding-top:20px;border-top:1px solid var(--line)}
.v-lead h3{font-size:17px;margin:0 0 4px;letter-spacing:-.02em}
.v-lead p{font-size:14px;color:var(--muted);margin:0 0 14px}
.v-note{font-size:13.5px;min-height:1.2em;color:var(--muted)}
.v-thanks{background:var(--paper);border-radius:16px;padding:16px;font-size:15px}
.method{font-size:13.5px;color:var(--muted);line-height:1.7;max-width:56rem}
.method a{color:var(--charcoal)}
.pc-verdict{font-size:clamp(1.6rem,3.4vw,2.3rem);font-weight:800;letter-spacing:-.045em;line-height:1.1;margin:6px 0 6px}
.v-low,.v-mid{color:#3D7A55}.v-high{color:#A86E12}.v-top{color:#B0463A}
.pc-say{font-size:15px;color:var(--charcoal);margin:0}
.pc-gauge{position:relative;height:12px;border-radius:7px;margin:22px 0 6px;background:linear-gradient(90deg,#CFE3D6 0%,#E3EFE7 30%,#F3EBDD 50%,#F6E1C2 70%,#F2D2CC 100%)}
.pc-gauge .q{position:absolute;top:-4px;width:2px;height:20px;background:rgba(47,42,37,.25)}
.pc-gauge .me{position:absolute;top:-9px;width:30px;height:30px;margin-left:-15px;border-radius:50%;background:var(--charcoal);border:4px solid #fff;box-shadow:0 4px 12px rgba(47,42,37,.25)}
.v-bar,.pc-gauge,.v-scale,.pc-scale{direction:ltr}
.rep-cta{margin-top:18px;display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.rep-box{margin-top:14px;background:var(--paper);border-radius:18px;padding:16px}
.rep-box p{font-size:13.5px;color:var(--muted);margin:0 0 12px}
#report{display:none;position:fixed;inset:0;z-index:100;background:rgba(47,42,37,.45);overflow:auto;padding:24px 12px}
#report.on{display:block}
.rep-page{max-width:820px;margin:0 auto;background:#fff;border-radius:18px;padding:clamp(22px,4vw,44px);color:#2F2A25;font-size:14px;line-height:1.6}
.rep-head{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;border-bottom:2px solid #2F2A25;padding-bottom:14px;margin-bottom:18px}
.rep-head .wm{font-weight:800;font-size:24px;letter-spacing:-.04em}.rep-head .wm i{display:inline-block;width:7px;height:7px;background:#E8A33D;margin-left:1px}
.rep-head small{display:block;color:#776C61;font-size:12px}
.rep-page h1{font-size:24px;letter-spacing:-.03em;margin:0}
.rep-page h2{font-size:14px;text-transform:uppercase;letter-spacing:.1em;color:#94590C;margin:22px 0 8px}
.rep-page table{width:100%;border-collapse:collapse;font-size:13px}
.rep-page th,.rep-page td{text-align:start;padding:7px 8px;border-bottom:1px solid #E7DED3}
.rep-page th{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:#776C61}
.rep-big{font-size:28px;font-weight:800;letter-spacing:-.03em}
.rep-note{font-size:11.5px;color:#776C61;margin-top:22px;border-top:1px solid #E7DED3;padding-top:12px}
.rep-actions{display:flex;gap:10px;justify-content:flex-end;max-width:820px;margin:0 auto 12px}
@media print{body>*:not(#report){display:none!important}#report{display:block!important;position:static;background:none;padding:0}.rep-actions{display:none}.rep-page{border-radius:0;padding:0;max-width:none}}
.langs a{text-decoration:none;margin:0 3px}.langs a[aria-current]{font-weight:700;text-decoration:underline}
.pp-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px}
.pp-card{background:rgba(255,255,255,.86);border-radius:22px;padding:20px 22px;box-shadow:0 12px 36px rgba(47,42,37,.05)}
.pp-card h3{font-size:15px;margin:0 0 10px;letter-spacing:-.01em}
.pp-card ol{margin:0;padding-inline-start:20px;font-size:14.5px}
.pp-card li{padding:3px 0}.pp-card li b{font-weight:700}
.pp-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin:0 0 18px}
.pp-stats div{background:rgba(255,255,255,.86);border-radius:18px;padding:14px 16px}
.pp-stats dt{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--saffron-text);font-weight:600}
.pp-stats dd{margin:6px 0 0;font-size:clamp(1.25rem,2.2vw,1.6rem);font-weight:800;letter-spacing:-.03em}
.pp-stats small{display:block;font-size:12px;color:var(--muted);font-weight:400}
.up{color:#3D7A55}.down{color:#B0463A}
.pp-take{background:var(--charcoal);color:var(--paper);border-radius:24px;padding:clamp(20px,3vw,30px);margin:0 0 18px}
.pp-take .eyebrow{color:var(--saffron)}
.pp-take ul{margin:10px 0 0;padding-inline-start:20px;font-size:16px;line-height:1.7}
.pp-take small{display:block;margin-top:12px;opacity:.7;font-size:12.5px}
.pp-table{overflow-x:auto;background:rgba(255,255,255,.86);border-radius:22px;padding:8px 14px}
.pp-table table{width:100%;border-collapse:collapse;font-size:14px}
.pp-table th,.pp-table td{text-align:start;padding:10px 8px;border-bottom:1px solid var(--line);white-space:nowrap}
.pp-table th{font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);font-weight:600}
.pp-arch{display:flex;flex-wrap:wrap;gap:8px}
.pp-arch a{font-size:13.5px;padding:7px 12px;border-radius:999px;background:rgba(255,255,255,.86);color:var(--charcoal);text-decoration:none}
.l-tools{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}
.l-tool{display:block;background:rgba(255,255,255,.86);border-radius:24px;padding:22px 24px;text-decoration:none;color:var(--charcoal);box-shadow:0 12px 36px rgba(47,42,37,.05)}
.l-tool h3{font-size:19px;margin:0 0 6px}.l-tool p{margin:0;color:var(--muted);font-size:14.5px}.l-tool span{display:inline-block;margin-top:12px;font-weight:600;color:var(--saffron-text)}
.l-list{margin:0;padding-inline-start:20px;font-size:16px;line-height:1.9}
.l-why{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px}
.l-why div{background:rgba(255,255,255,.86);border-radius:22px;padding:20px 22px}.l-why h3{font-size:17px;margin:0 0 6px}.l-why p{margin:0;color:var(--muted);font-size:14.5px}
/* alignment and spacing: one rhythm for every generated page */
.v-grid{align-items:stretch;gap:20px}
.vf input,.vf select{height:52px}
.vf>div:not(.full){display:flex;flex-direction:column;gap:6px}
.vf label,.vf .lbl{line-height:1.5}
.vf>div:not(.full) .seg2{margin-top:0}
.vf>div:not(.full) .seg2 button{height:52px}
.pp-take{margin:0 0 16px}
.pp-stats{gap:16px;margin:0 0 16px}
.pp-stats div{display:flex;flex-direction:column;justify-content:space-between;gap:8px;padding:16px 18px}
.pp-stats dt{line-height:1.45}
.pp-stats dd{margin:0}
.pp-grid,.l-tools{gap:16px}
.pp-card{padding:20px 22px}
.pp-card li .v{white-space:nowrap}
.pp-table{padding:6px 22px}
.pp-table th,.pp-table td{padding:12px 10px}
.pp-table th:first-child,.pp-table td:first-child{padding-inline-start:0}
.pp-table th:last-child,.pp-table td:last-child{padding-inline-end:0}
.pp-table tbody tr:last-child td{border-bottom:0}
.sec-h{margin:40px 0 14px!important}
.sec-gap{margin:32px 0 0}
.pp-table+.method,.sec-note{margin-top:14px}
.sec-note{margin-top:32px}
@media (max-width:640px){
  .pp-table{padding:4px 18px}
  .pp-table table,.pp-table tbody,.pp-table tr,.pp-table td{display:block;width:100%}
  .pp-table thead{display:none}
  .pp-table tr{padding:12px 0;border-bottom:1px solid var(--line)}
  .pp-table tbody tr:last-child{border-bottom:0}
  .pp-table td{padding:3px 0!important;border:0;white-space:normal;text-align:end;overflow:hidden}
  .pp-table td::before{content:attr(data-label);float:left;margin-inline-end:12px;color:var(--muted);font-size:12px;line-height:1.9;text-align:start}
  [dir=rtl] .pp-table td::before{float:right}
  .pp-table td:first-child{font-weight:700;font-size:15px;padding-bottom:6px!important;text-align:start}
  .pp-table td:first-child::before{content:none}
  .pp-stats{grid-template-columns:1fr 1fr;gap:12px}
  .pp-grid,.l-tools{gap:12px}
}
@media (max-width:900px){.v-grid{grid-template-columns:1fr}}
@media (max-width:560px){.vf{grid-template-columns:1fr}.v-facts{grid-template-columns:1fr 1fr}}
html[lang=ar] body{font-family:'IBM Plex Sans Arabic',Sora,Tahoma,sans-serif}
html[lang=zh-Hans] body{font-family:Sora,'PingFang SC','Microsoft YaHei','Noto Sans SC',sans-serif}
html[lang=ru] body{font-family:Sora,'Segoe UI',Roboto,Arial,sans-serif}
html[lang=ar] h1,html[lang=ar] h2,html[lang=ar] h3,html[lang=ar] .display,html[lang=ar] .range,html[lang=ar] .pc-verdict,html[lang=ar] .eyebrow,
html[lang=zh-Hans] h1,html[lang=zh-Hans] h2,html[lang=zh-Hans] h3,html[lang=zh-Hans] .display,html[lang=zh-Hans] .eyebrow{letter-spacing:0}
html[dir=rtl] .crumbs,html[dir=rtl] .lead,html[dir=rtl] .method{text-align:right}
'''


# ------------------------------------------------------------------ page shell
_SHELL = {}


def _parts():
    if not _SHELL:
        src = open('insights/index.html').read()
        head_tpl = src[:src.index('</head>')]
        body = src[src.index('</head>'):]
        _SHELL.update(
            head=head_tpl,
            defs=re.search(r'<svg width="0" height="0".*?</svg>\n', body, flags=re.S).group(0),
            header=re.search(r'<header class="site">.*?</header>', body, flags=re.S).group(0),
            footer=re.search(r'<footer class="site">.*?</footer>', body, flags=re.S).group(0),
            menu_js=re.search(r"<script>\n\(function\(\)\{\n  var t=document.getElementById\('menu-toggle'\).*?</script>", body, flags=re.S).group(0))
    return _SHELL


def langs_bar(lang, page):
    out = []
    for L in LANGS:
        target = url(L, page) if page in PATHS else url(L, 'home')
        cur = ' aria-current="true"' if L == lang else ''
        out.append(f'<a href="{target}" hreflang="{META[L]["hl"]}" lang="{META[L]["hl"]}"{cur}>{esc(META[L]["short"])}</a>')
    return '<span class="langs">' + ' · '.join(out) + '</span>'


def shell(lang, page, title, desc, path, ld, extra_css='', og_title=None):
    p = _parts()
    head = p['head']
    m = META[lang]
    head = head.replace('<html lang="en" class="no-js">', f'<html lang="{m["hl"]}" dir="{m["dir"]}" class="no-js">')
    head = re.sub(r'<title>.*?</title>', f'<title>{esc(title)}</title>', head, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">', head)
    head = head.replace(f'{SITE}/insights/"', f'{SITE}{path}"')
    og = og_title or title
    for prop in ('og:title', 'twitter:title'):
        attr = 'property' if prop.startswith('og') else 'name'
        head = re.sub(rf'<meta {attr}="{prop}" content="[^"]*">', f'<meta {attr}="{prop}" content="{esc(og)}">', head)
    for prop in ('og:description', 'twitter:description'):
        attr = 'property' if prop.startswith('og') else 'name'
        head = re.sub(rf'<meta {attr}="{prop}" content="[^"]*">', f'<meta {attr}="{prop}" content="{esc(desc)}">', head)
    head = re.sub(r'<meta property="og:locale" content="[^"]*">', f'<meta property="og:locale" content="{m["og"]}">', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\n', '', head, flags=re.S)
    head = re.sub(r'<style>(.*?)</style>', lambda mm: '<style>' + mm.group(1) + CSS + extra_css + '</style>', head, flags=re.S)
    alts = ''
    if page in PATHS:
        alts = ''.join(f'<link rel="alternate" hreflang="{META[L]["hl"]}" href="{SITE}{url(L, page)}">\n' for L in LANGS)
        alts += f'<link rel="alternate" hreflang="x-default" href="{SITE}{url("en", page)}">\n'
    fonts = '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@300;400;600;700&display=swap" rel="stylesheet">\n' if lang == 'ar' else ''
    ldt = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld)
    head = head.replace('<link rel="preconnect" href="https://fonts.googleapis.com">', alts + ldt + fonts + '<link rel="preconnect" href="https://fonts.googleapis.com">', 1)

    topbar = (f'<div class="topbar">\n  <div class="wrap">\n    <span>{esc(t(lang, "topbar_legal"))}</span>\n'
              f'    <span>{langs_bar(lang, page)} · <a href="mailto:enquiries@plotmark.ae">enquiries@plotmark.ae</a> · {esc(t(lang, "address"))}</span>\n  </div>\n</div>\n')
    if lang == 'en':
        header = p['header'].replace(' aria-current="page"', '')
        if page in ('valuation',):
            header = header.replace('<a href="/valuation/">', '<a href="/valuation/" aria-current="page">', 1)
        footer = p['footer']
    else:
        pre = m['prefix']
        nav = [(url(lang, 'valuation'), t(lang, 'nav_valuation'), page == 'valuation'),
               (url(lang, 'price-check'), t(lang, 'nav_check'), page == 'price-check'),
               (url(lang, 'rent-check'), t(lang, 'nav_rent'), page == 'rent-check'),
               (url(lang, 'market-pulse'), t(lang, 'nav_pulse'), page == 'market-pulse'),
               ('/', t(lang, 'nav_english'), False)]
        cur = ' aria-current="page"'
        links = '\n      '.join(f'<a href="{h}"{cur if c else ""}>{esc(n)}</a>' for h, n, c in nav)
        header = re.sub(r'<div class="links" id="navlinks">.*?</div>',
                        f'<div class="links" id="navlinks">\n      {links}\n      <a class="btn btn-ink" href="{pre}/#contact">{esc(t(lang, "nav_contact"))}</a>\n    </div>',
                        p['header'], flags=re.S)
        header = header.replace('<a class="brand" href="/"', f'<a class="brand" href="{pre}/"')
        tools = ''.join(f'<li><a href="{url(lang, k)}">{esc(t(lang, n))}</a></li>' for k, n in (('valuation', 'nav_valuation'), ('price-check', 'nav_check'), ('rent-check', 'nav_rent'), ('market-pulse', 'nav_pulse')))
        footer = f'''<footer class="site">
  <div class="wrap">
    <div class="fgrid">
      <div>
        <a class="brand" href="{pre}/" aria-label="plotmark." style="margin-bottom:18px">
          <svg class="tile" viewBox="0 0 34 34" aria-hidden="true"><rect x="1" y="1" width="32" height="32" rx="7" fill="#2F2A25"/><use href="#pin" fill="#E8A33D"/></svg>
          <svg class="wordmark" fill="#2F2A25" aria-hidden="true"><use href="#wm" width="100%" height="100%"/></svg>
        </a>
        <p style="max-width:24rem">{esc(t(lang, "footer_about"))}</p>
      </div>
      <div><h4>{esc(t(lang, "footer_tools"))}</h4><ul>{tools}<li><a href="/">{esc(t(lang, "nav_english"))}</a></li></ul></div>
      <div><h4>{esc(t(lang, "footer_contact"))}</h4><ul><li><a href="mailto:enquiries@plotmark.ae">enquiries@plotmark.ae</a></li><li><a href="https://www.linkedin.com/company/145578488/" rel="noopener me" target="_blank">LinkedIn</a></li><li><a href="https://www.instagram.com/plotmark.ae/" rel="noopener me" target="_blank">Instagram</a></li><li>{esc(t(lang, "address"))}</li><li>{langs_bar(lang, page)}</li></ul></div>
    </div>
    <div class="legal"><span>{esc(t(lang, "rights"))}</span><span>{esc(t(lang, "licence_line"))}</span></div>
  </div>
</footer>'''
    top = head + '</head>\n<body>\n\n' + p['defs'] + topbar + '\n' + header + '\n\n'
    bottom = '\n\n' + footer + '\n\n' + p['menu_js'] + '\n</body>\n</html>\n'
    return top, bottom


_SKIP = re.compile(r'(<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)', re.S)

def localise_numbers(html_text, lang):
    """Number style per language in visible text only (not in scripts, styles or tags)."""
    if lang not in ('ar', 'ru', 'zh'):
        return html_text
    def fix(txt):
        if lang == 'zh':   # 95.4bn -> 954亿
            txt = re.sub(r'AED (\d+(?:\.\d+)?)bn', lambda m: f'AED {float(m.group(1)) * 10:,.0f}亿', txt)
            return txt
        if lang == 'ar':   # Gulf style: amount first, then the currency word (1,959 درهم; 95.2 مليار درهم)
            txt = re.sub(r'AED (\d+(?:\.\d+)?)bn', r'\1 مليار درهم', txt)
            return re.sub(r'AED (\d[\d,]*(?:\.\d+)?)', r'\1 درهم', txt)
        txt = re.sub(r'AED (\d+(?:\.\d+)?)bn', r'AED \1 млрд', txt)
        txt = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '\u00a0', txt)   # 33,678 -> 33 678
        txt = re.sub(r'(?<=\d)\.(?=\d)', ',', txt)                  # 10.4% -> 10,4%
        return txt
    return ''.join(part if _SKIP.fullmatch(part) else fix(part) for part in _SKIP.split(html_text))


def label_cells(html_text):
    """Copy each table's header names onto its cells as data-label (phones show tables as stacked rows)."""
    def one(m):
        tbl = m.group(0)
        heads = [re.sub(r'<[^>]+>', '', h).strip() for h in re.findall(r'<th\b[^>]*>(.*?)</th>', tbl, re.S)]
        if not heads: return tbl
        def row(r):
            i = [0]
            def cell(c):
                k = i[0]; i[0] += 1
                lab = html.escape(heads[k], quote=True) if k < len(heads) else ''
                return c.group(0) if 'data-label' in c.group(0) else f'<td data-label="{lab}"' + c.group(1)
            return re.sub(r'<td\b([^>]*)', cell, r.group(0))
        return re.sub(r'<tr\b.*?</tr>', row, tbl, flags=re.S)
    return re.sub(r'<div class="pp-table">.*?</table>', one, html_text, flags=re.S)


def write(path, content):
    path = path.lstrip('/')
    lang = path.split('/')[0]
    content = localise_numbers(content, lang)
    if 'advisor.js' not in content and '</body>' in content:
        content = content.replace('</body>', '<script src="/advisor.js" defer></script>\n</body>', 1)
    content = label_cells(content)
    full = os.path.join(path, 'index.html') if path else 'index.html'
    os.makedirs(os.path.dirname(full) or '.', exist_ok=True)
    open(full, 'w').write(content)


# ------------------------------------------------------------------ tool pages (valuation / price check)
TOOL_JS = r'''
function rentFor(a,st,sz){var r=a.r[st.type+'|'+st.beds];if(r)return r;var y=a.r[st.type+'|any'];return y&&y.psf&&sz?{med:Math.round(y.psf*sz/1000)*1000,n:y.n}:null}
(function(){
  var D=JSON.parse(document.getElementById('vdata').textContent||'null'),T=JSON.parse(document.getElementById('tdata').textContent),MODE=document.body.getAttribute('data-mode')||document.getElementById('v-out').getAttribute('data-mode');
  var CRM_URL=T._crm,CRM_KEY=T._key,FORM=T._form,$=function(s){return document.querySelector(s)};
  var st={type:'Apartment',beds:'2',status:'ready'},last=null;
  var LG=document.documentElement.lang||'en',LOC=LG.indexOf('ru')===0?'ru-RU':'en-US';
  function nf(n){return Math.round(n).toLocaleString(LOC)}
  function dec(v,d){var s=v.toFixed(d);return LOC==='ru-RU'?s.replace('.',','):s}
  var AR=LG.indexOf('ar')===0;
  function aed(n){return AR?nf(n)+' درهم':'AED '+nf(n)}
  function short(n){
    if(LG.indexOf('zh')===0)return 'AED '+(n>=1e8?dec(n/1e8,2).replace(/\.?0+$/,'')+'亿':nf(n/1e4)+'万');
    var M={ar:[' مليون',' ألف'],ru:[' млн',' тыс.']}[LG.slice(0,2)]||['M','K'];
    if(AR)return (n>=1e6?dec(n/1e6,2).replace(/[.,]?0+$/,'')+M[0]:nf(n/1e3)+M[1])+' درهم';
    return n>=1e6?'AED '+dec(n/1e6,2).replace(/[.,]?0+$/,'')+M[0]:'AED '+nf(n/1e3)+M[1]}
  function fd(s){var p=String(s).slice(0,10).split('-');return T.date_fmt.replace('{d}',+p[2]).replace('{m}',T.months[+p[1]-1]).replace('{y}',p[0])}
  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
  function f(s,o){return String(s).replace(/\{(\w+)\}/g,function(m,k){return o[k]!=null?o[k]:m})}
  function num(v){return +String(v||'').replace(/[^\d.]/g,'')}
  function bedsLabel(b){return b==='Studio'?T.studio:f(T.beds_n,{n:b})}
  function typeWord(t){return t==='Villa'?T.villas_word:T.apartments_word}
  var ok=D&&D.areas&&D.areas.length&&!D.fallback;
  if(!ok){$('#v-out').innerHTML='<p class="v-empty">'+T.refreshing+'</p>'}
  else{
    var sel=$('#v-area'),pop=[],rest=[];
    D.areas.forEach(function(a,i){(a.label.indexOf('(')>0||i<12?pop:rest).push(a)});
    rest.sort(function(a,b){return a.label.localeCompare(b.label)});
    function AL(a){return (T._areas&&T._areas[(a.label||'').toLowerCase()])||a.label}
    function opts(l){return l.filter(function(a){return MODE==='rent'?(a.rm||Object.keys(a.r).length):MODE==='check'?!a.ro:true}).map(function(a){return '<option value="'+esc(a.name)+'">'+esc(AL(a)+(a.ro&&MODE==='value'?T.ro_suffix:''))+'</option>'}).join('')}
    sel.innerHTML='<option value="">'+esc(T.choose_community)+'</option><optgroup label="'+esc(T.most_traded)+'">'+opts(pop)+'</optgroup><optgroup label="'+esc(T.all_az)+'">'+opts(rest)+'</optgroup>';
    try{var qa=new URLSearchParams(location.search).get('area');if(qa){sel.value=qa;if(sel.value===qa)setTimeout(function(){sel.dispatchEvent(new Event('input'))},0)}}catch(e){}
  }
  document.querySelectorAll('.seg2').forEach(function(g){g.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;
    g.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});st[g.dataset.k]=b.dataset.v;calc()})});
  ['#v-area','#v-size','#v-price','#v-bld','#v-rent'].forEach(function(s){var e=$(s);if(e){e.addEventListener('input',calc);e.addEventListener('change',calc)}});
  function pick(a){
    var b=st.beds,t=st.type,s=st.status,g=a.g,sim=f(T.similar_beds,{beds:bedsLabel(b),type:typeWord(t)}),all=f(T.all_type,{type:typeWord(t)});
    var tries=[[t,b,s,sim],[t,b,'all',sim+T.any_status],[t,'any',s,all],[t,'any','all',all+T.any_status]];
    for(var i=0;i<tries.length;i++){var k=tries[i][0]+'|'+tries[i][1]+'|'+tries[i][2];if(g[k])return {q:g[k],what:tries[i][3],exact:i===0}}
    return null;
  }
  var DET={};
  function detail(a,cb){
    if(!a||!a.slug){cb(null);return}
    if(DET[a.slug]!==undefined){cb(DET[a.slug]);return}
    DET[a.slug]=null;
    fetch('/valuation/areas/'+a.slug+'.json').then(function(r){return r.ok?r.json():null}).catch(function(){return null}).then(function(d){DET[a.slug]=d||{};fillBld(a);cb(DET[a.slug])});
  }
  function fillBld(a){
    var dl=$('#v-bld-list');if(!dl)return;var d=a&&DET[a.slug];
    if(!d||!d.projects){dl.innerHTML='';return}
    var names=Object.keys(d.projects).filter(function(p){return d.projects[p].k===st.type}).sort(function(x,y){return d.projects[y].n-d.projects[x].n});
    dl.innerHTML=names.slice(0,400).map(function(p){return '<option value="'+esc(p.replace(/ \((Apartment|Villa)\)$/,''))+'">'}).join('');
  }
  function curModel(a){
    if(!a.m)return null;
    var k=st.type,keys=[k+'|'+st.beds+'|'+st.status,k+'|'+st.beds+'|all',k+'|any|'+st.status,k+'|any|all'];
    for(var i=0;i<keys.length;i++)if(a.m[keys[i]])return {m:a.m[keys[i]],exact:i===0,beds:i<2};
    return null;
  }
  function est(a,sz){
    var d=DET[a.slug],bn=(($('#v-bld')||{}).value||'').trim().toUpperCase(),pj=null,cm=curModel(a);
    if(d&&d.projects&&bn){for(var p in d.projects){var e0=d.projects[p],pn=p.replace(/ \((Apartment|Villa)\)$/,'').toUpperCase();if(pn===bn&&e0.k===st.type){var sub=e0.s&&e0.s[st.status],off=e0.off||0,use=(sub&&sub.n>=3)?sub:((e0.n>=3&&((st.status==='offplan'&&off>=0.8)||(st.status==='ready'&&off<=0.2)))?e0:null);if(use){pj={name:p.replace(/ \((Apartment|Villa)\)$/,''),e:use}}break}}}
    if(pj){var e=pj.e,b=cm?cm.m.b:0.88,mid=e.med*e.size*Math.pow(sz/e.size,b),w=Math.max(.05,Math.min(.25,Math.log(e.p75/Math.max(1,e.p25))/2));
      return {mid:mid,lo:mid*Math.exp(-w),hi:mid*Math.exp(w),how:'building',n:e.n,bld:pj.name,conf:e.n>=5?'high':'medium'}}
    if(cm){var m=cm.m,mid2=Math.exp(m.a+m.b*Math.log(sz));
      return {mid:mid2,lo:mid2*Math.exp(m.lo),hi:mid2*Math.exp(m.hi),how:'model',n:m.n,beds:cm.beds,exact:cm.exact,ytd:!!m.y,conf:(a.w||m.y)?(m.n>=40&&cm.exact?'medium':'low'):(cm.exact&&m.n>=40?'high':(m.n>=20?'medium':'low'))}}
    var g=pick(a);
    if(g){var q=g.q;return {mid:q.med*sz,lo:q.p25*sz,hi:q.p75*sz,how:'group',n:q.n,exact:g.exact,conf:'low',what:g.what}}
    return null;
  }
  function rentEst(a,sz){
    var k=st.type,m=a.rm&&(a.rm[k+'|'+st.beds]||a.rm[k+'|any']);
    if(m&&sz){var mid=Math.exp(m.a+m.b*Math.log(sz));return {med:Math.round(mid/500)*500,lo:mid*Math.exp(m.lo),hi:mid*Math.exp(m.hi),n:m.n}}
    var r=rentFor(a,st,sz);return r?{med:r.med,lo:r.med*0.9,hi:r.med*1.1,n:r.n}:null;
  }
  function whatTxt(e){return e.beds?f(T.similar_beds,{beds:bedsLabel(st.beds),type:typeWord(st.type)}):f(T.all_type,{type:typeWord(st.type)})}
  function basisE(e,a){
    var yt=(a.w||e.ytd)&&D.period_ytd,fr=(yt||(e.how==='building'&&D.period_ytd))?D.period_ytd[0]:D.period_sales[0],to=D.period_sales[1];
    var t=e.how==='building'?f(T.basis_building,{n:nf(e.n),bld:esc(e.bld),from:fd(fr),to:fd(to)}):
      e.how==='model'?f(T.basis_model,{n:nf(e.n),what:whatTxt(e),area:esc(AL(a)),from:fd(fr),to:fd(to)}):
      f(T.basis,{n:nf(e.n),what:e.what,area:esc(AL(a)),from:fd(fr),to:fd(to)})+(e.exact?'':T.wider);
    return t+(yt?f(T.since_jan,{from:fd(D.period_ytd[0])}):'');
  }
  function fhNote(a){var v=a.fh&&typeof a.fh==='object'?a.fh[st.type]:null;return v==='no'?'<p class="v-basis v-fh">'+esc(T.fh_no)+'</p>':a.fh==='mixed'?'<p class="v-basis v-fh">'+esc(T.fh_mixed)+'</p>':''}
  function accLine(){var x=D.accuracy;return x&&x.tested?'<p class="v-basis v-acc">'+f(T.acc_line,{n:nf(x.tested),from:fd(x.from),to:fd(x.to),e:dec(x.median_error,1),w:x.within_10})+'</p>':''}
  function confChip(e){return '<span class="v-conf v-conf-'+e.conf+'">'+esc(T['conf_'+e.conf])+'</span>'}
  function compsHtml(a,sz,bld){
    var d=DET[a.slug];if(!d||!d.comps||!d.comps.length)return '';
    var k=st.type.charAt(0),rows=d.comps.filter(function(c){return c[2]===k});
    var same=rows.filter(function(c){return c[3]===st.beds}),one=same.length>=3;if(one)rows=same;
    var B=(bld||'').toUpperCase(),S=st.status==='offplan'?'o':'r';
    rows=rows.map(function(c){return [Math.abs(Math.log(c[4]/sz))+(B&&c[1].toUpperCase()===B?-2:0)+(c[6]===S?0:0.25),c]})
      .sort(function(x,y){return x[0]-y[0]}).slice(0,6).map(function(x){return x[1]}).sort(function(x,y){return x[0]<y[0]?1:-1});
    if(!rows.length)return '';
    var what=one?f(T.similar_beds,{beds:bedsLabel(st.beds),type:typeWord(st.type)}):typeWord(st.type);
    function sd(s){var p=String(s).slice(0,10).split('-');if(p.length<3)return '';var mo=T.months[+p[1]-1]||'';if(LG==='en'||LG.indexOf('ru')===0)mo=mo.slice(0,3);return T.date_fmt.replace('{d}',+p[2]).replace('{m}',mo).replace('{y}',p[0].slice(2))}
    return '<div class="v-comps"><p class="eyebrow">'+esc(T.comps_h)+f(T.comps_for,{what:esc(what)})+'</p><div class="v-comps-t"><table><thead><tr><th>'+esc(T.c_date)+'</th><th>'+esc(T.c_bld)+'</th><th>'+esc(T.c_size)+'</th><th>'+esc(T.c_price)+'</th><th>'+esc(T.c_psf)+'</th></tr></thead><tbody>'+
      rows.map(function(c){return '<tr><td class="cd">'+(c[0]?sd(c[0]):'')+'</td><td class="cb">'+esc(c[1]||'–')+(one||c[3]==='any'?'':' · '+esc(bedsLabel(c[3])))+'</td><td class="cs">'+nf(c[4])+' sq ft</td><td class="cp">'+aed(c[5])+'</td><td class="cf">'+aed(c[5]/c[4])+' / sq ft</td></tr>'}).join('')+
      '</tbody></table></div><p class="v-basis">'+esc(T.comps_note)+'</p></div>';
  }
  function setFor(txt){var e=$('#v-for');if(e){e.textContent=txt?f(T.for_line,{what:txt}):'';e.hidden=!txt}}
  function describe(a,sz){return (st.type==='Villa'?T.villa:T.apartment)+', '+bedsLabel(st.beds)+(sz?', '+nf(sz)+' sq ft':'')+', '+a.label}
  var REPORT_BTN='<div class="rep-cta"><button type="button" class="btn btn-line" id="rep-open">'+esc(T.report_btn)+'</button></div><div class="rep-box" id="rep-box" hidden><p>'+esc(T.report_intro)+'</p><form id="rep-form" class="vf" novalidate><label>'+esc(T.full_name)+'<input name="name" autocomplete="name"></label><label>'+esc(T.email)+'<input name="email" type="email" autocomplete="email"></label><div class="full" style="display:flex;gap:12px;align-items:center;flex-wrap:wrap"><button class="btn btn-ink" type="submit">'+esc(T.report_open)+'</button><span class="v-note" id="rep-note"></span></div></form></div>';
  var lastArea=null;
  function calc(){
    if(!ok)return;
    var a=D.areas.filter(function(x){return x.name===$('#v-area').value})[0],size=num($('#v-size').value),out=$('#v-out');
    if(a&&a!==lastArea){lastArea=a;fillBld(a);if(DET[a.slug]===undefined){detail(a,function(){if(lastArea===a)calc()})}}
    setFor(a?describe(a,size>=150?size:0):'');
    if(MODE==='rent'){
      var cur=num($('#v-rent').value);
      if(!a||!size||!cur){out.innerHTML='<p class="v-empty">'+T.r_need+'</p>';last=null;return}
      if(size<150||size>50000){out.innerHTML='<p class="v-empty">'+T.check_size+'</p>';last=null;return}
      var re=rentEst(a,size);if(!re){out.innerHTML='<p class="v-empty">'+f(T.not_enough,{area:esc(AL(a))})+'</p>';last=null;return}
      var gap=(re.med-cur)/re.med,band=gap<=0.10?0:gap<=0.20?5:gap<=0.30?10:gap<=0.40?15:20,pc=Math.round(Math.abs(gap)*100);
      last={a:a,size:size,rent:cur,re:re,band:band,gap:gap};
      out.innerHTML='<div class="v-est"><p class="eyebrow">'+esc(T.r_market)+'</p><p class="range">'+short(re.lo)+' – '+short(re.hi)+'</p><p class="mid">'+esc(T.middle_range)+': <b>'+aed(re.med)+'</b>'+esc(T.per_year)+'</p>'+
        '<dl class="v-facts"><div><dt>'+esc(T.r_yours)+'</dt><dd>'+aed(cur)+'</dd></div><div><dt>'+esc(T.r_vs)+'</dt><dd>'+(gap>=0?f(T.r_below,{p:pc}):f(T.r_above,{p:pc}))+'</dd></div><div><dt>'+esc(T.r_max)+'</dt><dd>'+(band?f(T.r_max_amt,{pct:band,amt:aed(cur*band/100)}):esc(T.r_none))+'</dd></div></dl>'+
        '<p class="v-basis">'+f(T.rent_basis,{n:nf(re.n),area:esc(AL(a)),from:fd(D.period_rents[0]),to:fd(D.period_rents[1])})+'</p>'+
        '<p class="v-basis">'+esc(T.r_rule_note)+'</p><p class="v-basis">'+esc(T.r_official)+' <a href="https://dubailand.gov.ae/en/eservices/rental-index/" rel="noopener">'+esc(T.r_official_link)+'</a>.</p>'+fhNote(a)+'</div>';
      return;
    }
    if(MODE==='value'){
      if(!a){out.innerHTML='<p class="v-empty">'+T.v_need+'</p>';last=null;return}
      var sz=size>=150&&size<=50000?size:null,e=null,gq=pick(a);
      if(!sz){sz=(gq&&gq.q.size)||null}
      if(sz&&!a.ro)e=est(a,sz);
      if(!e){
        var re2=sz?rentEst(a,sz):null;
        if(!re2){out.innerHTML='<p class="v-empty">'+f(T.not_enough,{area:esc(AL(a))})+(size?'':' '+T.v_need)+'</p>';last=null;return}
        last={a:a,size:sz,ro:true,re:re2,lo:re2.lo,hi:re2.hi,mid:re2.med};
        out.innerHTML='<div class="v-est"><p class="eyebrow">'+esc(T.est_rent)+'</p><p class="range">'+short(re2.lo)+' – '+short(re2.hi)+'</p><p class="mid">'+esc(T.middle_range)+': <b>'+aed(re2.med)+'</b>'+esc(T.per_year)+'</p>'+
          '<p class="v-basis">'+esc(T.ro_note)+'</p><p class="v-basis">'+f(T.rent_basis,{n:nf(re2.n),area:esc(AL(a)),from:fd(D.period_rents[0]),to:fd(D.period_rents[1])})+'</p>'+fhNote(a)+'</div>';
        return;
      }
      var r=rentEst(a,sz);
      last={a:a,m:gq,e:e,size:sz,lo:e.lo,hi:e.hi,mid:e.mid,r:r};
      out.innerHTML='<div class="v-est"><p class="eyebrow">'+esc(T.estimated_value)+' '+confChip(e)+'</p><p class="range">'+short(e.lo)+' – '+short(e.hi)+'</p><p class="mid">'+esc(T.middle_range)+': <b>'+aed(e.mid)+'</b>'+(size>=150?'':f(T.for_typical,{size:nf(sz)}))+'</p>'+
        '<div class="v-bar" aria-hidden="true"><i></i></div><div class="v-scale"><span>'+esc(T.lower_q)+'</span><span>'+esc(T.upper_q)+'</span></div>'+
        '<dl class="v-facts"><div><dt>'+esc(T.price_psf)+'</dt><dd>'+aed(e.mid/sz)+'</dd></div><div><dt>'+esc(T.sales_compared)+'</dt><dd>'+nf(e.n)+'</dd></div><div><dt>'+esc(r?T.rent_year:T.typical_size)+'</dt><dd>'+(r?aed(r.med):nf(sz)+' sq ft')+'</dd></div></dl>'+
        (r&&st.status==='ready'?'<p class="v-basis">'+f(T.yield_line,{y:dec(100*r.med/e.mid,1)+'%',rent:aed(r.med),n:nf(r.n),price:aed(e.mid)})+'</p>':'')+
        '<p class="v-basis">'+basisE(e,a)+T.v_range_note+'</p>'+fhNote(a)+accLine()+'</div>'+compsHtml(a,sz,e.bld)+(gq?REPORT_BTN:'');
    }else{
      var price=num($('#v-price').value);
      if(!a||!size||!price){out.innerHTML='<p class="v-empty">'+T.c_need+'</p>';last=null;return}
      if(size<150||size>50000){out.innerHTML='<p class="v-empty">'+T.check_size+'</p>';last=null;return}
      var e3=a.ro?null:est(a,size),gq3=pick(a);
      if(!e3){out.innerHTML='<p class="v-empty">'+f(T.not_enough,{area:esc(AL(a))})+'</p>';last=null;return}
      var psf=price/size,diff=100*(price/e3.mid-1),key=price<e3.lo?'v_low':price<=e3.mid?'v_mid':price<=e3.hi?'v_high':'v_top';
      var lo=e3.lo*0.85,hi=e3.hi*1.15,pos=Math.max(2,Math.min(98,100*(price-lo)/(hi-lo))),r3=rentEst(a,size);
      last={a:a,m:gq3,e:e3,size:size,price:price,psf:psf,diff:diff,key:key,r:r3};
      out.innerHTML='<div class="v-est"><p class="eyebrow">'+esc(T.verdict)+' '+confChip(e3)+'</p><p class="pc-verdict '+key.replace('_','-')+'">'+esc(T[key])+'</p><p class="pc-say">'+esc(T[key+'_say'])+'</p>'+
        '<div class="pc-gauge" aria-hidden="true"><span class="q" style="left:'+100*(e3.lo-lo)/(hi-lo)+'%"></span><span class="q" style="left:'+100*(e3.mid-lo)/(hi-lo)+'%"></span><span class="q" style="left:'+100*(e3.hi-lo)/(hi-lo)+'%"></span><span class="me" style="left:'+pos+'%"></span></div><div class="pc-scale"><span>'+esc(T.lower_prices)+'</span><span>'+esc(T.middle_word)+'</span><span>'+esc(T.higher_prices)+'</span></div>'+
        '<dl class="v-facts"><div><dt>'+esc(T.this_psf)+'</dt><dd>'+aed(psf)+'</dd></div><div><dt>'+esc(T.typical_psf)+'</dt><dd>'+aed(e3.mid/size)+'</dd></div><div><dt>'+esc(T.difference)+'</dt><dd>'+(diff>=0?'+':'')+diff.toFixed(0)+'%</dd></div></dl>'+
        '<p class="v-basis">'+f(T.range_line,{lo:short(e3.lo),hi:short(e3.hi),mid:aed(e3.mid)})+(r3&&st.status==='ready'?f(T.yield_at,{rent:aed(r3.med),y:dec(100*r3.med/price,1)+'%'}):'')+'</p>'+
        '<p class="v-basis">'+basisE(e3,a)+'</p>'+fhNote(a)+accLine()+'</div>'+compsHtml(a,size,e3.bld)+(gq3?REPORT_BTN:'');
    }
  }
  calc();
  function lead(name,email,phone,interest,msg){
    var mail=new FormData();mail.append('_subject',T._subject);mail.append('name',name);mail.append('email',email);mail.append('phone',phone||'');mail.append('interest',interest);mail.append('message',msg);mail.append('language',T._lang);
    var p1=fetch(FORM,{method:'POST',body:mail,headers:{'Accept':'application/json'}}).then(function(r){return r.ok}).catch(function(){return false});
    var p2=fetch(CRM_URL+'/rest/v1/rpc/submit_website_lead',{method:'POST',headers:{'Content-Type':'application/json','apikey':CRM_KEY,'Authorization':'Bearer '+CRM_KEY},
      body:JSON.stringify({p_name:name,p_email:email,p_phone:phone||null,p_interest:interest,p_message:msg,p_page:location.pathname})}).then(function(r){return r.ok}).catch(function(){return false});
    return Promise.all([p1,p2]).then(function(r){return r[0]||r[1]});
  }
  function summary(){
    if(!last)return T._mode_label+'.';
    var a=last.a,base=st.type+', '+(st.beds==='Studio'?'studio':st.beds+' bed')+', '+Math.round(last.size)+' sq ft, '+st.status+', '+a.label;
    if(MODE==='rent')return T._mode_label+': '+st.type+', '+(st.beds==='Studio'?'studio':st.beds+' bed')+', '+Math.round(last.size)+' sq ft, '+a.label+'. Current rent '+aed(last.rent)+'; typical '+aed(last.re.med)+' ('+Math.round(last.gap*100)+'% gap; max increase '+last.band+'%).';
    if(last.ro)return T._mode_label+': '+base+'. Rental value '+aed(last.re.med)+' a year (few sales in this area).';
    var how=last.e?(last.e.how==='building'?' Building: '+last.e.bld+'.':'')+' Confidence: '+last.e.conf+'.':'';
    return MODE==='value'?(T._mode_label+': '+base+'. Estimate '+aed(last.lo)+' – '+aed(last.hi)+' (middle '+aed(last.mid)+').'+how):(T._mode_label+': '+base+'. Asking '+aed(last.price)+' ('+aed(last.psf)+'/sq ft vs typical '+aed(last.e?last.e.mid/last.size:last.m.q.med)+'/sq ft, '+(last.diff>=0?'+':'')+last.diff.toFixed(0)+'%).');
  }
  function valid(name,email,note){if(name.length<2||!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)){note.textContent=T.need_name_email;return false}return true}
  // report: email-gated, opens a printable page
  document.addEventListener('click',function(e){
    if(e.target.id==='rep-open'){var b=$('#rep-box');b.hidden=false;b.querySelector('input').focus()}
    if(e.target.id==='rep-close'){$('#report').classList.remove('on')}
    if(e.target.id==='rep-print'){window.print()}
  });
  document.addEventListener('submit',function(e){
    if(e.target.id!=='rep-form')return;e.preventDefault();
    var fdta=new FormData(e.target),name=(fdta.get('name')||'').trim(),email=(fdta.get('email')||'').trim(),note=$('#rep-note');
    if(!valid(name,email,note))return;
    var btn=e.target.querySelector('button');btn.disabled=true;note.textContent=T.sending;
    lead(name,email,'',MODE==='value'?'Sell':(st.status==='offplan'?'Off-plan':'Buy'),'Downloaded report. '+summary()).then(function(){
      buildReport(name);btn.disabled=false;note.textContent=T.report_ready;
    });
  });
  function buildReport(name){
    if(!last)return;var a=last.a,m=last.m,q=m.q,rows='',rrows='',types=[st.type];
    ['Studio','1','2','3','4','5+'].forEach(function(b){['ready','offplan'].forEach(function(s){var g=a.g[st.type+'|'+b+'|'+s];if(g)rows+='<tr><td>'+esc(bedsLabel(b))+'</td><td>'+esc(s==='ready'?T.ready:T.offplan)+'</td><td>'+aed(g.med)+'</td><td>'+aed(g.p25)+' – '+aed(g.p75)+'</td><td>'+g.n+'</td></tr>'})});
    ['Studio','1','2','3','4','5+'].forEach(function(b){var r=a.r[st.type+'|'+b];if(r)rrows+='<tr><td>'+esc(bedsLabel(b))+'</td><td>'+aed(r.med)+'</td><td>'+r.n+'</td></tr>'});
    var today=new Date(),iso=today.getFullYear()+'-'+String(today.getMonth()+1).padStart(2,'0')+'-'+String(today.getDate()).padStart(2,'0');
    var prop='<table><tr><th>'+esc(T.community)+'</th><td>'+esc(a.label)+'</td></tr><tr><th>'+esc(T.type)+'</th><td>'+esc(st.type==='Villa'?T.villa:T.apartment)+'</td></tr><tr><th>'+esc(T.bedrooms)+'</th><td>'+esc(bedsLabel(st.beds))+'</td></tr><tr><th>'+esc(T.size)+'</th><td>'+Math.round(last.size).toLocaleString('en-US')+'</td></tr><tr><th>'+esc(T.status)+'</th><td>'+esc(st.status==='ready'?T.ready:T.offplan)+'</td></tr>'+(MODE==='check'?'<tr><th>'+esc(T.asking_price)+'</th><td>'+aed(last.price)+'</td></tr>':'')+'</table>';
    var res=MODE==='value'?('<p class="rep-big">'+aed(last.lo)+' – '+aed(last.hi)+'</p><p>'+esc(T.middle_range)+': <b>'+aed(last.mid)+'</b> · '+esc(T.price_psf)+': '+aed(last.e?last.mid/last.size:q.med)+'</p>'+(last.e&&last.e.how==='building'?'<p>'+f(T.basis_building,{n:nf(last.e.n),bld:esc(last.e.bld),from:fd(D.period_sales[0]),to:fd(D.period_sales[1])})+'</p>':'')):
      ('<p class="rep-big">'+esc(T[last.key])+'</p><p>'+esc(T[last.key+'_say'])+'</p><p>'+esc(T.this_psf)+': <b>'+aed(last.psf)+'</b> · '+esc(T.typical_psf)+': '+aed(last.e?last.e.mid/last.size:q.med)+' · '+esc(T.difference)+': '+(last.diff>=0?'+':'')+last.diff.toFixed(0)+'%</p><p>'+f(T.range_line,{lo:aed(q.p25*last.size),hi:aed(q.p75*last.size),mid:aed(q.med*last.size)})+'</p>');
    $('#report').innerHTML='<div class="rep-actions"><button class="btn btn-ink" id="rep-print" type="button">'+esc(T.save_pdf)+'</button><button class="btn btn-line" id="rep-close" type="button" style="background:#fff">'+esc(T.close)+'</button></div><div class="rep-page">'+
      '<div class="rep-head"><div><span class="wm">plotmark<i></i></span><small>'+esc(T.report_contact)+'</small></div><div style="text-align:end"><h1>'+esc(MODE==='value'?T.report_title_value:T.report_title_check)+'</h1><small>'+esc(f(T.report_prepared,{name:name,date:fd(iso)}))+'</small></div></div>'+
      '<h2>'+esc(T.report_property)+'</h2>'+prop+'<h2>'+esc(T.report_result)+'</h2>'+res+'<p style="font-size:12.5px;color:#776C61">'+basis(m,a)+'</p>'+
      (rows?'<h2>'+esc(f(T.report_breakdown,{area:AL(a)}))+'</h2><table><tr><th>'+esc(T.col_beds)+'</th><th>'+esc(T.col_status)+'</th><th>'+esc(T.col_psf)+'</th><th>'+esc(T.col_range)+'</th><th>'+esc(T.col_sales)+'</th></tr>'+rows+'</table>':'')+
      (rrows?'<h2>'+esc(f(T.report_rents,{area:AL(a)}))+'</h2><table><tr><th>'+esc(T.col_beds)+'</th><th>'+esc(T.col_rent)+'</th><th>'+esc(T.col_contracts)+'</th></tr>'+rrows+'</table>':'')+
      '<p class="rep-note">'+esc(T.report_method)+'</p></div>';
    $('#report').classList.add('on');$('#report').scrollTop=0;
  }
  // "precise valuation" / "deal sheet" request
  function waNum(v){var w=(v||'').replace(/[^\d+]/g,'').replace(/^\+/,'').replace(/^00/,'');if(/^05\d{8}$/.test(w))w='971'+w.slice(1);return /^[1-9]\d{7,14}$/.test(w)?'+'+w:''}
  var fm=$('#v-form');
  fm.addEventListener('submit',function(e){
    e.preventDefault();var note=$('#v-note'),btn=fm.querySelector('button[type=submit]'),fdta=new FormData(fm);
    if((fdta.get('_gotcha')||'').trim())return;
    var name=(fdta.get('name')||'').trim(),email=(fdta.get('email')||'').trim();
    if(!$('#v-area').value){note.textContent=T.need_area;var ar=$('#v-area');ar.focus();ar.scrollIntoView({behavior:'smooth',block:'center'});return}
    if(!valid(name,email,note))return;
    var wa=waNum(fdta.get('phone'));if(!wa){note.textContent=T.need_wa;fm.querySelector('[name=phone]').focus();return}
    var goal=fdta.get('goal'),interest=MODE==='rent'?(goal==='Let'?'Let':'Rent'):MODE==='value'?(goal==='Let'?'Let':'Sell'):(st.status==='offplan'?'Off-plan':'Buy');
    var msg=(MODE==='rent'?'Rent review request. ':MODE==='value'?'Valuation request. ':'Deal sheet request. ')+summary()+((fdta.get('message')||'').trim()?'\nNotes: '+fdta.get('message').trim():'');
    btn.disabled=true;note.textContent=T.sending;
    lead(name,email,wa,interest,msg+'\nReply on WhatsApp: https://wa.me/'+wa.slice(1)).then(function(ok2){
      if(ok2){fm.outerHTML='<div class="v-thanks">'+(MODE==='value'?T.thanks_value:T.thanks_check)+'</div>'}else{btn.disabled=false;note.textContent=T.send_fail}
    });
  });
})();
'''


def js_strings(lang, mode):
    d = dict(S['en'])
    d.update(S[lang])
    d.update(_crm=CRM_URL, _key=CRM_KEY, _form=FORMSPREE, _lang=META[lang]['name'],
             _subject={'value': 'Valuation', 'check': 'Price check', 'rent': 'Rent check'}[mode] + f' from plotmark.ae ({META[lang]["name"]})',
             _areas=(AR_AREAS if lang == 'ar' else {}),
             _mode_label={'value': 'Valuation', 'check': 'Price check', 'rent': 'Rent check'}[mode] + (f' [{META[lang]["name"]} site]' if lang != 'en' else ''))
    return json.dumps(d, ensure_ascii=False).replace('<', '\\u003c')


def tool_faq(lang, mode, data):
    """English question-and-answer block for the valuation and rent check pages (search engines and AI assistants quote these)."""
    if lang != 'en' or mode not in ('value', 'rent'): return '', None
    acc = (data or {}).get('accuracy') or {}
    if mode == 'value':
        qa = [('How is the Plotmark valuation calculated?',
               'From sales registered with the Dubai Land Department. If you name your building and it has at least 3 recent sales, those come first. Otherwise we use a price curve for your community, home type, bedrooms and ready or off-plan status, fitted to recent sales so that size is taken into account. Unusual prices are removed first.')]
        if acc.get('tested'):
            qa.append(('How accurate is the valuation?',
                       f"Every week we estimate the most recent sales using only earlier data and compare. In the latest test, on {acc['tested']:,} sales registered {fdate(acc['from'], 'en')} to {fdate(acc['to'], 'en')}, half were within {acc['median_error']}% of our estimate and {acc['within_10']}% were within 10%. A formal valuation for a mortgage still needs a RICS valuer."))
        qa += [('Why does my community show rental values only?',
                'Some areas, often non-freehold ones such as Al Manara, where ownership is mainly limited to UAE nationals, have too few sales for a reliable price. There we show what similar homes rent for, from registered Ejari contracts.'),
               ('Can I see the sales behind the estimate?',
                'Yes. Each estimate lists recent registered sales of similar homes in the same community: date, building, size and price. Unit numbers and owner names are never published.')]
    else:
        qa = [('How much can a landlord increase the rent in Dubai?',
               'Under Decree No. 43 of 2013, no increase is allowed if the rent is up to 10% below the average for similar homes; 5% if it is 11–20% below; 10% if 21–30% below; 15% if 31–40% below; and 20% if more than 40% below.'),
              ('How much notice must a landlord give for a rent increase?',
               "At least 90 days before the tenancy contract ends."),
              ('Is this the same as the RERA rental index calculator?',
               "No. The binding figure comes from the Dubai Land Department's Smart Rental Index, which also rates each building. Plotmark's check uses recent registered Ejari contracts for similar homes in the same community, so it is a quick, indicative guide."),
              ('Where does the typical rent come from?',
               'From rental contracts registered with Ejari over the last 30 days, for the same community and home type, adjusted for size.')]
    items = ''.join(f'<details class="mfaq"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in qa)
    sec = f'''<section class="block" style="padding-top:0"><div class="wrap"><h2 class="eyebrow" style="margin-bottom:14px">Questions</h2><div class="mfaq-list">{items}</div></div></section>'''
    ldq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    return sec, ldq


def tool_page(lang, mode, data):
    page = {'value': 'valuation', 'check': 'price-check', 'rent': 'rent-check'}[mode]
    T = lambda k, **kw: t(lang, k, **kw)
    path = url(lang, page)
    if mode == 'rent':
        title = {"en": "Dubai Rent Increase Check: Is Your Rent Fair? | Plotmark"}.get(lang, f'{T("r_eyebrow")} | Plotmark')
        desc = T('meta_r')
        eyebrow, da, db, lead_txt = T('r_eyebrow'), T('r_display_a'), T('r_display_b'), T('r_lead')
    elif mode == 'value':
        title = {"en": "What's My Dubai Property Worth? Instant Valuation | Plotmark"}.get(lang, f'{T("v_eyebrow")} | Plotmark')
        desc = T('meta_v') if 'meta_v' in S[lang] else T('v_lead')
        eyebrow, da, db, lead_txt = T('v_eyebrow'), T('v_display_a'), T('v_display_b'), T('v_lead')
    else:
        title = {"en": 'Is This Dubai Property Price Fair? Price Check | Plotmark'}.get(lang, f'{T("c_eyebrow")} | Plotmark')
        desc = T('meta_c') if 'meta_c' in S[lang] else T('c_lead')
        eyebrow, da, db, lead_txt = T('c_eyebrow'), T('c_display_a'), T('c_display_b'), T('c_lead')
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": eyebrow, "url": SITE + path, "inLanguage": META[lang]['hl'],
           "applicationCategory": "FinanceApplication", "operatingSystem": "Any", "description": desc, "isAccessibleForFree": True,
           "provider": {"@id": SITE + "/#agency"}, "isBasedOn": "https://dubailand.gov.ae/en/open-data/real-estate-data/"},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": T('home_crumb'), "item": SITE + url(lang, 'home')},
              {"@type": "ListItem", "position": 2, "name": eyebrow, "item": SITE + path}]}]
    faq_html, faq_ld = tool_faq(lang, mode, data)
    if faq_ld: ld.append(faq_ld)
    top, bottom = shell(lang, page, title, desc, path, ld)
    upd = T('updated', date=fdate(data['generated_at'], lang)) if data and data.get('generated_at') else ''
    beds = ''.join(f'<button type="button" data-v="{b}" aria-pressed="{"true" if b == "2" else "false"}">{esc(T("studio") if b == "Studio" else b)}</button>' for b in ['Studio', '1', '2', '3', '4', '5+'])
    inputs = f'''<label class="full">{esc(T("community"))}<select id="v-area"><option value="">{esc(T("loading"))}</option></select></label>
        <div class="full"><span class="lbl">{esc(T("type"))}</span><div class="seg2" data-k="type"><button type="button" data-v="Apartment" aria-pressed="true">{esc(T("apartment"))}</button><button type="button" data-v="Villa" aria-pressed="false">{esc(T("villa"))}</button></div></div>
        <div class="full"><span class="lbl">{esc(T("bedrooms"))}</span><div class="seg2" data-k="beds">{beds}</div></div>
        <label>{esc(T("size"))}<input id="v-size" inputmode="numeric" placeholder="{esc(T("size_ph"))}"></label>'''
    bld = f'''<label class="full">{esc(T("building_opt2"))}<input id="v-bld" list="v-bld-list" autocomplete="off" placeholder="{esc(T("building_ph2"))}"><datalist id="v-bld-list"></datalist></label>'''
    status = f'''<div class="{"full" if mode == "check" else ""}"><span class="lbl">{esc(T("status"))}</span><div class="seg2" data-k="status"><button type="button" data-v="ready" aria-pressed="true">{esc(T("ready"))}</button><button type="button" data-v="offplan" aria-pressed="false">{esc(T("offplan"))}</button></div></div>'''
    if mode == 'rent':
        left = f'''<h2>{esc(T("looking_rent"))}</h2><p class="sub">{esc(T("rent_details"))}</p><div class="vf">{inputs}
        <label>{esc(T("current_rent"))}<input id="v-rent" inputmode="numeric" placeholder="{esc(T("rent_ph"))}"></label></div>'''
        need = T('r_need')
        form_h, form_p = T('r_form_h'), T('r_form_p')
        extra = f'''<label>{esc(T("r_who"))}<select name="goal"><option value="Rent">{esc(T("tenant"))}</option><option value="Let">{esc(T("landlord"))}</option></select></label>
          <label class="full">{esc(T("building_opt"))}<input name="message" placeholder="{esc(T("building_ph"))}"></label>'''
        btn = T('r_btn')
        how_h, how_p = T('how_rent_h'), T('how_rent_p')
        cross = f'<a href="{url(lang, "valuation")}">{esc(T("renting_instead"))}</a>.'
    elif mode == 'value':
        left = f'<h2>{esc(T("your_property"))}</h2><p class="sub">{esc(T("four_details"))}</p><div class="vf">{inputs}{status}{bld}</div>'
        need = T('v_need')
        form_h, form_p = T('precise_h'), T('precise_p')
        extra = f'''<label>{esc(T("thinking_of"))}<select name="goal"><option value="Sell">{esc(T("selling"))}</option><option value="Let">{esc(T("letting"))}</option><option value="Value">{esc(T("just_value"))}</option></select></label>
          <label class="full">{esc(T("building_opt"))}<input name="message" placeholder="{esc(T("building_ph"))}"></label>'''
        btn = T('request_btn')
        how_h, how_p = T('how_made_h'), T('how_made_p')
        cross = f'<a href="{url(lang, "price-check")}">{esc(T("buying_instead"))}</a>.'
    else:
        left = f'''<h2>{esc(T("looking_at"))}</h2><p class="sub">{esc(T("copy_details"))}</p><div class="vf">{inputs}
        <label>{esc(T("asking_price"))}<input id="v-price" inputmode="numeric" placeholder="{esc(T("price_ph"))}"></label>{status}{bld}</div>'''
        need = T('c_need')
        form_h, form_p = T('full_picture_h'), T('full_picture_p')
        extra = f'<label class="full">{esc(T("listing_opt"))}<input name="message" placeholder="{esc(T("listing_ph"))}"></label>'
        btn = T('deal_btn')
        how_h, how_p = T('how_check_h'), T('how_check_p')
        cross = f'<a href="{url(lang, "valuation")}">{esc(T("selling_instead"))}</a>.'
    dot = '<span style="color:var(--saffron)">?</span>' if lang in ('en', 'ru') else ('<span style="color:var(--saffron)">؟</span>' if lang == 'ar' else '<span style="color:var(--saffron)">？</span>')
    main = f'''<main id="top">
<div class="wrap crumbs"><a href="{url(lang, "home")}">{esc(T("home_crumb"))}</a> / {esc(eyebrow)}</div>
<section class="m-hero" aria-labelledby="v-title">
  <div class="wrap">
    <h1 class="eyebrow" id="v-title">{esc(eyebrow)}</h1>
    <p class="display">{esc(da)} <span class="l">{esc(db)}</span>{dot}</p>
    <p class="lead">{esc(lead_txt)}</p>
  </div>
</section>
<section class="block" style="padding-top:0">
  <div class="wrap v-grid">
    <div class="v-card">{left}</div>
    <div class="v-card" aria-live="polite">
      <div id="v-out" data-mode="{mode}"><p class="v-empty">{esc(need)}</p></div>
      <div class="v-lead">
        <h3>{esc(form_h)}</h3><p>{esc(form_p)}</p>
        <p class="v-for" id="v-for" hidden></p>
        <form id="v-form" class="vf" novalidate>
          <p hidden><label>-<input type="text" name="_gotcha" tabindex="-1" autocomplete="off"></label></p>
          <label>{esc(T("full_name"))}<input name="name" autocomplete="name" required></label>
          <label>{esc(T("email"))}<input name="email" type="email" autocomplete="email" required></label>
          <label>{esc(T("phone_opt"))}<input name="phone" type="tel" autocomplete="tel" inputmode="tel" dir="ltr" required placeholder="+971 50 123 4567"></label>
          {extra}
          <div class="full" style="display:flex;flex-wrap:wrap;align-items:center;gap:14px"><button class="btn btn-ink" type="submit">{esc(btn)}</button><span class="v-note" id="v-note" role="status"></span></div>
        </form>
      </div>
    </div>
  </div>
</section>
<section class="block" style="padding-top:0">
  <div class="wrap">
    <h2 class="eyebrow" style="margin-bottom:14px">{esc(how_h)}</h2>
    <p class="method">{esc(how_p)} <a href="https://dubailand.gov.ae/en/open-data/real-estate-data/" rel="noopener">{esc(T("dld_open_data"))}</a>. {esc(upd)} {cross}</p>
  </div>
</section>
{faq_html}
</main>
<div id="report" role="dialog" aria-modal="true"></div>
<script type="application/json" id="vdata">{json.dumps(data or None, separators=(",", ":")).replace("<", "\\u003c")}</script>
<script type="application/json" id="tdata">{js_strings(lang, mode)}</script>
<script>{TOOL_JS}</script>'''
    write(path, top + main + bottom)


# ------------------------------------------------------------------ market pulse
def area_label(name):
    try:
        from fetch import label
        return label(name)
    except Exception:
        return name


def pulse_facts(weeks, i):
    """Everything the Market Pulse page shows for week i, derived from history.json only."""
    w = weeks[i]
    prev = weeks[i - 1] if i > 0 else None
    areas = []
    for name, a in (w.get('areas') or {}).items():
        y1 = a.get('apt_yield') or ((a['apt1_rent'] / a['apt1_price'] * 100) if a.get('apt1_rent') and a.get('apt1_price') else None)
        areas.append({'name': name, 'label': area_label(name), 'sales': a.get('sales', 0), 'psf': a.get('apt_psf'), 'y1': y1})
    active = [a for a in areas if a['psf'] and a['sales'] >= 30]
    return {
        'w': w, 'prev': prev,
        'most': sorted(areas, key=lambda a: -a['sales'])[:5],
        'yields': sorted([a for a in areas if a['y1'] and 2 <= a['y1'] <= 15 and a['sales'] >= 30], key=lambda a: -a['y1'])[:5],
        'cheap': sorted(active, key=lambda a: a['psf'])[:5],
        'pricey': sorted(active, key=lambda a: -a['psf'])[:5],
    }


def pct_change(new, old):
    return (100 * (new - old) / old) if new and old else None


def takes(F, lang):
    T = lambda k, **kw: t(lang, k, **kw)
    d = F['w']['dubai']
    out = [T('t_offplan', pct=d['offplan_share'], n=f"{d['sales_count']:,}")]
    if F['most']:
        out.append(T('t_most', area=esc(area_tr(F['most'][0]['label'], lang)), n=f"{F['most'][0]['sales']:,}"))
    if F['yields']:
        out.append(T('t_yield', area=esc(area_tr(F['yields'][0]['label'], lang)), y=f"{F['yields'][0]['y1']:.1f}"))
    if F['cheap']:
        out.append(T('t_cheap', area=esc(area_tr(F['cheap'][0]['label'], lang)), psf=aed(F['cheap'][0]['psf'])))
    if F['prev']:
        c = pct_change(d['median_psf_units'], F['prev']['dubai'].get('median_psf_units'))
        if c is None or abs(c) < 0.5:
            out.append(T('t_wow_flat', psf=aed(d['median_psf_units'])))
        else:
            out.append(T('t_wow_up' if c > 0 else 't_wow_down', psf=aed(d['median_psf_units']), pct=f'{abs(c):.1f}'))
    else:
        out.append(T('t_first'))
    months = [m for m in (F['w'].get('months') or []) if not m.get('partial') and m['month'] < F['w']['date'][:7]]  # skip the unfinished current month
    if len(months) >= 2 and months[-2]['sales']:
        c = pct_change(months[-1]['sales'], months[-2]['sales'])
        mname = lambda m: t(lang, 'months_in' if 'months_in' in S[lang] else 'months')[int(m['month'][5:7]) - 1]
        out.append(T('t_month', m1=mname(months[-1]), n1=f"{months[-1]['sales']:,}", pct=f'{abs(c):.0f}', dir=T('more') if c >= 0 else T('fewer'), m0=mname(months[-2])))
    return out


def pulse_page(lang, weeks, i, archive=False):
    T = lambda k, **kw: t(lang, k, **kw)
    F = pulse_facts(weeks, i)
    w, prev = F['w'], F['prev']
    d = w['dubai']
    date_txt = fdate(w['date'], lang)
    path = f'/market-pulse/{w["date"]}/' if archive else url(lang, 'market-pulse')
    sep = t(lang, 'title_sep') if 'title_sep' in S[lang] else ': '
    title = f'{T("p_eyebrow")}{sep}{T("p_title", date=date_txt)} | Plotmark'
    desc = T('meta_p') if 'meta_p' in S[lang] else T('p_lead')
    desc = (f'{T("p_title", date=date_txt)}。' + desc.replace('迪拜房地产市场每周周报：', '迪拜房地产市场数据，', 1)) if lang == 'zh' else f'{T("p_title", date=date_txt)}{sep}{desc}'   # each week's page gets its own description
    if len(desc) > 160: desc = desc[:157].rsplit(' ', 1)[0] + '…'
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": f'{T("p_eyebrow")}{sep}{T("p_title", date=date_txt)}', "description": desc,
           "datePublished": w['date'], "dateModified": w['date'], "inLanguage": META[lang]['hl'], "author": {"@type": "Organization", "name": "Plotmark Real Estate", "url": SITE + "/"},
           "publisher": {"@id": SITE + "/#agency"}, "mainEntityOfPage": SITE + path, "isBasedOn": "https://dubailand.gov.ae/en/open-data/real-estate-data/",
           "image": SITE + "/og-image.png", "about": [{"@type": "Place", "name": "Dubai"}, "Dubai property market"]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": T('home_crumb'), "item": SITE + url(lang, 'home')},
              {"@type": "ListItem", "position": 2, "name": T('p_eyebrow'), "item": SITE + url(lang, 'market-pulse')}]}]
    top, bottom = shell(lang, 'market-pulse' if not archive else 'pulse-archive', title, desc, path, ld)

    def chg(key):
        if not prev: return ''
        c = pct_change(d.get(key), prev['dubai'].get(key))
        if c is None: return ''
        cls = 'up' if c >= 0 else 'down'
        return f'<small class="{cls}">{esc(T("vs_prev", chg=("+" if c >= 0 else "") + f"{c:.1f}%"))}</small>'
    stats = f'''<dl class="pp-stats">
  <div><dt>{esc(T("st_sales"))}</dt><dd>{d["sales_count"]:,}</dd>{chg("sales_count")}</div>
  <div><dt>{esc(T("st_value"))}</dt><dd>{aed_short(d["sales_value"])}</dd>{chg("sales_value")}</div>
  <div><dt>{esc(T("st_offplan"))}</dt><dd>{d["offplan_share"]}%</dd></div>
  <div><dt>{esc(T("st_psf"))}</dt><dd>{aed(d["median_psf_units"])}</dd>{chg("median_psf_units")}</div>
  <div><dt>{esc(T("st_rent"))}</dt><dd>{aed(d["median_rent_flats"])}</dd>{chg("median_rent_flats")}</div>
</dl>'''
    tk = ''.join(f'<li>{x}</li>' for x in takes(F, lang))

    def lst(items, fmt):
        return '<ol>' + ''.join(f'<li><b>{esc(area_tr(a["label"], lang))}</b> <span class="v">· {fmt(a)}</span></li>' for a in items) + '</ol>' if items else '<p class="v-empty">–</p>'
    cards = f'''<div class="pp-grid">
  <div class="pp-card"><h3>{esc(T("p_most_traded"))}</h3>{lst(F["most"], lambda a: f"{a['sales']:,}")}</div>
  <div class="pp-card"><h3>{esc(T("p_yields"))}</h3>{lst(F["yields"], lambda a: f"{a['y1']:.1f}%")}</div>
  <div class="pp-card"><h3>{esc(T("p_cheapest"))}</h3>{lst(F["cheap"], lambda a: aed(a["psf"]))}</div>
  <div class="pp-card"><h3>{esc(T("p_priciest"))}</h3>{lst(F["pricey"], lambda a: aed(a["psf"]))}</div>
</div>'''
    rows = ''
    for name, c in (w.get('communities') or {}).items():
        pc = prev and prev.get('communities', {}).get(name, {}).get('psf')
        ch = pct_change(c.get('psf'), pc) if pc else None
        chs = f'<span class="{"up" if ch >= 0 else "down"}">{"+" if ch >= 0 else ""}{ch:.1f}%</span>' if ch is not None else '–'
        nm = f'<a href="{community_slug(name)}">{esc(name)}</a>' if lang == 'en' and name in BLURBS else esc(area_tr(name, lang))
        rows += f'<tr><td>{nm}</td><td>{(c.get("sales") or 0):,}</td><td>{aed(c["psf"]) if c.get("psf") else "–"}</td><td>{aed(c["rent_flat"]) if c.get("rent_flat") else "–"}</td><td>{chs}</td></tr>'
    table = f'''<div class="pp-table"><table><thead><tr><th>{esc(T("col_area"))}</th><th>{esc(T("col_sales90"))}</th><th>{esc(T("col_psf_short"))}</th><th>{esc(T("col_rentflat"))}</th><th>{esc(T("col_change"))}</th></tr></thead><tbody>{rows}</tbody></table></div>'''
    arch = ''
    if lang == 'en' and len(weeks) > 1:
        arch = '<h2 class="eyebrow sec-h">' + esc(T('p_archive')) + '</h2><div class="pp-arch">' + ''.join(
            f'<a href="/market-pulse/{x["date"]}/">{esc(fdate(x["date"], lang))}</a>' for x in reversed(weeks) if x['date'] != w['date']) + '</div>'
    main = f'''<main id="top">
<div class="wrap crumbs"><a href="{url(lang, "home")}">{esc(T("home_crumb"))}</a> / {esc(T("p_eyebrow"))}</div>
<section class="m-hero">
  <div class="wrap">
    <h1 class="eyebrow">{esc(T("p_eyebrow"))}</h1>
    <p class="display"><time datetime="{w["date"]}">{esc(T("p_title", date=date_txt))}</time></p>
    <p class="lead">{esc(T("p_lead"))}</p>
  </div>
</section>
<section class="block" style="padding-top:0"><div class="wrap">
  <div class="pp-take"><p class="eyebrow">{esc(T("p_take"))}</p><ul>{tk}</ul><small>{esc(T("p_take_note"))}</small></div>
  {stats}
  {cards}
  <h2 class="eyebrow sec-h">{esc(T("p_comm"))}</h2>
  {table}
  {arch}
  <p class="method sec-note">{esc(T("p_method"))} <a href="https://dubailand.gov.ae/en/open-data/real-estate-data/" rel="noopener">{esc(T("dld_open_data"))}</a>.</p>
  <p class="method">{esc(T("p_tools"))} <a href="{url(lang, "valuation")}">{esc(T("nav_valuation"))}</a> · <a href="{url(lang, "price-check")}">{esc(T("nav_check"))}</a></p>
</div></section>
</main>'''
    write(path, top + main + bottom)


# ------------------------------------------------------------------ landing pages (ar / ru / zh)
CONTACT_JS = r'''
(function(){
  function waNum(v){var w=(v||'').replace(/[^\d+]/g,'').replace(/^\+/,'').replace(/^00/,'');if(/^05\d{8}$/.test(w))w='971'+w.slice(1);return /^[1-9]\d{7,14}$/.test(w)?'+'+w:''}
  var T=JSON.parse(document.getElementById('tdata').textContent),f=document.getElementById('l-form');
  f.addEventListener('submit',function(e){
    e.preventDefault();var fd=new FormData(f),note=document.getElementById('l-note'),btn=f.querySelector('button[type=submit]');
    if((fd.get('_gotcha')||'').trim())return;
    var name=(fd.get('name')||'').trim(),email=(fd.get('email')||'').trim();
    if(name.length<2||!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)){note.textContent=T.need_name_email;return}
    var wa=waNum(fd.get('phone'));if(!wa){note.textContent=T.need_wa;f.querySelector('[name=phone]').focus();return}
    var sel=f.querySelector('[name=interest]'),label=sel.options[sel.selectedIndex].text,crm=sel.value,msg='['+T._lang+' site] '+label+((fd.get('message')||'').trim()?'\n'+fd.get('message').trim():'')+'\nReply on WhatsApp: https://wa.me/'+wa.slice(1);
    btn.disabled=true;note.textContent=T.sending;
    var mail=new FormData();mail.append('_subject','Enquiry from plotmark.ae ('+T._lang+')');mail.append('name',name);mail.append('email',email);mail.append('phone',wa);mail.append('interest',label);mail.append('message',msg);
    var p1=fetch(T._form,{method:'POST',body:mail,headers:{'Accept':'application/json'}}).then(function(r){return r.ok}).catch(function(){return false});
    var p2=fetch(T._crm+'/rest/v1/rpc/submit_website_lead',{method:'POST',headers:{'Content-Type':'application/json','apikey':T._key,'Authorization':'Bearer '+T._key},body:JSON.stringify({p_name:name,p_email:email,p_phone:wa,p_interest:crm||null,p_message:msg,p_page:location.pathname})}).then(function(r){return r.ok}).catch(function(){return false});
    Promise.all([p1,p2]).then(function(r){if(r[0]||r[1]){f.outerHTML='<div class="v-thanks">'+T.thanks_contact+'</div>'}else{btn.disabled=false;note.textContent=T.send_fail}});
  });
})();
'''


def landing_page(lang, weeks):
    T = lambda k, **kw: t(lang, k, **kw)
    path = url(lang, 'home')
    brand = 'بلوت مارك للعقارات' if lang == 'ar' else 'Plotmark Real Estate'
    title = f'{brand} | {T("meta_lt") if "meta_lt" in S[lang] else T("l_eyebrow").replace("بلوت مارك للعقارات · ", "")}'
    desc = T('meta_l') if 'meta_l' in S[lang] else T('l_lead')
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": SITE + path, "inLanguage": META[lang]['hl'], "about": {"@id": SITE + "/#agency"}, "description": desc,
           "isPartOf": {"@id": SITE + "/#website"}, "dateModified": (weeks[-1]['date'] if weeks else None)}]
    top, bottom = shell(lang, 'home', title, desc, path, ld)
    market = ''
    if weeks:
        d = weeks[-1]['dubai']
        market = f'''<section class="block" style="padding-top:0"><div class="wrap">
  <h2 class="eyebrow" style="margin-bottom:6px">{esc(T("l_market_h"))}</h2>
  <dl class="pp-stats">
    <div><dt>{esc(T("st_sales"))}</dt><dd>{d["sales_count"]:,}</dd></div>
    <div><dt>{esc(T("st_value"))}</dt><dd>{aed_short(d["sales_value"])}</dd></div>
    <div><dt>{esc(T("st_offplan"))}</dt><dd>{d["offplan_share"]}%</dd></div>
    <div><dt>{esc(T("st_psf"))}</dt><dd>{aed(d["median_psf_units"])}</dd></div>
    <div><dt>{esc(T("st_rent"))}</dt><dd>{aed(d["median_rent_flats"])}</dd></div>
  </dl>
  <p class="method" style="font-size:12px;margin:10px 0 0">{esc(T("l_market_src", date=fdate(weeks[-1]["date"], lang)))}</p>
</div></section>'''
    tools = ''.join(f'<a class="l-tool" href="{url(lang, k)}"><h3>{esc(T(a))}</h3><p>{esc(T(b))}</p><span>→</span></a>'
                    for k, a, b in (('valuation', 'l_tool_value_t', 'l_tool_value_p'), ('price-check', 'l_tool_check_t', 'l_tool_check_p'), ('rent-check', 'l_tool_rent_t', 'l_tool_rent_p'), ('market-pulse', 'l_tool_pulse_t', 'l_tool_pulse_p')))
    svc = ''.join(f'<li>{esc(x)}</li>' for x in T('l_svc'))
    why = ''.join(f'<div><h3>{esc(a)}</h3><p>{esc(b)}</p></div>' for a, b in T('l_why'))
    opts = ''.join(f'<option value="{v}">{esc(T(k))}</option>' for k, v in (('int_buy', 'Buy'), ('int_off', 'Off-plan'), ('int_rent', 'Rent'), ('int_sell', 'Sell'), ('int_let', 'Let'), ('int_egypt', ''), ('int_other', '')))
    strings = dict(S['en']); strings.update(S[lang]); strings.update(_crm=CRM_URL, _key=CRM_KEY, _form=FORMSPREE, _lang=META[lang]['name'])
    main = f'''<main id="top">
<section class="m-hero">
  <div class="wrap">
    <h1 class="eyebrow">{esc(T("l_eyebrow"))}</h1>
    <p class="display">{esc(T("l_display_a"))}<br><span class="l">{esc(T("l_display_b"))}</span><span style="color:var(--saffron)">.</span></p>
    <p class="lead">{esc(T("l_lead"))}</p>
    <div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:22px"><a class="btn btn-ink" href="{url(lang, "valuation")}">{esc(T("l_tool_value_t"))}</a><a class="btn btn-line" href="{url(lang, "price-check")}">{esc(T("l_tool_check_t"))}</a></div>
  </div>
</section>
{market}
<section class="block" style="padding-top:0"><div class="wrap">
  <h2 class="eyebrow" style="margin-bottom:14px">{esc(T("l_tools_h"))}</h2><div class="l-tools">{tools}</div>
</div></section>
<section class="block" style="padding-top:0"><div class="wrap v-grid">
  <div class="v-card"><h2>{esc(T("l_services_h"))}</h2><ul class="l-list">{svc}</ul></div>
  <div><h2 style="font-size:clamp(1.4rem,2.6vw,2rem);margin:0 0 16px">{esc(T("l_why_h"))}</h2><div class="l-why">{why}</div></div>
</div></section>
<section class="block" style="padding-top:0" id="contact"><div class="wrap">
  <div class="v-card" style="max-width:760px">
    <h2>{esc(T("l_contact_h"))}</h2><p class="sub">{esc(T("l_contact_p"))}</p>
    <form id="l-form" class="vf" novalidate>
      <p hidden><label>-<input type="text" name="_gotcha" tabindex="-1" autocomplete="off"></label></p>
      <label>{esc(T("full_name"))}<input name="name" autocomplete="name" required></label>
      <label>{esc(T("email"))}<input name="email" type="email" autocomplete="email" required></label>
      <label>{esc(T("phone_opt"))}<input name="phone" type="tel" autocomplete="tel" inputmode="tel" dir="ltr" required placeholder="+971 50 123 4567"></label>
      <label>{esc(T("interest"))}<select name="interest">{opts}</select></label>
      <label class="full">{esc(T("message"))}<textarea name="message"></textarea></label>
      <div class="full" style="display:flex;flex-wrap:wrap;align-items:center;gap:14px"><button class="btn btn-ink" type="submit">{esc(T("send"))}</button><span class="v-note" id="l-note" role="status"></span></div>
    </form>
  </div>
</div></section>
</main>
<script type="application/json" id="tdata">{json.dumps(strings, ensure_ascii=False).replace("<", "\\u003c")}</script>
<script>{CONTACT_JS}</script>'''
    write(path, top + main + bottom)


# ------------------------------------------------------------------ build everything
def build_all(vdata):
    try:
        hist = json.load(open('market-data/history.json'))
        weeks = sorted(hist.get('weeks', []), key=lambda w: w['date'])
    except Exception as e:
        print('no history for market pulse:', e)
        weeks = []
    built = []
    for lang in LANGS:
        for mode in ('value', 'check', 'rent'):
            try:
                tool_page(lang, mode, vdata); built.append(url(lang, {'value': 'valuation', 'check': 'price-check', 'rent': 'rent-check'}[mode]))
            except Exception as e:
                print(f'{lang} {mode} page skipped:', e)
        if weeks:
            try:
                pulse_page(lang, weeks, len(weeks) - 1); built.append(url(lang, 'market-pulse'))
            except Exception as e:
                print(f'{lang} market pulse skipped:', e)
        if lang != 'en':
            try:
                landing_page(lang, weeks); built.append(url(lang, 'home'))
            except Exception as e:
                print(f'{lang} landing skipped:', e)
    for i, w in enumerate(weeks):
        try:
            pulse_page('en', weeks, i, archive=True)
        except Exception as e:
            print('archive week skipped:', w.get('date'), e)
    print('generated pages:', ' '.join(built), f'+ {len(weeks)} archive week(s)')
    return weeks


# ====================== Community pages (/dubai-marina/ …), English, rebuilt every week ======================
BLURBS = {
    'Dubai Marina': 'Waterfront apartments around the marina, next to JBR beach. Popular with tenants and investors.',
    'Palm Jumeirah': 'Beachfront apartments and villas on the island, at the prime end of the market.',
    'Jumeirah Village Circle': 'Apartments and townhouses with strong rental demand and regular off-plan launches.',
    'Dubai Hills Estate': 'Master-planned villas, townhouses and apartments around a golf course and central park.',
    'Downtown Dubai': 'Apartments around Burj Khalifa and Dubai Mall, both ready and off-plan.',
    'Business Bay': 'Apartments along Dubai Canal, next to Downtown Dubai.',
    'Dubai Creek Harbour': 'A waterfront master community on Dubai Creek with many new launches.',
    'Dubai South': 'An emerging district near Al Maktoum International Airport, mostly off-plan.',
}
COMMUNITY_ORDER = list(BLURBS)


def community_slug(name):
    return '/' + re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-') + '/'


def _find_area(vdata, name):
    for a in (vdata or {}).get('areas') or []:
        if a.get('label') == name or a.get('name', '').upper() == name.upper():
            return a
    return None


def _hist_row(week, name):
    for k, row in (week.get('areas') or {}).items():
        if k.upper() == name.upper() or area_label(k) == name:
            return row
    return None


def community_pages(data, vdata, weeks):
    comms = {c['name']: c for c in (data or {}).get('communities') or []}
    areas = (vdata or {}).get('areas') or []
    by_sales = sorted(areas, key=lambda a: -a.get('sales', 0))
    psf_of = lambda a: (a['g'].get('Apartment|any|all') or {}).get('med')
    by_psf = sorted([a for a in areas if psf_of(a) and a['g']['Apartment|any|all']['n'] >= 30], key=lambda a: -psf_of(a))
    upd = (vdata or {}).get('generated_at', '')[:10] or (data or {}).get('generated_at', '')[:10]
    built = []
    for name in COMMUNITY_ORDER:
        a, c = _find_area(vdata, name), comms.get(name)
        if not a or not c:
            print('community page skipped (no data):', name); continue
        try:
            _community_page(name, a, c, weeks, upd, by_sales, by_psf, vdata)
            built.append(community_slug(name))
        except Exception as e:
            print('community page failed:', name, e)
    print('community pages:', ' '.join(built))
    return built


def _community_page(name, a, c, weeks, upd, by_sales, by_psf, vdata):
    g, r = a['g'], a.get('r') or {}
    path = community_slug(name)
    date_txt = fdate(upd, 'en')
    apt, vil = g.get('Apartment|any|all'), g.get('Villa|any|all')
    ready, off = g.get('Apartment|any|ready'), g.get('Apartment|any|offplan')
    total_home = sum((g.get(f'{k}|any|all') or {}).get('n', 0) for k in ('Apartment', 'Villa'))
    off_n = sum((g.get(f'{k}|any|offplan') or {}).get('n', 0) for k in ('Apartment', 'Villa'))
    off_share = round(100 * off_n / total_home) if total_home else None
    ra = r.get('Apartment|any') or {}
    yld = None
    if ra.get('psf') and ra.get('n', 0) >= 10:
        base = ready if ready and ready['n'] >= 10 else apt
        if base: yld = 100 * ra['psf'] / base['med']
    rank_s = next((i + 1 for i, x in enumerate(by_sales) if x is a), None)
    rank_p = next((i + 1 for i, x in enumerate(by_psf) if x is a), None)
    w_prev = None
    if weeks and len(weeks) > 1:
        cur, prv = _hist_row(weeks[-1], name), _hist_row(weeks[-2], name)
        if cur and prv and cur.get('apt_psf') and prv.get('apt_psf'):
            w_prev = pct_change(cur['apt_psf'], prv['apt_psf'])

    # ---- plain-language reading
    take = [f'<b>{c["sales"]:,}</b> property sales were registered in {esc(name)} in the last 90 days, '
            f'{total_home:,} of them homes' + (f'; {off_share}% of home sales were off-plan.' if off_share is not None else '.')]
    if apt:
        take.append(f'Apartments sold at a median <b>{aed(apt["med"])} per sq ft</b>; the middle half of sales ranged from {aed(apt["p25"])} to {aed(apt["p75"])}.')
    if ready and off and ready['n'] >= 10 and off['n'] >= 10:
        take.append(f'Ready apartments sold at {aed(ready["med"])}/sq ft and off-plan at {aed(off["med"])}/sq ft '
                    f'(different buildings, so not a like-for-like premium).')
    if ra.get('med'):
        take.append(f'Median annual rent for apartments: <b>{aed(ra["med"])}</b> ({ra["n"]:,} Ejari contracts)' +
                    (f', a gross yield of about <b>{yld:.1f}%</b>.' if yld else '.'))
    if rank_s:
        take.append(f'{esc(name)} ranks #{rank_s} of {len(by_sales)} Dubai areas by home sales' +
                    (f' and #{rank_p} of {len(by_psf)} by apartment price per sq ft.' if rank_p else '.'))
    if w_prev is not None:
        take.append(f'Apartment price per sq ft moved {"+" if w_prev >= 0 else ""}{w_prev:.1f}% against last week.')

    stats = '<dl class="pp-stats">' + ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in [
        ('Sales, last 90 days', f'{c["sales"]:,}'),
        ('Apartment price / sq ft', aed(apt['med']) if apt else '–'),
        ('Villa price / sq ft', aed(vil['med']) if vil and vil['n'] >= 10 else None),
        ('Apartment rent / year', aed(ra['med']) if ra.get('med') else '–'),
        ('Gross yield, apartments', f'{yld:.1f}%' if yld else '–'),
        ('Off-plan share of homes', f'{off_share}%' if off_share is not None else '–')] if v) + '</dl>'

    # ---- prices by bedrooms
    def rent_for(kind, beds, size):
        x = r.get(f'{kind}|{beds}')
        if x and x.get('n', 0) >= 5: return aed(x['med'])
        y = r.get(f'{kind}|any')
        if y and y.get('psf') and size: return aed(round(y['psf'] * size / 1000) * 1000) + ' <small>est.</small>'
        return '–'
    rows, faq_1bed = '', None
    for kind in ('Apartment', 'Villa'):
        for b in ('Studio', '1', '2', '3', '4', '5+'):
            x = g.get(f'{kind}|{b}|all')
            if not x or x['n'] < 10: continue
            bl = 'Studio' if b == 'Studio' else f'{b} bed'
            rows += (f'<tr><td>{kind}, {bl}</td><td>{x["n"]:,}</td><td>{aed(x["price"])}</td>'
                     f'<td>{aed(x["p25"])} – {aed(x["p75"])}</td><td>{x["size"]:,} sq ft</td><td>{rent_for(kind, b, x["size"])}</td></tr>')
            if kind == 'Apartment' and b == '1': faq_1bed = x
    table = ('<div class="pp-table"><table><thead><tr><th>Home</th><th>Sales (90 days)</th><th>Typical price</th>'
             '<th>Price / sq ft, middle half</th><th>Typical size</th><th>Annual rent</th></tr></thead><tbody>' + rows + '</tbody></table></div>') if rows else ''

    # ---- questions people ask (also marked up for search and AI assistants)
    faq = []
    if apt:
        faq.append((f'What is the average price per sq ft in {name}?',
                    f'Apartments in {name} sold at a median of {aed(apt["med"])} per sq ft over the last 90 days '
                    f'({apt["n"]:,} registered sales), with the middle half between {aed(apt["p25"])} and {aed(apt["p75"])}. '
                    f'Source: Dubai Land Department, as of {date_txt}.'))
    if yld:
        faq.append((f'What is the rental yield in {name}?',
                    f'The gross rental yield for apartments in {name} is about {yld:.1f}%: median annual rent per sq ft from '
                    f'{ra["n"]:,} recent Ejari contracts divided by the median sale price per sq ft. Net yield is lower after service charges and costs.'))
    if faq_1bed:
        faq.append((f'How much does a 1-bedroom apartment cost in {name}?',
                    f'A typical 1-bedroom apartment in {name} sold for about {aed(faq_1bed["price"])} '
                    f'(about {faq_1bed["size"]:,} sq ft) in the last 90 days, based on {faq_1bed["n"]:,} registered sales.'))
    faq.append((f'How many properties were sold in {name} recently?',
                f'{c["sales"]:,} property sales were registered in {name} in the last 90 days, including {total_home:,} homes' +
                (f', of which {off_share}% were off-plan.' if off_share is not None else '.')))
    faq_html = ''.join(f'<div class="pp-card"><h3>{esc(q)}</h3><p style="margin:0;font-size:14.5px">{esc(ans)}</p></div>' for q, ans in faq)

    others = ' · '.join(f'<a href="{community_slug(n)}">{esc(n)}</a>' for n in COMMUNITY_ORDER if n != name)
    q = urllib.parse.quote(a['name'])
    title = f'{name} Property Prices & Rents | Plotmark'
    if len(title) > 60: title = f'{name} Prices & Rents | Plotmark'
    desc = (f'{name} prices per sq ft, rents and yields from Dubai Land Department sales, updated weekly.'
            + (f' Apartments: median {aed(apt["med"])}/sq ft.' if apt else ''))
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": SITE + path, "description": desc, "inLanguage": "en",
           "dateModified": upd, "isPartOf": {"@id": SITE + "/#website"}, "publisher": {"@id": SITE + "/#agency"},
           "about": {"@type": "Place", "name": name, "containedInPlace": {"@type": "City", "name": "Dubai"}},
           "isBasedOn": "https://dubailand.gov.ae/en/open-data/real-estate-data/"},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Market trends", "item": SITE + "/market/"},
              {"@type": "ListItem", "position": 3, "name": name, "item": SITE + path}]},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": qq, "acceptedAnswer": {"@type": "Answer", "text": aa}} for qq, aa in faq]}]
    top, bottom = shell('en', 'community', title, desc, path, ld)
    main = f'''<main id="top">
<div class="wrap crumbs"><a href="/">Home</a> / <a href="/market/">Market trends</a> / {esc(name)}</div>
<section class="m-hero">
  <div class="wrap">
    <p class="eyebrow">Dubai community data</p>
    <h1 class="display">{esc(name)} property prices and rents</h1>
    <p class="lead">{esc(BLURBS.get(name, ''))}</p>
  </div>
</section>
<section class="block" style="padding-top:0"><div class="wrap">
  <div class="pp-take"><p class="eyebrow">In short</p><ul>{''.join(f"<li>{x}</li>" for x in take)}</ul><small>Medians of registered transactions. Indicative market information, not a valuation or investment advice.</small></div>
  {stats}
  <h2 class="eyebrow sec-h">Prices by home type, last 90 days</h2>
  {table}
  <p class="method">Typical price and size are medians. Rents marked est. are median rent per sq ft for {esc(name)} applied to the typical size, because most Ejari contracts do not record bedrooms. Source: <a href="https://dubailand.gov.ae/en/open-data/real-estate-data/" rel="noopener">Dubai Land Department open data</a>, sales of the last 90 days and Ejari rents of the last 30 days. Updated <time datetime="{upd}">{esc(date_txt)}</time>.</p>
  <div class="l-tools sec-gap">
    <a class="l-tool" href="/valuation/?area={q}"><h3>Value a home in {esc(name)}</h3><p>Price range for your exact size, bedrooms and status, with a PDF report.</p><span>Instant valuation →</span></a>
    <a class="l-tool" href="/price-check/?area={q}"><h3>Is this {esc(name)} price fair?</h3><p>Compare an asking price with what similar homes actually sold for.</p><span>Check a price →</span></a>
    <a class="l-tool" href="/price-alerts/?area={urllib.parse.quote(name)}"><h3>Price alerts for {esc(name)}</h3><p>A monthly update on prices, rents and below-market homes, by WhatsApp or email.</p><span>Set an alert →</span></a>
    <a class="l-tool" href="/market-report/"><h3>Dubai market report</h3><p>This month's sales, prices, rents and yields across Dubai, as a PDF.</p><span>Get the report →</span></a>
  </div>
  <h2 class="eyebrow sec-h">Questions about {esc(name)}</h2>
  <div class="pp-grid">{faq_html}</div>
  <p class="method sec-note">Source: <a href="https://dubailand.gov.ae/en/open-data/real-estate-data/" rel="noopener">Dubai Land Department open data</a>; DLD area names combined for {esc(name)}. Gross yield = median annual rent per sq ft ÷ median ready sale price per sq ft.</p>
  <p class="method">Other communities: {others}</p>
</div></section>
</main>'''
    write(path, top + main + bottom)
