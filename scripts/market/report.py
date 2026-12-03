"""Monthly Dubai market report (/market-report/, email first, then a printable PDF) and price alerts (/price-alerts/).

Both are built at every publish from market-data/history.json (the weekly DLD snapshot that the weekly article
also uses), so the figures match the rest of the site. Leads go to Formspree and the CRM like every other form.
"""
import datetime as dt
import html
import json
import os
import re

esc = lambda s: html.escape(str(s), quote=True)
CRM_URL, CRM_KEY = 'https://xkyxwfdgnkvmmwanegax.supabase.co', 'sb_publishable_haAnDdVKW9zlIZZa32TQHw_lWCAjMmF'
FORM = 'https://formspree.io/f/xvkadeey'
DLD = 'https://dubailand.gov.ae/en/open-data/real-estate-data/'
SLUG = lambda n: re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')


def label(name):
    try:
        from fetch import label as lb
        return lb(name)
    except Exception:
        return name.title()


CSS = '''
.rp-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.05fr);gap:22px;align-items:start}
.rp-list{margin:14px 0 0;padding-left:20px;font-size:15px;line-height:1.75}
.rp-list li{margin:4px 0}
.rp-gate .vf{margin-top:16px}
.rp-pref{display:flex;gap:18px;flex-wrap:wrap;font-size:14px;font-weight:400}
.rp-pref label{flex-direction:row;align-items:center;gap:8px;font-weight:400}
.rp-pref input{width:auto}
#rp-doc[hidden],.rp-actions[hidden]{display:none}
.rp-doc{background:#fff;border-radius:28px;padding:clamp(22px,4vw,48px);box-shadow:0 18px 50px rgba(47,42,37,.06);max-width:980px;margin:0 auto}
.rp-doc h2{font-size:clamp(1.4rem,2.6vw,1.9rem);letter-spacing:-.04em;margin:36px 0 12px}
.rp-doc h2:first-of-type{margin-top:8px}
.rp-doc p{color:#3D3731;font-size:15.5px;margin:0 0 12px}
.rp-top{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;flex-wrap:wrap;border-bottom:1px solid var(--line);padding-bottom:18px;margin-bottom:8px}
.rp-top .t{font-size:clamp(1.6rem,3.4vw,2.4rem);font-weight:800;letter-spacing:-.045em;line-height:1.1}
.rp-top small{display:block;color:var(--muted);font-size:13px;margin-top:6px}
.rp-kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);border-radius:16px;overflow:hidden;margin:16px 0}
.rp-kpis div{background:#fff;padding:14px 16px}
.rp-kpis dt{font-size:11.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--saffron-text);font-weight:600}
.rp-kpis dd{margin:4px 0 0;font-size:22px;font-weight:800;letter-spacing:-.03em}
.rp-t{width:100%;border-collapse:collapse;font-size:14.5px}
.rp-t th,.rp-t td{text-align:right;padding:9px 8px;border-bottom:1px solid var(--line);white-space:nowrap}
.rp-t th:first-child,.rp-t td:first-child{text-align:left;white-space:normal}
.rp-t th{font-size:11.5px;letter-spacing:.1em;text-transform:uppercase;color:var(--saffron-text);font-weight:600}
.rp-bars{display:grid;grid-template-columns:repeat(var(--n),1fr);gap:6px;align-items:end;height:150px;margin:10px 0 4px}
.rp-bars i{display:block;background:#94590C;border-radius:4px 4px 0 0;min-height:2px}
.rp-bars i.p{background:#D2C5B3}
.rp-ml{display:grid;grid-template-columns:repeat(var(--n),1fr);gap:6px;font-size:11.5px;color:var(--muted);text-align:center}
.rp-scroll{overflow-x:auto}
.rp-actions{display:flex;gap:12px;flex-wrap:wrap;justify-content:flex-end;max-width:980px;margin:0 auto 14px}
.rp-note{font-size:13px;color:var(--muted)}
.al-chips{display:flex;flex-wrap:wrap;gap:8px}
@media (max-width:860px){.rp-grid{grid-template-columns:1fr}}
@media print{
  @page{size:A4;margin:14mm}
  body{background:#fff}
  .topbar,header.site,footer.site,.crumbs,.m-hero,#rp-gate-sec,.rp-actions,[id^="pm-adv"],[class^="pm-adv"]{display:none!important}
  .block{padding:0!important}
  .rp-doc{box-shadow:none;border-radius:0;padding:0;max-width:none}
  .rp-doc h2{break-after:avoid}
  .rp-t tr,.rp-kpis{break-inside:avoid}
  #rp-doc[hidden]{display:block!important}
  html,body,main,.block,.wrap{background:#fff!important;background-image:none!important}
  body::before,body::after,main::before,main::after{display:none!important}
  .rp-bars i,.rp-kpis,.rp-kpis div{-webkit-print-color-adjust:exact;print-color-adjust:exact}
  .rp-kpis{grid-template-columns:repeat(5,1fr)}
  .rp-kpis dd{font-size:16px}
  .rp-scroll{overflow:visible}
  .rp-t{font-size:10.5px}
  .rp-t th,.rp-t td{white-space:normal;padding:6px 4px}
  .rp-t th{font-size:9px;letter-spacing:.06em}
  .rp-mt{display:none}
  .rp-doc a{text-decoration:none;color:inherit}
}
'''

