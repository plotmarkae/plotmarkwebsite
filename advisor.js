/* Plotmark: "Speak to an advisor" button and form on every page.
   Sends the request to the CRM (submit_website_lead, add-only) and to enquiries@plotmark.ae (Formspree).
   New CRM leads also trigger a WhatsApp alert to the owner from inside the database (key never on the website). */
(function () {
  if (window.__plotmarkAdvisor) return; window.__plotmarkAdvisor = 1;
  var FORM = 'https://formspree.io/f/xvkadeey', CRM = 'https://xkyxwfdgnkvmmwanegax.supabase.co', KEY = 'sb_publishable_haAnDdVKW9zlIZZa32TQHw_lWCAjMmF';
  var L = (document.documentElement.lang || 'en').slice(0, 2), RTL = document.documentElement.dir === 'rtl';
  var S = {
    en: { btn: 'Speak to an advisor', h: 'Speak to an advisor', p: 'Ask anything about buying, selling or renting in Dubai. An advisor replies to you personally.', name: 'Full name', email: 'Email', phone: 'Phone (optional)', msg: 'Your question', msg_ph: 'e.g. Is now a good time to buy a 2-bed in JVC?', send: 'Send to an advisor', sending: 'Sending…', ok: 'Thank you. An advisor will get back to you shortly.', fail: 'Sorry, that did not go through. Please email enquiries@plotmark.ae.', need: 'Please add your name, a valid email and your question.', close: 'Close' },
    ar: { btn: 'تحدث إلى مستشار', h: 'تحدث إلى مستشار', p: 'اسأل عن أي شيء يخص الشراء أو البيع أو الإيجار في دبي. يرد عليك أحد مستشارينا شخصياً.', name: 'الاسم الكامل', email: 'البريد الإلكتروني', phone: 'الهاتف (اختياري)', msg: 'سؤالك', msg_ph: 'مثلاً: هل الوقت مناسب لشراء شقة بغرفتين في قرية جميرا الدائرية؟', send: 'أرسل إلى مستشار', sending: 'جارٍ الإرسال…', ok: 'شكراً لك. سيتواصل معك أحد مستشارينا قريباً.', fail: 'عذراً، لم يتم الإرسال. يرجى مراسلتنا على enquiries@plotmark.ae.', need: 'يرجى إدخال اسمك وبريد إلكتروني صحيح وسؤالك.', close: 'إغلاق' },
    ru: { btn: 'Связаться с консультантом', h: 'Связаться с консультантом', p: 'Спросите о покупке, продаже или аренде в Дубае. Консультант ответит вам лично.', name: 'Имя и фамилия', email: 'Email', phone: 'Телефон (необязательно)', msg: 'Ваш вопрос', msg_ph: 'Например: стоит ли сейчас покупать квартиру с 2 спальнями в JVC?', send: 'Отправить консультанту', sending: 'Отправка…', ok: 'Спасибо. Консультант скоро свяжется с вами.', fail: 'Не удалось отправить. Напишите нам на enquiries@plotmark.ae.', need: 'Укажите имя, корректный email и ваш вопрос.', close: 'Закрыть' },
    zh: { btn: '咨询顾问', h: '咨询顾问', p: '关于迪拜买房、卖房或租房的任何问题都可以问。顾问会亲自回复您。', name: '姓名', email: '电子邮件', phone: '电话（可选）', msg: '您的问题', msg_ph: '例如：现在适合在 JVC 买两居室吗？', send: '发送给顾问', sending: '发送中…', ok: '谢谢！顾问会尽快与您联系。', fail: '抱歉，发送失败。请发邮件至 enquiries@plotmark.ae。', need: '请填写姓名、有效的电子邮件和您的问题。', close: '关闭' }
  };
  var T = S[L] || S.en, NAME = { en: 'English', ar: 'Arabic', ru: 'Russian', zh: 'Chinese' }[L] || 'English';
  var css = '.pm-adv-btn{position:fixed;bottom:22px;' + (RTL ? 'left' : 'right') + ':22px;z-index:60;display:flex;align-items:center;gap:10px;padding:13px 20px 13px 16px;border:0;border-radius:999px;background:#2F2A25;color:#F7F2EE;font:600 14.5px/1 Sora,system-ui,sans-serif;box-shadow:0 12px 30px -10px rgba(47,42,37,.55);cursor:pointer;transition:transform .2s}' +
    '.pm-adv-btn:hover{transform:translateY(-2px)}.pm-adv-btn i{width:9px;height:9px;border-radius:50%;background:#E8A33D;box-shadow:0 0 0 4px rgba(232,163,61,.25)}' +
    '.pm-adv{position:fixed;bottom:88px;' + (RTL ? 'left' : 'right') + ':22px;z-index:61;width:min(380px,calc(100vw - 32px));max-height:calc(100vh - 120px);overflow:auto;background:#FDFBF9;border-radius:22px;box-shadow:0 30px 70px -20px rgba(47,42,37,.45);padding:24px;font-family:Sora,system-ui,sans-serif;color:#2F2A25}' +
    '.pm-adv[hidden]{display:none}.pm-adv h2{font-size:19px;margin:0 0 6px;letter-spacing:-.02em}.pm-adv p{font-size:13.5px;line-height:1.55;color:#6B6159;margin:0 0 14px}' +
    '.pm-adv label{display:block;font-size:12.5px;font-weight:600;margin:0 0 10px}.pm-adv input,.pm-adv textarea{display:block;width:100%;box-sizing:border-box;margin-top:5px;padding:11px 13px;border:1px solid #E6DDD3;border-radius:12px;background:#fff;font:400 14px Sora,system-ui,sans-serif;color:#2F2A25}' +
    '.pm-adv textarea{min-height:84px;resize:vertical}.pm-adv input:focus,.pm-adv textarea:focus{outline:2px solid #E8A33D;outline-offset:1px}' +
    '.pm-adv .pm-send{width:100%;margin-top:4px;padding:13px;border:0;border-radius:999px;background:#2F2A25;color:#F7F2EE;font:600 14.5px Sora,system-ui,sans-serif;cursor:pointer}.pm-adv .pm-send:disabled{opacity:.6}' +
    '.pm-adv .pm-x{position:absolute;top:14px;' + (RTL ? 'left' : 'right') + ':14px;width:32px;height:32px;border:0;border-radius:50%;background:rgba(47,42,37,.07);font-size:18px;line-height:1;cursor:pointer;color:#2F2A25}' +
    '.pm-adv .pm-note{font-size:12.5px;margin:10px 0 0;min-height:1em;color:#8A5A12}.pm-adv .pm-ok{font-size:15px;line-height:1.6;color:#2F2A25;margin:8px 0 4px}' +
    '@media (max-width:640px){.pm-adv-btn{bottom:14px;' + (RTL ? 'left' : 'right') + ':14px;padding:12px 16px 12px 14px;font-size:13.5px}.pm-adv{left:8px;right:8px;width:auto;bottom:72px;max-height:calc(100vh - 100px)}}' +
    '@media print{.pm-adv-btn,.pm-adv{display:none!important}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  var b = document.createElement('button'); b.type = 'button'; b.className = 'pm-adv-btn'; b.setAttribute('aria-haspopup', 'dialog'); b.innerHTML = '<i aria-hidden="true"></i><span></span>'; b.lastChild.textContent = T.btn;
  var box = document.createElement('div'); box.className = 'pm-adv'; box.hidden = true; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', T.h);
  function e(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  box.innerHTML = '<button type="button" class="pm-x" aria-label="' + e(T.close) + '">×</button><h2>' + e(T.h) + '</h2><p>' + e(T.p) + '</p>' +
    '<form novalidate><p hidden><input name="_gotcha" tabindex="-1" autocomplete="off"></p>' +
    '<label>' + e(T.name) + '<input name="name" autocomplete="name" required></label>' +
    '<label>' + e(T.email) + '<input name="email" type="email" autocomplete="email" required></label>' +
    '<label>' + e(T.phone) + '<input name="phone" type="tel" autocomplete="tel"></label>' +
    '<label>' + e(T.msg) + '<textarea name="message" required placeholder="' + e(T.msg_ph) + '"></textarea></label>' +
    '<button class="pm-send" type="submit">' + e(T.send) + '</button><p class="pm-note" role="status"></p></form>';
  document.body.appendChild(box); document.body.appendChild(b);
  function open(v) { box.hidden = !v; b.setAttribute('aria-expanded', v ? 'true' : 'false'); if (v) { var f = box.querySelector('input[name=name]'); if (f) setTimeout(function () { f.focus(); }, 30); } }
  b.addEventListener('click', function () { open(box.hidden); });
  box.querySelector('.pm-x').addEventListener('click', function () { open(false); b.focus(); });
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && !box.hidden) { open(false); b.focus(); } });
  document.querySelectorAll('a[href="#advisor"],[data-advisor]').forEach(function (a) { a.addEventListener('click', function (ev) { ev.preventDefault(); open(true); }); });
  var form = box.querySelector('form'), note = box.querySelector('.pm-note'), send = box.querySelector('.pm-send');
  form.addEventListener('submit', function (ev) {
    ev.preventDefault(); var d = new FormData(form); if ((d.get('_gotcha') || '').trim()) return;
    var name = (d.get('name') || '').trim(), email = (d.get('email') || '').trim(), phone = (d.get('phone') || '').trim(), msg = (d.get('message') || '').trim();
    if (name.length < 2 || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email) || msg.length < 2) { note.textContent = T.need; return; }
    send.disabled = true; note.textContent = T.sending;
    var body = 'Advisor request (' + NAME + ' site). ' + msg + '\nPage: ' + document.title;
    var mail = new FormData(); mail.append('_subject', 'Advisor request from plotmark.ae (' + NAME + ')'); mail.append('name', name); mail.append('email', email); mail.append('phone', phone); mail.append('interest', 'Advisor'); mail.append('message', body); mail.append('page', location.pathname);
    var p1 = fetch(FORM, { method: 'POST', body: mail, headers: { 'Accept': 'application/json' } }).then(function (r) { return r.ok; }).catch(function () { return false; });
    var p2 = fetch(CRM + '/rest/v1/rpc/submit_website_lead', { method: 'POST', headers: { 'Content-Type': 'application/json', 'apikey': KEY, 'Authorization': 'Bearer ' + KEY },
      body: JSON.stringify({ p_name: name, p_email: email, p_phone: phone || null, p_interest: 'Advisor', p_message: body, p_page: location.pathname }) }).then(function (r) { return r.ok; }).catch(function () { return false; });
    Promise.all([p1, p2]).then(function (r) {
      if (r[0] || r[1]) { form.outerHTML = '<p class="pm-ok">' + e(T.ok) + '</p>'; } else { send.disabled = false; note.textContent = T.fail; }
    });
  });
})();
