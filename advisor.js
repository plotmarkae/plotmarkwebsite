/* Plotmark: "Speak to an advisor" button and form on every page.
   Dubai standard: name, email and WhatsApp/phone number (with country code) are all required.
   The visitor also picks how they prefer to be answered (WhatsApp or email).
   WA: Plotmark's WhatsApp Business number, digits only with country code (e.g. 9715XXXXXXXX).
   When set, a "WhatsApp us now" button opens a chat directly, above the form. Empty = button hidden.
   Sends the request to the CRM (submit_website_lead, add-only) and to enquiries@plotmark.ae (Formspree).
   New CRM leads also trigger a WhatsApp alert to the owner from inside the database (key never on the website). */
(function () {
  if (window.__plotmarkAdvisor) return; window.__plotmarkAdvisor = 1;
  var WA = '971522881983';
  var FORM = 'https://formspree.io/f/xvkadeey', CRM = 'https://xkyxwfdgnkvmmwanegax.supabase.co', KEY = 'sb_publishable_haAnDdVKW9zlIZZa32TQHw_lWCAjMmF';
  var L = (document.documentElement.lang || 'en').slice(0, 2), RTL = document.documentElement.dir === 'rtl';
  var S = {
    en: { btn: 'Speak to an advisor', h: 'Speak to an advisor', p: 'Ask anything about buying, selling or renting in Dubai. An advisor replies to you personally.', name: 'Full name', email: 'Email', phone: 'Phone (optional)', msg: 'Your question', msg_ph: 'e.g. Is now a good time to buy a 2-bed in JVC?', send: 'Send to an advisor', sending: 'Sending…', ok: 'Thank you. An advisor will get back to you shortly.', fail: 'Sorry, that did not go through. Please email enquiries@plotmark.ae.', need: 'Please add your name, a valid email and your question.', close: 'Close' , via: 'I prefer a reply by', wa: 'WhatsApp', em: 'Email', email_o: 'Email (optional)', wan: 'WhatsApp number', ph: '+971 50 123 4567', wa_now: 'WhatsApp us now', wa_now_s: 'Usually the fastest reply', or_form: 'or leave your details', wa_msg: 'Hello Plotmark, I would like to speak to an advisor.', need_all: 'Please add your name, a valid email, your WhatsApp number with country code and your question.', need_wa: 'Please add your name, your WhatsApp number with country code and your question.', need_em: 'Please add your name, a valid email and your question.', ok_wa: 'Thank you. An advisor will message you on WhatsApp shortly.', ok_em: 'Thank you. An advisor will reply to you by email shortly.' },
    ar: { btn: 'تحدث إلى مستشار', h: 'تحدث إلى مستشار', p: 'اسأل عن أي شيء يخص الشراء أو البيع أو الإيجار في دبي. يرد عليك أحد مستشارينا شخصياً.', name: 'الاسم الكامل', email: 'البريد الإلكتروني', phone: 'الهاتف (اختياري)', msg: 'سؤالك', msg_ph: 'مثلاً: هل الوقت مناسب لشراء شقة بغرفتين في قرية جميرا الدائرية؟', send: 'أرسل إلى مستشار', sending: 'جارٍ الإرسال…', ok: 'شكراً لك. سيتواصل معك أحد مستشارينا قريباً.', fail: 'عذراً، لم يتم الإرسال. يرجى مراسلتنا على enquiries@plotmark.ae.', need: 'يرجى إدخال اسمك وبريد إلكتروني صحيح وسؤالك.', close: 'إغلاق' , via: 'أفضّل الرد عبر', wa: 'واتساب', em: 'البريد الإلكتروني', email_o: 'البريد الإلكتروني (اختياري)', wan: 'رقم واتساب', ph: '+971 50 123 4567', wa_now: 'راسلنا على واتساب الآن', wa_now_s: 'عادةً أسرع رد', or_form: 'أو اترك بياناتك', wa_msg: 'مرحباً بلوت مارك، أود التحدث إلى مستشار.', need_all: 'يرجى إدخال اسمك وبريد إلكتروني صحيح ورقم واتساب مع رمز الدولة وسؤالك.', need_wa: 'يرجى إدخال اسمك ورقم واتساب مع رمز الدولة وسؤالك.', need_em: 'يرجى إدخال اسمك وبريد إلكتروني صحيح وسؤالك.', ok_wa: 'شكراً لك. سيراسلك أحد مستشارينا عبر واتساب قريباً.', ok_em: 'شكراً لك. سيرد عليك أحد مستشارينا بالبريد الإلكتروني قريباً.' },
    ru: { btn: 'Связаться с консультантом', h: 'Связаться с консультантом', p: 'Спросите о покупке, продаже или аренде в Дубае. Консультант ответит вам лично.', name: 'Имя и фамилия', email: 'Эл. почта', phone: 'Телефон (необязательно)', msg: 'Ваш вопрос', msg_ph: 'Например: стоит ли сейчас покупать квартиру с 2 спальнями в JVC?', send: 'Отправить консультанту', sending: 'Отправка…', ok: 'Спасибо. Консультант скоро свяжется с вами.', fail: 'Не удалось отправить. Напишите нам на enquiries@plotmark.ae.', need: 'Укажите имя, корректный адрес почты и ваш вопрос.', close: 'Закрыть' , via: 'Предпочитаю ответ через', wa: 'WhatsApp', em: 'Почта', email_o: 'Эл. почта (необязательно)', wan: 'Номер WhatsApp', ph: '+971 50 123 4567', wa_now: 'Написать в WhatsApp', wa_now_s: 'Обычно самый быстрый ответ', or_form: 'или оставьте свои данные', wa_msg: 'Здравствуйте, Plotmark! Я хотел(а) бы поговорить с консультантом.', need_all: 'Укажите имя, корректный адрес почты, номер WhatsApp с кодом страны и ваш вопрос.', need_wa: 'Укажите имя, номер WhatsApp с кодом страны и ваш вопрос.', need_em: 'Укажите имя, корректный адрес почты и ваш вопрос.', ok_wa: 'Спасибо. Консультант скоро напишет вам в WhatsApp.', ok_em: 'Спасибо. Консультант скоро ответит вам по почте.' },
    zh: { btn: '咨询顾问', h: '咨询顾问', p: '关于迪拜买房、卖房或租房的任何问题都可以问。顾问会亲自回复您。', name: '姓名', email: '电子邮箱', phone: '电话（可选）', msg: '您的问题', msg_ph: '例如：现在适合在 JVC 买两居室吗？', send: '发送给顾问', sending: '发送中…', ok: '谢谢！顾问会尽快与您联系。', fail: '抱歉，发送失败。请发邮件至 enquiries@plotmark.ae。', need: '请填写姓名、有效的电子邮箱和您的问题。', close: '关闭' , via: '首选回复方式', wa: 'WhatsApp', em: '邮件', email_o: '电子邮箱（可选）', wan: 'WhatsApp 号码', ph: '+971 50 123 4567', wa_now: '立即 WhatsApp 联系我们', wa_now_s: '通常回复最快', or_form: '或留下您的联系方式', wa_msg: '您好 Plotmark，我想咨询顾问。', need_all: '请填写姓名、有效的电子邮箱、带国家区号的 WhatsApp 号码和您的问题。', need_wa: '请填写姓名、带国家区号的 WhatsApp 号码和您的问题。', need_em: '请填写姓名、有效的电子邮箱和您的问题。', ok_wa: '谢谢！顾问会尽快通过 WhatsApp 联系您。', ok_em: '谢谢！顾问会尽快通过邮件回复您。' }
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
    '.pm-via{display:flex;gap:6px;margin:0 0 14px;padding:4px;border-radius:999px;background:rgba(47,42,37,.06)}.pm-via b{display:block;font-size:12.5px;font-weight:600;margin:0 0 6px}.pm-via button{flex:1;padding:9px 10px;border:0;border-radius:999px;background:none;font:600 13.5px Sora,system-ui,sans-serif;color:#6B6159;cursor:pointer}.pm-via button[aria-pressed=true]{background:#2F2A25;color:#F7F2EE}.pm-via button[aria-pressed=true].w{background:#1F8B4C}' +
    '.pm-wa{display:flex;align-items:center;gap:12px;width:100%;box-sizing:border-box;padding:13px 16px;margin:2px 0 6px;border-radius:16px;background:#1F8B4C;color:#fff;text-decoration:none;font:600 15px Sora,system-ui,sans-serif}.pm-wa:hover{background:#18733F}.pm-wa svg{flex:none;width:26px;height:26px;fill:#fff}.pm-wa small{display:block;font-weight:400;font-size:12px;opacity:.85;margin-top:2px}.pm-or{display:flex;align-items:center;gap:10px;margin:12px 0 14px;font-size:12px;color:#8C8178}.pm-or:before,.pm-or:after{content:"";flex:1;height:1px;background:#E6DDD3}' +
    '@media print{.pm-adv-btn,.pm-adv{display:none!important}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  var b = document.createElement('button'); b.type = 'button'; b.className = 'pm-adv-btn'; b.setAttribute('aria-haspopup', 'dialog'); b.innerHTML = '<i aria-hidden="true"></i><span></span>'; b.lastChild.textContent = T.btn;
  var box = document.createElement('div'); box.className = 'pm-adv'; box.hidden = true; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', T.h);
  function e(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  box.innerHTML = '<button type="button" class="pm-x" aria-label="' + e(T.close) + '">×</button><h2>' + e(T.h) + '</h2><p>' + e(T.p) + '</p>' +
    (WA ? '<a class="pm-wa" target="_blank" rel="noopener" href="https://wa.me/' + WA + '?text=' + encodeURIComponent(T.wa_msg + '\n' + document.title + '\n' + location.href.split('#')[0]) + '"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.6.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3z"/></svg><span>' + e(T.wa_now) + '<small>' + e(T.wa_now_s) + '</small></span></a><p class="pm-or">' + e(T.or_form) + '</p>' : '') +
    '<form novalidate><p hidden><input name="_gotcha" tabindex="-1" autocomplete="off"></p>' +
    '<label>' + e(T.name) + '<input name="name" autocomplete="name" required></label>' +
    '<label><span class="pm-l-em">' + e(T.email_o) + '</span><input name="email" type="email" autocomplete="email"></label>' +
    '<label><span class="pm-l-ph">' + e(T.wan) + '</span><input name="phone" type="tel" autocomplete="tel" inputmode="tel" dir="ltr" placeholder="' + e(T.ph) + '"></label>' +
    '<p style="font-size:12.5px;font-weight:600;color:#2F2A25;margin:0 0 6px">' + e(T.via) + '</p><div class="pm-via" role="group" aria-label="' + e(T.via) + '"><button type="button" class="w" data-via="wa" aria-pressed="true">' + e(T.wa) + '</button><button type="button" data-via="em" aria-pressed="false">' + e(T.em) + '</button></div>' +
    '<label>' + e(T.msg) + '<textarea name="message" required placeholder="' + e(T.msg_ph) + '"></textarea></label>' +
    '<button class="pm-send" type="submit">' + e(T.send) + '</button><p class="pm-note" role="status"></p></form>';
  document.body.appendChild(box); document.body.appendChild(b);
  function open(v) { box.hidden = !v; b.setAttribute('aria-expanded', v ? 'true' : 'false'); if (v && !WA) { var f = box.querySelector('input[name=name]'); if (f) setTimeout(function () { f.focus(); }, 30); } }
  b.addEventListener('click', function () { open(box.hidden); });
  box.querySelector('.pm-x').addEventListener('click', function () { open(false); b.focus(); });
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && !box.hidden) { open(false); b.focus(); } });
  document.querySelectorAll('a[href="#advisor"],[data-advisor]').forEach(function (a) { a.addEventListener('click', function (ev) { ev.preventDefault(); open(true); }); });
  var VIA = 'wa', lPh = box.querySelector('.pm-l-ph'), lEm = box.querySelector('.pm-l-em');
  function setVia(v) {
    VIA = v; box.querySelectorAll('.pm-via button').forEach(function (x) { x.setAttribute('aria-pressed', x.getAttribute('data-via') === v ? 'true' : 'false'); });
    lPh.textContent = T.wan; lEm.textContent = T.email;
    var ph = box.querySelector('input[name=phone]'), em = box.querySelector('input[name=email]'); if (ph) ph.required = true; if (em) em.required = true;
    var n = box.querySelector('.pm-note'); if (n) n.textContent = '';
  }
  box.querySelectorAll('.pm-via button').forEach(function (x) { x.addEventListener('click', function () { setVia(x.getAttribute('data-via')); }); });
  setVia('wa');
  var form = box.querySelector('form'), note = box.querySelector('.pm-note'), send = box.querySelector('.pm-send');
  form.addEventListener('submit', function (ev) {
    ev.preventDefault(); var d = new FormData(form); if ((d.get('_gotcha') || '').trim()) return;
    var name = (d.get('name') || '').trim(), email = (d.get('email') || '').trim(), phone = (d.get('phone') || '').trim(), msg = (d.get('message') || '').trim();
    var wa = phone.replace(/[^\d+]/g, '').replace(/^\+/, '').replace(/^00/, '');
    if (/^05\d{8}$/.test(wa)) wa = '971' + wa.slice(1);
    var okEmail = /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email), okWa = /^[1-9]\d{7,14}$/.test(wa);
    if (name.length < 2 || !okEmail || !okWa || msg.length < 2) { note.textContent = T.need_all; return; }
    if (okWa) phone = '+' + wa;
    send.disabled = true; note.textContent = T.sending;
    var body = 'Advisor request (' + NAME + ' site). Reply by ' + (VIA === 'wa' ? 'WhatsApp' : 'email') + '. ' + msg + '\nPage: ' + document.title + (okWa ? '\nReply on WhatsApp: https://wa.me/' + wa : '');
    var mail = new FormData(); mail.append('_subject', (VIA === 'wa' ? 'WhatsApp' : 'Email') + ' advisor request from plotmark.ae (' + NAME + ')'); mail.append('reply_by', VIA === 'wa' ? 'WhatsApp' : 'Email'); if (okWa) mail.append('whatsapp', 'https://wa.me/' + wa); if (email) mail.append('_replyto', email); mail.append('name', name); mail.append('email', email); mail.append('phone', phone); mail.append('interest', 'Advisor'); mail.append('message', body); mail.append('page', location.pathname);
    var p1 = fetch(FORM, { method: 'POST', body: mail, headers: { 'Accept': 'application/json' } }).then(function (r) { return r.ok; }).catch(function () { return false; });
    var p2 = fetch(CRM + '/rest/v1/rpc/submit_website_lead', { method: 'POST', headers: { 'Content-Type': 'application/json', 'apikey': KEY, 'Authorization': 'Bearer ' + KEY },
      body: JSON.stringify({ p_name: name, p_email: email || null, p_phone: phone || null, p_interest: VIA === 'wa' ? 'Advisor (WhatsApp)' : 'Advisor (email)', p_message: body, p_page: location.pathname }) }).then(function (r) { return r.ok; }).catch(function () { return false; });
    Promise.all([p1, p2]).then(function (r) {
      if (r[0] || r[1]) { var okT = VIA === 'wa' ? T.ok_wa : T.ok_em; box.querySelector('.pm-via') && box.querySelector('.pm-via').remove(); form.outerHTML = '<p class="pm-ok">' + e(okT) + '</p>'; } else { send.disabled = false; note.textContent = T.fail; }
    });
  });
})();