LEAD_JS = r'''
  function waNum(v){var w=(v||'').replace(/[^\d+]/g,'').replace(/^\+/,'').replace(/^00/,'');if(/^05\d{8}$/.test(w))w='971'+w.slice(1);return /^[1-9]\d{7,14}$/.test(w)?'+'+w:''}
  function lead(subject,name,email,phone,interest,msg){
    var mail=new FormData();mail.append('_subject',subject);mail.append('name',name);mail.append('email',email);mail.append('phone',phone||'');mail.append('interest',interest);mail.append('message',msg);
    var p1=fetch('__FORM__',{method:'POST',body:mail,headers:{'Accept':'application/json'}}).then(function(r){return r.ok}).catch(function(){return false});
    var p2=fetch('__CRM__/rest/v1/rpc/submit_website_lead',{method:'POST',headers:{'Content-Type':'application/json','apikey':'__KEY__','Authorization':'Bearer __KEY__'},
      body:JSON.stringify({p_name:name,p_email:email,p_phone:phone||null,p_interest:interest,p_message:msg,p_page:location.pathname})}).then(function(r){return r.ok}).catch(function(){return false});
    return Promise.all([p1,p2]).then(function(r){return r[0]||r[1]});
  }
  function check(f,note){
    var d=new FormData(f);if((d.get('_gotcha')||'').trim())return null;
    var name=(d.get('name')||'').trim(),email=(d.get('email')||'').trim();
    if(name.length<2||!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)){note.textContent='Please add your name and a valid email.';return null}
    var wa=waNum(d.get('phone'));if(!wa){note.textContent='Please add your WhatsApp number, for example 050 123 4567.';f.querySelector('[name=phone]').focus();return null}
    return {d:d,name:name,email:email,wa:wa,pref:d.get('pref')||'WhatsApp'};
  }
'''.replace('__FORM__', FORM).replace('__CRM__', CRM_URL).replace('__KEY__', CRM_KEY)

CONTACT_FIELDS = '''<p hidden><label>Leave this empty<input type="text" name="_gotcha" tabindex="-1" autocomplete="off"></label></p>
          <label>Full name<input name="name" autocomplete="name" required></label>
          <label>Email<input name="email" type="email" autocomplete="email" required></label>
          <label class="full">WhatsApp number<input name="phone" type="tel" autocomplete="tel" placeholder="e.g. 050 123 4567" required></label>
          <div class="full"><span style="font-size:13px;font-weight:600">I prefer to get it by</span><div class="rp-pref" style="margin-top:6px"><label><input type="radio" name="pref" value="WhatsApp" checked> WhatsApp</label><label><input type="radio" name="pref" value="Email"> Email</label></div></div>'''


def latest():
    weeks = json.load(open('market-data/history.json'))['weeks']
    return weeks[-1]


