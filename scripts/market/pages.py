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

from i18n import LANGS, META, S, t, fdate

SITE = 'https://plotmark.ae'
PATHS = {'home': '/', 'valuation': '/valuation/', 'price-check': '/price-check/', 'market-pulse': '/market-pulse/'}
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
               (url(lang, 'market-pulse'), t(lang, 'nav_pulse'), page == 'market-pulse'),
               ('/', t(lang, 'nav_english'), False)]
        cur = ' aria-current="page"'
        links = '\n      '.join(f'<a href="{h}"{cur if c else ""}>{esc(n)}</a>' for h, n, c in nav)
        header = re.sub(r'<div class="links" id="navlinks">.*?</div>',
                        f'<div class="links" id="navlinks">\n      {links}\n      <a class="btn btn-ink" href="{pre}/#contact">{esc(t(lang, "nav_contact"))}</a>\n    </div>',
                        p['header'], flags=re.S)
        header = header.replace('<a class="brand" href="/"', f'<a class="brand" href="{pre}/"')
        tools = ''.join(f'<li><a href="{url(lang, k)}">{esc(t(lang, n))}</a></li>' for k, n in (('valuation', 'nav_valuation'), ('price-check', 'nav_check'), ('market-pulse', 'nav_pulse')))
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
      <div><h4>{esc(t(lang, "footer_contact"))}</h4><ul><li><a href="mailto:enquiries@plotmark.ae">enquiries@plotmark.ae</a></li><li>{esc(t(lang, "address"))}</li><li>{langs_bar(lang, page)}</li></ul></div>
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
        if lang == 'ar':
            return re.sub(r'AED (\d+(?:\.\d+)?)bn', r'AED \1 مليار', txt)
        txt = re.sub(r'AED (\d+(?:\.\d+)?)bn', r'AED \1 млрд', txt)
        txt = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '\u00a0', txt)   # 33,678 -> 33 678
        txt = re.sub(r'(?<=\d)\.(?=\d)', ',', txt)                  # 10.4% -> 10,4%
        return txt
    return ''.join(part if _SKIP.fullmatch(part) else fix(part) for part in _SKIP.split(html_text))