def report_page(shell, w):
    d = w['dubai']
    day = dt.date.fromisoformat(w['date'])
    s0, s1 = [dt.date.fromisoformat(x) for x in w['period_sales']]
    r0, r1 = [dt.date.fromisoformat(x) for x in w['period_rents']]
    edition = day.strftime('%B %Y')
    title = f'Dubai Property Market Report, {edition} (DLD data) | Plotmark'
    desc = f'Free Dubai property market report for {edition}: sales, prices per sq ft, rents and yields by area, from Dubai Land Department data. Save it as a PDF.'
    desc = desc if len(desc) <= 155 else desc[:152].rsplit(' ', 1)[0] + '…'
    url = 'https://plotmark.ae/market-report/'
    ld = [{"@context": "https://schema.org", "@type": "Report", "name": f"Dubai property market report, {edition}", "description": desc, "url": url,
           "datePublished": w['date'], "author": {"@id": "https://plotmark.ae/#agency"}, "publisher": {"@id": "https://plotmark.ae/#agency"},
           "isBasedOn": DLD, "inLanguage": "en-AE", "isAccessibleForFree": True},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://plotmark.ae/"},
              {"@type": "ListItem", "position": 2, "name": "Market trends", "item": "https://plotmark.ae/market/"},
              {"@type": "ListItem", "position": 3, "name": "Market report", "item": url}]}]
    top, bottom = shell(title, desc, url, f'Dubai property market report, {edition}', ld, CSS, None)

    months = w.get('months') or []
    mx = max((m['sales'] for m in months), default=1) or 1
    mlab = lambda m: dt.date.fromisoformat(m['month'] + '-01').strftime('%b')
    bars = ''.join(f'<i class="{"p" if m.get("partial") else ""}" style="height:{max(2, round(100 * m["sales"] / mx))}%" title="{mlab(m)}: {m["sales"]:,}"></i>' for m in months)
    mlabels = ''.join(f'<span>{mlab(m)}</span>' for m in months)
    mrows = ''.join(f'<tr><td>{dt.date.fromisoformat(m["month"] + "-01"):%B %Y}{" (to date)" if m.get("partial") else ""}</td><td>{m["sales"]:,}</td></tr>' for m in months)

    comm = w.get('communities') or {}
    crows = ''.join(
        f'<tr><td><a href="/{SLUG(n)}/">{esc(n)}</a></td><td>{(c.get("sales") or 0):,}</td><td>{format(c["psf"], ",") if c.get("psf") else "–"}</td>'
        f'<td>{(str(c["offplan"]) + "%") if c.get("offplan") is not None else "–"}</td><td>{format(c["rent_flat"], ",") if c.get("rent_flat") else "–"}</td></tr>'
        for n, c in comm.items())
    areas = w.get('areas') or {}
    most = sorted(areas.items(), key=lambda kv: -kv[1].get('sales', 0))[:10]
    k = lambda v: format(round(v), ',') if v else '–'
    arows = ''.join(f'<tr><td>{esc(label(n))}</td><td>{a.get("sales", 0):,}</td><td>{k(a.get("apt_psf"))}</td><td>{k(a.get("apt1_price"))}</td><td>{k(a.get("apt2_price"))}</td></tr>' for n, a in most)
    ys = sorted(((a['apt_yield'], n, a) for n, a in areas.items() if a.get('apt_yield') and a.get('sales', 0) >= 300), key=lambda x: -x[0])[:10]
    yrows = ''.join(f'<tr><td>{esc(label(n))}</td><td>{y:.1f}%</td><td>{k(a.get("apt_psf"))}</td><td>{a.get("sales", 0):,}</td></tr>' for y, n, a in ys)

    doc = f'''<div class="rp-doc" id="rp-doc" hidden>
  <div class="rp-top"><div><p class="eyebrow">Plotmark Real Estate · market report</p><p class="t">Dubai property market, {edition}</p>
    <small>Data to {s1:%-d %B %Y}. Source: Dubai Land Department open data. plotmark.ae</small></div>
    <svg width="44" height="44" viewBox="0 0 34 34" aria-hidden="true"><rect x="1" y="1" width="32" height="32" rx="7" fill="#2F2A25"/><use href="#pin" fill="#E8A33D"/></svg></div>
  <h2>The headline figures</h2>
  <dl class="rp-kpis">
    <div><dt>Sales, 90 days</dt><dd>{d["sales_count"]:,}</dd></div>
    <div><dt>Sales value</dt><dd>AED {d["sales_value"] / 1e9:.1f}bn</dd></div>
    <div><dt>Off-plan share</dt><dd>{d["offplan_share"]}%</dd></div>
    <div><dt>Apartments, per sq ft</dt><dd>AED {d["median_psf_units"]:,}</dd></div>
    <div><dt>Flat rent, a year</dt><dd>AED {d["median_rent_flats"]:,}</dd></div>
  </dl>
  <p>Sales are registered transactions from {s0:%-d %B} to {s1:%-d %B %Y}. Rents are Ejari contracts from {r0:%-d %B} to {r1:%-d %B %Y}. Prices and rents are medians.</p>
  <h2>Registered sales by month, {months[0]["month"][:4] if months else ""}</h2>
  <div class="rp-bars" style="--n:{len(months)}" aria-hidden="true">{bars}</div><div class="rp-ml" style="--n:{len(months)}" aria-hidden="true">{mlabels}</div>
  <div class="rp-scroll"><table class="rp-t rp-mt" style="margin-top:14px"><thead><tr><th>Month</th><th>Sales</th></tr></thead><tbody>{mrows}</tbody></table></div>
  <p class="rp-note" style="margin-top:8px">The current month is not complete, and late registrations are still arriving.</p>
  <h2>The eight communities we cover</h2>
  <div class="rp-scroll"><table class="rp-t"><thead><tr><th>Community</th><th>All sales, 90 days</th><th>AED / sq ft, apartments</th><th>Off-plan, homes</th><th>Flat rent, AED a year</th></tr></thead><tbody>{crows}</tbody></table></div>
  <h2>Most traded areas</h2>
  <div class="rp-scroll"><table class="rp-t"><thead><tr><th>Area</th><th>Home sales, 90 days</th><th>AED / sq ft, apartments</th><th>1-bed, typical price</th><th>2-bed, typical price</th></tr></thead><tbody>{arows}</tbody></table></div>
  <h2>Highest gross yields, apartments</h2>
  <p class="rp-note">Areas with 300 or more sales in 90 days. Gross yield is median rent per sq ft divided by median price per sq ft, before service charges and fees.</p>
  <div class="rp-scroll"><table class="rp-t"><thead><tr><th>Area</th><th>Gross yield</th><th>AED / sq ft</th><th>Sales, 90 days</th></tr></thead><tbody>{yrows}</tbody></table></div>
  <h2>About this report</h2>
  <p>Every figure comes from the Dubai Land Department's open data: registered sale transactions and Ejari rental contracts. We do not use asking prices from property portals. Recent figures can change as late registrations arrive. This is market information, not a valuation or investment advice.</p>
  <p>Plotmark Real Estate L.L.C · BurJuman Centre, Al Mankhool, Dubai · enquiries@plotmark.ae · plotmark.ae</p>
</div>'''

    main = f'''<main id="top">
<div class="wrap crumbs"><a href="/">Home</a> / <a href="/market/">Market trends</a> / Market report</div>
<section class="m-hero" aria-labelledby="rp-title">
  <div class="wrap">
    <h1 class="eyebrow" id="rp-title">Dubai property market report</h1>
    <p class="display">{esc(edition)}, <span class="l">in one report.</span></p>
    <p class="lead">Sales, prices per sq ft, rents and yields across Dubai, from registered Dubai Land Department transactions. Free to read and save as a PDF.</p>
  </div>
</section>
<section class="block" style="padding-top:0" id="rp-gate-sec" aria-label="Get the report">
  <div class="wrap rp-grid">
    <div class="v-card">
      <h2>What's inside</h2>
      <ul class="rp-list">
        <li>Sales, value, off-plan share, price per sq ft and rent across Dubai</li>
        <li>Registered sales month by month this year</li>
        <li>The eight main communities side by side</li>
        <li>The ten most traded areas, with typical 1- and 2-bed prices</li>
        <li>The ten highest apartment yields</li>
      </ul>
      <p class="rp-note" style="margin-top:14px">Updated every Monday. Data to {s1:%-d %B %Y}.</p>
    </div>
    <div class="v-card rp-gate">
      <h2>Get the report</h2><p class="sub">Opens straight away on this page. We'll also send you next month's edition.</p>
      <form id="rp-form" class="vf" novalidate>
          {CONTACT_FIELDS}
          <div class="full" style="display:flex;flex-wrap:wrap;align-items:center;gap:14px"><button class="btn btn-ink" type="submit">Open the report</button><span class="v-note" id="rp-note" role="status"></span></div>
      </form>
    </div>
  </div>
</section>
<section class="block" style="padding-top:0" aria-label="Report">
  <div class="wrap">
    <div class="rp-actions" id="rp-actions" hidden><button class="btn btn-ink" type="button" id="rp-pdf">Save as PDF</button><a class="btn btn-line" href="/price-alerts/">Set a price alert</a></div>
    {doc}
  </div>
</section>
</main>
<script>
(function(){{
  var $=function(s){{return document.querySelector(s)}};
  {LEAD_JS}
  function open_(){{$('#rp-doc').hidden=false;$('#rp-actions').hidden=false;var g=$('#rp-gate-sec');if(g)g.style.display='none'}}
  try{{if(localStorage.getItem('pm_report')==='1')open_()}}catch(e){{}}
  $('#rp-pdf').addEventListener('click',function(){{window.print()}});
  var f=$('#rp-form');
  f.addEventListener('submit',function(e){{
    e.preventDefault();var note=$('#rp-note'),btn=f.querySelector('button[type=submit]'),c=check(f,note);if(!c)return;
    btn.disabled=true;note.textContent='Opening…';
    lead('Market report download from plotmark.ae',c.name,c.email,c.wa,'Market report','Downloaded the Dubai market report ({esc(edition)}). Wants the monthly edition by '+c.pref+'.\\nReply on WhatsApp: https://wa.me/'+c.wa.slice(1)).then(function(){{
      try{{localStorage.setItem('pm_report','1')}}catch(e){{}}
      open_();$('#rp-doc').scrollIntoView({{behavior:'smooth'}});
    }});
  }});
}})();
</script>'''
    os.makedirs('market-report', exist_ok=True)
    open('market-report/index.html', 'w').write(top + main + bottom.replace('</body>', '<script src="/advisor.js" defer></script>\n</body>', 1))
    print('rendered market report', edition)