def write(path, content):
    path = path.lstrip('/')
    lang = path.split('/')[0]
    content = localise_numbers(content, lang)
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
  function num(n){return Math.round(n).toLocaleString(LOC)}
  function dec(v,d){var s=v.toFixed(d);return LOC==='ru-RU'?s.replace('.',','):s}
  function aed(n){return 'AED '+num(n)}
  function short(n){
    if(LG.indexOf('zh')===0)return 'AED '+(n>=1e8?dec(n/1e8,2).replace(/\.?0+$/,'')+'亿':num(n/1e4)+'万');
    var M={ar:[' مليون',' ألف'],ru:[' млн',' тыс.']}[LG.slice(0,2)]||['M','K'];
    return n>=1e6?'AED '+dec(n/1e6,2).replace(/[.,]?0+$/,'')+M[0]:'AED '+num(n/1e3)+M[1]}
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
    function opts(l){return l.map(function(a){return '<option value="'+esc(a.name)+'">'+esc(a.label)+'</option>'}).join('')}
    sel.innerHTML='<option value="">'+esc(T.choose_community)+'</option><optgroup label="'+esc(T.most_traded)+'">'+opts(pop)+'</optgroup><optgroup label="'+esc(T.all_az)+'">'+opts(rest)+'</optgroup>';
  }
  document.querySelectorAll('.seg2').forEach(function(g){g.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;
    g.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});st[g.dataset.k]=b.dataset.v;calc()})});
  ['#v-area','#v-size','#v-price'].forEach(function(s){var e=$(s);if(e)e.addEventListener('input',calc)});
  function pick(a){
    var b=st.beds,t=st.type,s=st.status,g=a.g,sim=f(T.similar_beds,{beds:bedsLabel(b),type:typeWord(t)}),all=f(T.all_type,{type:typeWord(t)});
    var tries=[[t,b,s,sim],[t,b,'all',sim+T.any_status],[t,'any',s,all],[t,'any','all',all+T.any_status]];
    for(var i=0;i<tries.length;i++){var k=tries[i][0]+'|'+tries[i][1]+'|'+tries[i][2];if(g[k])return {q:g[k],what:tries[i][3],exact:i===0}}
    return null;
  }
  function basis(m,a){return f(T.basis,{n:m.q.n,what:m.what,area:esc(a.label),from:fd(D.period_sales[0]),to:fd(D.period_sales[1])})+(m.exact?'':T.wider)}
  var REPORT_BTN='<div class="rep-cta"><button type="button" class="btn btn-line" id="rep-open">'+esc(T.report_btn)+'</button></div><div class="rep-box" id="rep-box" hidden><p>'+esc(T.report_intro)+'</p><form id="rep-form" class="vf" novalidate><label>'+esc(T.full_name)+'<input name="name" autocomplete="name"></label><label>'+esc(T.email)+'<input name="email" type="email" autocomplete="email"></label><div class="full" style="display:flex;gap:12px;align-items:center;flex-wrap:wrap"><button class="btn btn-ink" type="submit">'+esc(T.report_open)+'</button><span class="v-note" id="rep-note"></span></div></form></div>';
  function calc(){
    if(!ok)return;
    var a=D.areas.filter(function(x){return x.name===$('#v-area').value})[0],size=num($('#v-size').value),out=$('#v-out');
    if(MODE==='value'){
      if(!a){out.innerHTML='<p class="v-empty">'+T.v_need+'</p>';last=null;return}
      var m=pick(a);if(!m){out.innerHTML='<p class="v-empty">'+f(T.not_enough,{area:esc(a.label)})+'</p>';last=null;return}
      var q=m.q,sz=size>=150&&size<=50000?size:q.size,lo=q.p25*sz,mid=q.med*sz,hi=q.p75*sz,r=rentFor(a,st,sz);
      last={a:a,m:m,size:sz,lo:lo,mid:mid,hi:hi,r:r};
      out.innerHTML='<div class="v-est"><p class="eyebrow">'+esc(T.estimated_value)+'</p><p class="range">'+short(lo)+' – '+short(hi)+'</p><p class="mid">'+esc(T.middle_range)+': <b>'+aed(mid)+'</b>'+(size>=150?'':f(T.for_typical,{size:Math.round(q.size).toLocaleString('en-US')}))+'</p>'+
        '<div class="v-bar" aria-hidden="true"><i></i></div><div class="v-scale"><span>'+esc(T.lower_q)+'</span><span>'+esc(T.upper_q)+'</span></div>'+
        '<dl class="v-facts"><div><dt>'+esc(T.price_psf)+'</dt><dd>'+aed(q.med)+'</dd></div><div><dt>'+esc(T.sales_compared)+'</dt><dd>'+num(q.n)+'</dd></div><div><dt>'+esc(r?T.rent_year:T.typical_size)+'</dt><dd>'+(r?aed(r.med):Math.round(q.size).toLocaleString('en-US')+' sq ft')+'</dd></div></dl>'+
        (r&&st.status==='ready'&&mid?'<p class="v-basis">'+f(T.yield_line,{y:dec(100*r.med/mid,1)+'%',rent:aed(r.med),n:r.n,price:aed(mid)})+'</p>':'')+
        '<p class="v-basis">'+basis(m,a)+T.v_range_note+'</p></div>'+REPORT_BTN;
    }else{
      var price=num($('#v-price').value);
      if(!a||!size||!price){out.innerHTML='<p class="v-empty">'+T.c_need+'</p>';last=null;return}
      if(size<150||size>50000){out.innerHTML='<p class="v-empty">'+T.check_size+'</p>';last=null;return}
      var m=pick(a);if(!m){out.innerHTML='<p class="v-empty">'+f(T.not_enough,{area:esc(a.label)})+'</p>';last=null;return}
      var q=m.q,psf=price/size,diff=100*(psf-q.med)/q.med,key=psf<q.p25?'v_low':psf<=q.med?'v_mid':psf<=q.p75?'v_high':'v_top';
      var lo=q.p25*0.85,hi=q.p75*1.15,pos=Math.max(2,Math.min(98,100*(psf-lo)/(hi-lo))),r=rentFor(a,st,size);
      last={a:a,m:m,size:size,price:price,psf:psf,diff:diff,key:key,r:r};
      out.innerHTML='<div class="v-est"><p class="eyebrow">'+esc(T.verdict)+'</p><p class="pc-verdict '+key.replace('_','-')+'">'+esc(T[key])+'</p><p class="pc-say">'+esc(T[key+'_say'])+'</p>'+
        '<div class="pc-gauge" aria-hidden="true"><span class="q" style="left:'+100*(q.p25-lo)/(hi-lo)+'%"></span><span class="q" style="left:'+100*(q.med-lo)/(hi-lo)+'%"></span><span class="q" style="left:'+100*(q.p75-lo)/(hi-lo)+'%"></span><span class="me" style="left:'+pos+'%"></span></div><div class="pc-scale"><span>'+esc(T.lower_prices)+'</span><span>'+esc(T.middle_word)+'</span><span>'+esc(T.higher_prices)+'</span></div>'+
        '<dl class="v-facts"><div><dt>'+esc(T.this_psf)+'</dt><dd>'+aed(psf)+'</dd></div><div><dt>'+esc(T.typical_psf)+'</dt><dd>'+aed(q.med)+'</dd></div><div><dt>'+esc(T.difference)+'</dt><dd>'+(diff>=0?'+':'')+diff.toFixed(0)+'%</dd></div></dl>'+
        '<p class="v-basis">'+f(T.range_line,{lo:short(q.p25*size),hi:short(q.p75*size),mid:aed(q.med*size)})+(r&&st.status==='ready'?f(T.yield_at,{rent:aed(r.med),y:dec(100*r.med/price,1)+'%'}):'')+'</p>'+
        '<p class="v-basis">'+basis(m,a)+'</p></div>'+REPORT_BTN;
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
    return MODE==='value'?(T._mode_label+': '+base+'. Estimate '+aed(last.lo)+' – '+aed(last.hi)+' (middle '+aed(last.mid)+').'):(T._mode_label+': '+base+'. Asking '+aed(last.price)+' ('+aed(last.psf)+'/sq ft vs typical '+aed(last.m.q.med)+'/sq ft, '+(last.diff>=0?'+':'')+last.diff.toFixed(0)+'%).');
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
    var res=MODE==='value'?('<p class="rep-big">'+aed(last.lo)+' – '+aed(last.hi)+'</p><p>'+esc(T.middle_range)+': <b>'+aed(last.mid)+'</b> · '+esc(T.price_psf)+': '+aed(q.med)+'</p>'):
      ('<p class="rep-big">'+esc(T[last.key])+'</p><p>'+esc(T[last.key+'_say'])+'</p><p>'+esc(T.this_psf)+': <b>'+aed(last.psf)+'</b> · '+esc(T.typical_psf)+': '+aed(q.med)+' · '+esc(T.difference)+': '+(last.diff>=0?'+':'')+last.diff.toFixed(0)+'%</p><p>'+f(T.range_line,{lo:aed(q.p25*last.size),hi:aed(q.p75*last.size),mid:aed(q.med*last.size)})+'</p>');
    $('#report').innerHTML='<div class="rep-actions"><button class="btn btn-ink" id="rep-print" type="button">'+esc(T.save_pdf)+'</button><button class="btn btn-line" id="rep-close" type="button" style="background:#fff">'+esc(T.close)+'</button></div><div class="rep-page">'+
      '<div class="rep-head"><div><span class="wm">plotmark<i></i></span><small>'+esc(T.report_contact)+'</small></div><div style="text-align:end"><h1>'+esc(MODE==='value'?T.report_title_value:T.report_title_check)+'</h1><small>'+esc(f(T.report_prepared,{name:name,date:fd(iso)}))+'</small></div></div>'+
      '<h2>'+esc(T.report_property)+'</h2>'+prop+'<h2>'+esc(T.report_result)+'</h2>'+res+'<p style="font-size:12.5px;color:#776C61">'+basis(m,a)+'</p>'+
      (rows?'<h2>'+esc(f(T.report_breakdown,{area:a.label}))+'</h2><table><tr><th>'+esc(T.col_beds)+'</th><th>'+esc(T.col_status)+'</th><th>'+esc(T.col_psf)+'</th><th>'+esc(T.col_range)+'</th><th>'+esc(T.col_sales)+'</th></tr>'+rows+'</table>':'')+
      (rrows?'<h2>'+esc(f(T.report_rents,{area:a.label}))+'</h2><table><tr><th>'+esc(T.col_beds)+'</th><th>'+esc(T.col_rent)+'</th><th>'+esc(T.col_contracts)+'</th></tr>'+rrows+'</table>':'')+
      '<p class="rep-note">'+esc(T.report_method)+'</p></div>';
    $('#report').classList.add('on');$('#report').scrollTop=0;
  }
  // "precise valuation" / "deal sheet" request
  var fm=$('#v-form');
  fm.addEventListener('submit',function(e){
    e.preventDefault();var note=$('#v-note'),btn=fm.querySelector('button[type=submit]'),fdta=new FormData(fm);
    if((fdta.get('_gotcha')||'').trim())return;
    var name=(fdta.get('name')||'').trim(),email=(fdta.get('email')||'').trim();if(!valid(name,email,note))return;
    var goal=fdta.get('goal'),interest=MODE==='value'?(goal==='Let'?'Let':'Sell'):(st.status==='offplan'?'Off-plan':'Buy');
    var msg=(MODE==='value'?'Valuation request. ':'Deal sheet request. ')+summary()+((fdta.get('message')||'').trim()?'\nNotes: '+fdta.get('message').trim():'');
    btn.disabled=true;note.textContent=T.sending;
    lead(name,email,fdta.get('phone')||'',interest,msg).then(function(ok2){
      if(ok2){fm.outerHTML='<div class="v-thanks">'+(MODE==='value'?T.thanks_value:T.thanks_check)+'</div>'}else{btn.disabled=false;note.textContent=T.send_fail}
    });
  });
})();
'''


def js_strings(lang, mode):
    d = dict(S['en'])
    d.update(S[lang])
    d.update(_crm=CRM_URL, _key=CRM_KEY, _form=FORMSPREE, _lang=META[lang]['name'],
             _subject=('Valuation' if mode == 'value' else 'Price check') + f' from plotmark.ae ({META[lang]["name"]})',
             _mode_label=('Valuation' if mode == 'value' else 'Price check') + (f' [{META[lang]["name"]} site]' if lang != 'en' else ''))
    return json.dumps(d, ensure_ascii=False).replace('<', '\\u003c')


def tool_page(lang, mode, data):
    page = 'valuation' if mode == 'value' else 'price-check'
    T = lambda k, **kw: t(lang, k, **kw)
    path = url(lang, page)
    if mode == 'value':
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
    top, bottom = shell(lang, page, title, desc, path, ld)
    upd = T('updated', date=fdate(data['generated_at'], lang)) if data and data.get('generated_at') else ''
    beds = ''.join(f'<button type="button" data-v="{b}" aria-pressed="{"true" if b == "2" else "false"}">{esc(T("studio") if b == "Studio" else b)}</button>' for b in ['Studio', '1', '2', '3', '4', '5+'])
    inputs = f'''<label class="full">{esc(T("community"))}<select id="v-area"><option value="">{esc(T("loading"))}</option></select></label>
        <div class="full"><span class="lbl">{esc(T("type"))}</span><div class="seg2" data-k="type"><button type="button" data-v="Apartment" aria-pressed="true">{esc(T("apartment"))}</button><button type="button" data-v="Villa" aria-pressed="false">{esc(T("villa"))}</button></div></div>
        <div class="full"><span class="lbl">{esc(T("bedrooms"))}</span><div class="seg2" data-k="beds">{beds}</div></div>
        <label>{esc(T("size"))}<input id="v-size" inputmode="numeric" placeholder="{esc(T("size_ph"))}"></label>'''
    status = f'''<div class="{"full" if mode == "check" else ""}"><span class="lbl">{esc(T("status"))}</span><div class="seg2" data-k="status"><button type="button" data-v="ready" aria-pressed="true">{esc(T("ready"))}</button><button type="button" data-v="offplan" aria-pressed="false">{esc(T("offplan"))}</button></div></div>'''
    if mode == 'value':
        left = f'<h2>{esc(T("your_property"))}</h2><p class="sub">{esc(T("four_details"))}</p><div class="vf">{inputs}{status}</div>'
        need = T('v_need')
        form_h, form_p = T('precise_h'), T('precise_p')
        extra = f'''<label>{esc(T("thinking_of"))}<select name="goal"><option value="Sell">{esc(T("selling"))}</option><option value="Let">{esc(T("letting"))}</option><option value="Value">{esc(T("just_value"))}</option></select></label>
          <label class="full">{esc(T("building_opt"))}<input name="message" placeholder="{esc(T("building_ph"))}"></label>'''
        btn = T('request_btn')
        how_h, how_p = T('how_made_h'), T('how_made_p')
        cross = f'<a href="{url(lang, "price-check")}">{esc(T("buying_instead"))}</a>.'
    else:
        left = f'''<h2>{esc(T("looking_at"))}</h2><p class="sub">{esc(T("copy_details"))}</p><div class="vf">{inputs}
        <label>{esc(T("asking_price"))}<input id="v-price" inputmode="numeric" placeholder="{esc(T("price_ph"))}"></label>{status}</div>'''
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
    <p class="lead">{esc(lead_txt)} {esc(upd)}</p>
  </div>
</section>
<section class="block" style="padding-top:0">
  <div class="wrap v-grid">
    <div class="v-card">{left}</div>
    <div class="v-card" aria-live="polite">
      <div id="v-out" data-mode="{mode}"><p class="v-empty">{esc(need)}</p></div>
      <div class="v-lead">
        <h3>{esc(form_h)}</h3><p>{esc(form_p)}</p>
        <form id="v-form" class="vf" novalidate>
          <p hidden><label>-<input type="text" name="_gotcha" tabindex="-1" autocomplete="off"></label></p>
          <label>{esc(T("full_name"))}<input name="name" autocomplete="name" required></label>
          <label>{esc(T("email"))}<input name="email" type="email" autocomplete="email" required></label>
          <label>{esc(T("phone_opt"))}<input name="phone" type="tel" autocomplete="tel"></label>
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
    <p class="method">{esc(how_p)} <a href="https://dubailand.gov.ae/en/open-data/real-estate-data/" rel="noopener">{esc(T("dld_open_data"))}</a>. {cross}</p>
  </div>
</section>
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
        out.append(T('t_most', area=esc(F['most'][0]['label']), n=f"{F['most'][0]['sales']:,}"))
    if F['yields']:
        out.append(T('t_yield', area=esc(F['yields'][0]['label']), y=f"{F['yields'][0]['y1']:.1f}"))
    if F['cheap']:
        out.append(T('t_cheap', area=esc(F['cheap'][0]['label']), psf=aed(F['cheap'][0]['psf'])))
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
        return '<ol>' + ''.join(f'<li><b>{esc(a["label"])}</b> · {fmt(a)}</li>' for a in items) + '</ol>' if items else '<p class="v-empty">–</p>'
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
        rows += f'<tr><td>{esc(name)}</td><td>{(c.get("sales") or 0):,}</td><td>{aed(c["psf"]) if c.get("psf") else "–"}</td><td>{aed(c["rent_flat"]) if c.get("rent_flat") else "–"}</td><td>{chs}</td></tr>'
    table = f'''<div class="pp-table"><table><thead><tr><th>{esc(T("col_area"))}</th><th>{esc(T("col_sales90"))}</th><th>{esc(T("col_psf_short"))}</th><th>{esc(T("col_rentflat"))}</th><th>{esc(T("col_change"))}</th></tr></thead><tbody>{rows}</tbody></table></div>'''
    arch = ''
    if lang == 'en' and len(weeks) > 1:
        arch = '<h2 class="eyebrow" style="margin:26px 0 12px">' + esc(T('p_archive')) + '</h2><div class="pp-arch">' + ''.join(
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
  <h2 class="eyebrow" style="margin:26px 0 12px">{esc(T("p_comm"))}</h2>
  {table}
  {arch}
  <p class="method" style="margin-top:22px">{esc(T("p_method"))} <a href="https://dubailand.gov.ae/en/open-data/real-estate-data/" rel="noopener">{esc(T("dld_open_data"))}</a>.</p>
  <p class="method">{esc(T("p_tools"))} <a href="{url(lang, "valuation")}">{esc(T("nav_valuation"))}</a> · <a href="{url(lang, "price-check")}">{esc(T("nav_check"))}</a></p>
</div></section>
</main>'''
    write(path, top + main + bottom)


# ------------------------------------------------------------------ landing pages (ar / ru / zh)
CONTACT_JS = r'''
(function(){
  var T=JSON.parse(document.getElementById('tdata').textContent),f=document.getElementById('l-form');
  f.addEventListener('submit',function(e){
    e.preventDefault();var fd=new FormData(f),note=document.getElementById('l-note'),btn=f.querySelector('button[type=submit]');
    if((fd.get('_gotcha')||'').trim())return;
    var name=(fd.get('name')||'').trim(),email=(fd.get('email')||'').trim();
    if(name.length<2||!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)){note.textContent=T.need_name_email;return}
    var sel=f.querySelector('[name=interest]'),label=sel.options[sel.selectedIndex].text,crm=sel.value,msg='['+T._lang+' site] '+label+((fd.get('message')||'').trim()?'\n'+fd.get('message').trim():'');
    btn.disabled=true;note.textContent=T.sending;
    var mail=new FormData();mail.append('_subject','Enquiry from plotmark.ae ('+T._lang+')');mail.append('name',name);mail.append('email',email);mail.append('phone',fd.get('phone')||'');mail.append('interest',label);mail.append('message',msg);
    var p1=fetch(T._form,{method:'POST',body:mail,headers:{'Accept':'application/json'}}).then(function(r){return r.ok}).catch(function(){return false});
    var p2=fetch(T._crm+'/rest/v1/rpc/submit_website_lead',{method:'POST',headers:{'Content-Type':'application/json','apikey':T._key,'Authorization':'Bearer '+T._key},body:JSON.stringify({p_name:name,p_email:email,p_phone:fd.get('phone')||null,p_interest:crm||null,p_message:msg,p_page:location.pathname})}).then(function(r){return r.ok}).catch(function(){return false});
    Promise.all([p1,p2]).then(function(r){if(r[0]||r[1]){f.outerHTML='<div class="v-thanks">'+T.thanks_contact+'</div>'}else{btn.disabled=false;note.textContent=T.send_fail}});
  });
})();
'''