def alerts_page(shell, w):
    comm = list((w.get('communities') or {}).keys())
    url = 'https://plotmark.ae/price-alerts/'
    title = 'Dubai Property Price Alerts by Area | Plotmark'
    desc = 'Get a monthly update on prices and rents in the Dubai area you are watching, from registered Dubai Land Department sales. By WhatsApp or email.'
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": "Dubai property price alerts", "description": desc, "url": url,
           "provider": {"@id": "https://plotmark.ae/#agency"}, "isBasedOn": DLD},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://plotmark.ae/"},
              {"@type": "ListItem", "position": 2, "name": "Price alerts", "item": url}]}]
    top, bottom = shell(title, desc, url, 'Dubai property price alerts | Plotmark', ld, CSS, None)
    opts = ''.join(f'<option value="{esc(n)}">{esc(n)}</option>' for n in comm)
    main = f'''<main id="top">
<div class="wrap crumbs"><a href="/">Home</a> / Price alerts</div>
<section class="m-hero" aria-labelledby="al-title">
  <div class="wrap">
    <h1 class="eyebrow" id="al-title">Dubai property price alerts</h1>
    <p class="display">Watch an area. <span class="l">We'll send the numbers.</span></p>
    <p class="lead">Tell us the area and the home you're watching. Once a month we send what similar homes sold and rented for, and when a price looks below the market.</p>
  </div>
</section>
<section class="block" style="padding-top:0" aria-label="Set an alert">
  <div class="wrap rp-grid">
    <div class="v-card">
      <h2>What you get</h2>
      <ul class="rp-list">
        <li>The median price per sq ft for your area and home type, and how it moved</li>
        <li>The typical rent and gross yield</li>
        <li>Recent registered sales of similar homes</li>
        <li>Homes priced below most comparable sales, when we see them</li>
      </ul>
      <p class="rp-note" style="margin-top:14px">From Dubai Land Department and Ejari data only. Stop any time by replying "stop".</p>
      <p style="margin-top:18px"><a class="btn btn-line" href="/market-report/">Read this month's market report</a></p>
    </div>
    <div class="v-card">
      <h2>Set your alert</h2><p class="sub">Takes 30 seconds.</p>
      <form id="al-form" class="vf" novalidate>
          <label class="full">Area<select name="area" id="al-area"><optgroup label="Communities we cover">{opts}</optgroup><optgroup label="Other"><option value="All of Dubai">All of Dubai</option><option value="Other">Another area (tell us below)</option></optgroup></select></label>
          <label>Home type<select name="type"><option>Apartment</option><option>Villa / townhouse</option></select></label>
          <label>Bedrooms<select name="beds"><option>Any</option><option>Studio</option><option>1</option><option>2</option><option>3</option><option>4+</option></select></label>
          <label>Ready or off-plan<select name="status"><option>Both</option><option>Ready</option><option>Off-plan</option></select></label>
          <label>Budget, AED (optional)<input name="budget" inputmode="numeric" placeholder="e.g. 1,500,000"></label>
          <label class="full">Building or other area (optional)<input name="note" placeholder="e.g. Marina Gate, or Arjan"></label>
          {CONTACT_FIELDS}
          <div class="full" style="display:flex;flex-wrap:wrap;align-items:center;gap:14px"><button class="btn btn-ink" type="submit">Set my alert</button><span class="v-note" id="al-note" role="status"></span></div>
      </form>
    </div>
  </div>
</section>
<section class="block" style="padding-top:0"><div class="wrap">
  <p class="method">Alerts are market information from registered transactions, not a valuation or investment advice. We use your details only to send the alert and reply to you. Want an answer now? Try the <a href="/price-check/">price check</a> or the <a href="/valuation/">instant valuation</a>.</p>
</div></section>
</main>
<script>
(function(){{
  var $=function(s){{return document.querySelector(s)}};
  {LEAD_JS}
  try{{var q=new URLSearchParams(location.search).get('area');if(q){{var s=$('#al-area');for(var i=0;i<s.options.length;i++)if(s.options[i].value===q)s.value=q}}}}catch(e){{}}
  var f=$('#al-form');
  f.addEventListener('submit',function(e){{
    e.preventDefault();var note=$('#al-note'),btn=f.querySelector('button[type=submit]'),c=check(f,note);if(!c)return;
    var d=c.d,area=d.get('area');
    var msg='Price alert: '+area+', '+d.get('type')+', bedrooms '+d.get('beds')+', '+d.get('status')+(d.get('budget')?', budget AED '+d.get('budget'):'')+((d.get('note')||'').trim()?', '+d.get('note').trim():'')+'. Monthly, by '+c.pref+'.\\nReply on WhatsApp: https://wa.me/'+c.wa.slice(1);
    btn.disabled=true;note.textContent='Saving…';
    lead('Price alert from plotmark.ae',c.name,c.email,c.wa,'Price alert',msg).then(function(ok){{
      if(ok){{f.outerHTML='<div class="v-thanks"><b>Your alert is set.</b> The first update for '+area.replace(/[<>&]/g,'')+' comes within a few days, by '+c.pref+'.</div>'}}
      else{{btn.disabled=false;note.textContent='Sorry, that did not send. Please email enquiries@plotmark.ae.'}}
    }});
  }});
}})();
</script>'''
    os.makedirs('price-alerts', exist_ok=True)
    open('price-alerts/index.html', 'w').write(top + main + bottom.replace('</body>', '<script src="/advisor.js" defer></script>\n</body>', 1))
    print('rendered price alerts')


def build(shell):
    w = latest()
    report_page(shell, w)
    alerts_page(shell, w)