def landing_page(lang, weeks):
    T = lambda k, **kw: t(lang, k, **kw)
    path = url(lang, 'home')
    title = f'Plotmark | {T("meta_lt") if "meta_lt" in S[lang] else T("l_eyebrow")}'
    desc = T('meta_l') if 'meta_l' in S[lang] else T('l_lead')
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": SITE + path, "inLanguage": META[lang]['hl'], "about": {"@id": SITE + "/#agency"}, "description": desc,
           "isPartOf": {"@id": SITE + "/#website"}, "dateModified": (weeks[-1]['date'] if weeks else None)}]
    top, bottom = shell(lang, 'home', title, desc, path, ld)
    market = ''
    if weeks:
        d = weeks[-1]['dubai']
        market = f'''<section class="block" style="padding-top:0"><div class="wrap">
  <h2 class="eyebrow" style="margin-bottom:6px">{esc(T("l_market_h"))}</h2><p class="method" style="margin:0 0 14px">{esc(T("l_market_src", date=fdate(weeks[-1]["date"], lang)))}</p>
  <dl class="pp-stats">
    <div><dt>{esc(T("st_sales"))}</dt><dd>{d["sales_count"]:,}</dd></div>
    <div><dt>{esc(T("st_value"))}</dt><dd>{aed_short(d["sales_value"])}</dd></div>
    <div><dt>{esc(T("st_offplan"))}</dt><dd>{d["offplan_share"]}%</dd></div>
    <div><dt>{esc(T("st_psf"))}</dt><dd>{aed(d["median_psf_units"])}</dd></div>
    <div><dt>{esc(T("st_rent"))}</dt><dd>{aed(d["median_rent_flats"])}</dd></div>
  </dl>
</div></section>'''
    tools = ''.join(f'<a class="l-tool" href="{url(lang, k)}"><h3>{esc(T(a))}</h3><p>{esc(T(b))}</p><span>→</span></a>'
                    for k, a, b in (('valuation', 'l_tool_value_t', 'l_tool_value_p'), ('price-check', 'l_tool_check_t', 'l_tool_check_p'), ('market-pulse', 'l_tool_pulse_t', 'l_tool_pulse_p')))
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
      <label>{esc(T("phone_opt"))}<input name="phone" type="tel" autocomplete="tel"></label>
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
        for mode in ('value', 'check'):
            try:
                tool_page(lang, mode, vdata); built.append(url(lang, 'valuation' if mode == 'value' else 'price-check'))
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
