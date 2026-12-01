/* Plotmark: "Speak to an advisor" button on every page.
   Visitors choose WhatsApp (opens a chat with a ready-written message) or email (the form below).
   Set WA to the WhatsApp Business number, digits only with country code (e.g. 9715XXXXXXXX).
   While WA is empty, only the email form is shown.
   Sends the request to the CRM (submit_website_lead, add-only) and to enquiries@plotmark.ae (Formspree).
   New CRM leads also trigger a WhatsApp alert to the owner from inside the database (key never on the website). */
(function () {
  if (window.__plotmarkAdvisor) return; window.__plotmarkAdvisor = 1;
  var WA = '';
  var FORM = 'https://formspree.io/f/xvkadeey', CRM = 'https://xkyxwfdgnkvmmwanegax.supabase.co', KEY = 'sb_publishable_haAnDdVKW9zlIZZa32TQHw_lWCAjMmF';
  var L = (document.documentElement.lang || 'en').slice(0, 2), RTL = document.documentElement.dir === 'rtl';
  var S = {
    en: { btn: 'Speak to an advisor', h: 'Speak to an advisor', name: 'Full name', email: 'Email', phone: 'WhatsApp number', phone_ph: '+971 50 123 4567', need: 'Please add your name, a valid email, your WhatsApp number with country code and your question.', p: 'Ask anything about buying, selling or renting in Dubai. An advisor replies to you personally on WhatsApp.', msg: 'Your question', msg_ph: 'e.g. Is now a good time to buy a 2-bed in JVC?', send: 'Send to an advisor', sending: 'Sending…', ok: 'Thank you. An advisor will message you on WhatsApp shortly.', fail: 'Sorry, that did not go through. Please email enquiries@plotmark.ae.', close: 'Close', how: 'How would you like to reach us?', wa: 'WhatsApp', wa_s: 'Chat now, fastest reply', em: 'Email', em_s: 'Send a message, we reply by email', wa_msg: 'Hello Plotmark, I would like to speak to an advisor.', back: 'Back' },
    ar: { btn: 'تحدث إلى مستشار', h: 'تحدث إلى مستشار', name: 'الاسم الكامل', email: 'البريد الإلكتروني', phone: 'رقم واتساب', phone_ph: '+971 50 123 4567', need: 'يرجى إدخال اسمك وبريد إلكتروني صحيح ورقم واتساب مع رمز الدولة وسؤالك.', p: 'اسأل عن أي شيء يخص الشراء أو البيع أو الإيجار في دبي. يرد عليك أحد مستشارينا شخصياً عبر واتساب.', msg: 'سؤالك', msg_ph: 'مثلاً: هل الوقت مناسب لشراء شقة بغرفتين في قرية جميرا الدائرية؟', send: 'أرسل إلى مستشار', sending: 'جارٍ الإرسال…', ok: 'شكراً لك. سيراسلك أحد مستشارينا عبر واتساب قريباً.', fail: 'عذراً، لم يتم الإرسال. يرجى مراسلتنا على enquiries@plotmark.ae.', close: 'إغلاق', how: 'كيف تفضّل التواصل معنا؟', wa: 'واتساب', wa_s: 'تحدث الآن، أسرع رد', em: 'البريد الإلكتروني', em_s: 'أرسل رسالة ونرد عليك بالبريد', wa_msg: 'مرحباً بلوت مارك، أود التحدث إلى مستشار.', back: 'رجوع' },
    ru: { btn: 'Связаться с консультантом', h: 'Связаться с консультантом', name: 'Имя и фамилия', email: 'Email', phone: 'Номер WhatsApp', phone_ph: '+971 50 123 4567', need: 'Укажите имя, корректный email, номер WhatsApp с кодом страны и ваш вопрос.', p: 'Спросите о покупке, продаже или аренде в Дубае. Консультант ответит вам лично в WhatsApp.', msg: 'Ваш вопрос', msg_ph: 'Например: стоит ли сейчас покупать квартиру с 2 спальнями в JVC?', send: 'Отправить консультанту', sending: 'Отправка…', ok: 'Спасибо. Консультант скоро напишет вам в WhatsApp.', fail: 'Не удалось отправить. Напишите нам на enquiries@plotmark.ae.', close: 'Закрыть', how: 'Как вам удобнее связаться?', wa: 'WhatsApp', wa_s: 'Чат сейчас, самый быстрый ответ', em: 'Email', em_s: 'Напишите, мы ответим по email', wa_msg: 'Здравствуйте, Plotmark! Я хотел(а) бы поговорить с консультантом.', back: 'Назад' },
    zh: { btn: '咨询顾问', h: '咨询顾问', name: '姓名', email: '电子邮件', phone: 'WhatsApp 号码', phone_ph: '+971 50 123 4567', need: '请填写姓名、有效的电子邮件、带国家区号的 WhatsApp 号码和您的问题。', p: '关于迪拜买房、卖房或租房的任何问题都可以问。顾问会通过 WhatsApp 亲自回复您。', msg: '您的问题', msg_ph: '例如：现在适合在 JVC 买两居室吗？', send: '发送给顾问', sending: '发送中…', ok: '谢谢！顾问会尽快通过 WhatsApp 联系您。', fail: '抱歉，发送失败。请发邮件至 enquiries@plotmark.ae。', close: '关闭', how: '您希望如何联系我们？', wa: 'WhatsApp', wa_s: '立即聊天，回复最快', em: '电子邮件', em_s: '留言，我们通过邮件回复', wa_msg: '您好 Plotmark，我想咨询顾问。', back: '返回' }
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
    '.pm-ch{display:grid;gap:10px;margin:4px 0 2px}.pm-ch button{display:flex;align-items:center;gap:14px;width:100%;text-align:' + (RTL ? 'right' : 'left') + ';padding:14px 16px;border:1px solid #E6DDD3;border-radius:16px;background:#fff;cursor:pointer;font:600 15px Sora,system-ui,sans-serif;color:#2F2A25;transition:border-color .2s,transform .2s}.pm-ch button:hover{border-color:#E8A33D;transform:translateY(-1px)}.pm-ch small{display:block;font-weight:400;font-size:12.5px;color:#6B6159;margin-top:3px}.pm-ch svg{flex:none;width:38px;height:38px;border-radius:12px;padding:9px;box-sizing:border-box}.pm-ch .w svg{background:#25D366;fill:#fff}.pm-ch .m svg{background:#2F2A25;fill:none;stroke:#F7F2EE;stroke-width:2}.pm-back{border:0;background:none;padding:0;margin:0 0 10px;font:600 12.5px Sora,system-ui,sans-serif;color:#8A5A12;cursor:pointer}.pm-back[hidden],.pm-ch[hidden],.pm-adv form[hidden]{display:none}' +
    '@media print{.pm-adv-btn,.pm-adv{display:none!important}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  var b = document.createElement('button'); b.type = 'button'; b.className = 'pm-adv-btn'; b.setAttribute('aria-haspopup', 'dialog'); b.innerHTML = '<i aria-hidden="true"></i><span></span>'; b.lastChild.textContent = T.btn;
  var box = document.createElement('div'); box.className = 'pm-adv'; box.hidden = true; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', T.h);
  function e(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  box.innerHTML = '<button type="button" class="pm-x" aria-label="' + e(T.close) + '">×</button><h2>' + e(T.h) + '</h2><p>' + e(T.p) + '</p>' +
    (WA ? '<div class="pm-ch"><p style="margin:0 0 4px;font-weight:600;color:#2F2A25">' + e(T.how) + '</p>' +
    '<button type="button" class="w"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.6.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3z"/></svg><span>' + e(T.wa) + '<small>' + e(T.wa_s) + '</small></span></button>' +
    '<button type="button" class="m"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg><span>' + e(T.em) + '<small>' + e(T.em_s) + '</small></span></button></div>' +
    '<button type="button" class="pm-back" hidden>← ' + e(T.back) + '</button>' : '') +
    '<form novalidate' + (WA ? ' hidden' : '') + '><p hidden><input name="_gotcha" tabindex="-1" autocomplete="off"></p>' +
    '<label>' + e(T.name) + '<input name="name" autocomplete="name" required></label>' +
    '<label>' + e(T.email) + '<input name="email" type="email" autocomplete="email" required></label>' +
    '<label>' + e(T.phone) + '<input name="phone" type="tel" autocomplete="tel" inputmode="tel" dir="ltr" required placeholder="' + e(T.phone_ph) + '"></label>' +
    '<label>' + e(T.msg) + '<textarea name="message" required placeholder="' + e(T.msg_ph) + '"></textarea></label>' +
    '<button class="pm-send" type="submit">' + e(T.send) + '</button><p class="pm-note" role="status"></p></form>';
  document.body.appendChild(box); document.body.appendChild(b);
  function open(v) { box.hidden = !v; b.setAttribute('aria-expanded', v ? 'true' : 'false'); if (v && box.querySelector('form[hidden]')) { var c = box.querySelector('.pm-ch button'); if (c) setTimeout(function () { c.focus(); }, 30); } else if (v) { var f = box.querySelector('input[name=name]'); if (f) setTimeout(function () { f.focus(); }, 30); } }
  b.addEventListener('click', function () { open(box.hidden); });
  box.querySelector('.pm-x').addEventListener('click', function () { open(false); b.focus(); });
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && !box.hidden) { open(false); b.focus(); } });
  document.querySelectorAll('a[href="#advisor"],[data-advisor]').forEach(function (a) { a.addEventListener('click', function (ev) { ev.preventDefault(); open(true); }); });
  var ch = box.querySelector('.pm-ch'), back = box.querySelector('.pm-back');
  function emailMode(v) { if (!ch) return; ch.hidden = v; back.hidden = !v; box.querySelector('form') && (box.querySelector('form').hidden = !v); if (v) { var f = box.querySelector('input[name=name]'); if (f) f.focus(); } }
  if (ch) {
    ch.querySelector('.w').addEventListener('click', function () {
      var txt = T.wa_msg + '\n' + document.title + '\n' + location.href.split('#')[0];
      window.open('https://wa.me/' + WA + '?text=' + encodeURIComponent(txt), '_blank', 'noopener');
    });
    ch.querySelector('.m').addEventListener('click', function () { emailMode(true); });
    back.addEventListener('click', function () { emailMode(false); });
  }
  var form = box.querySelector('form'), note = box.querySelector('.pm-note'), send = box.querySelector('.pm-send');
  form.addEventListener('submit', function (ev) {
    ev.preventDefault(); var d = new FormData(form); if ((d.get('_gotcha') || '').trim()) return;
    var name = (d.get('name') || '').trim(), email = (d.get('email') || '').trim(), phone = (d.get('phone') || '').trim(), msg = (d.get('message') || '').trim();
    var wa = phone.replace(/[^\d+]/g, '').replace(/^\+/, '').replace(/^00/, '');
    if (/^05\d{8}$/.test(wa)) wa = '971' + wa.slice(1);
    if (name.length < 2 || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email) || msg.length < 2 || !/^[1-9]\d{7,14}$/.test(wa)) { note.textContent = T.need; return; }
    phone = '+' + wa;
    send.disabled = true; note.textContent = T.sending;
    var body = 'Advisor request (' + NAME + ' site). ' + msg + '\nPage: ' + document.title + '\nReply on WhatsApp: https://wa.me/' + wa;
    var mail = new FormData(); mail.append('_subject', 'Advisor request from plotmark.ae (' + NAME + ')'); mail.append('name', name); mail.append('email', email); mail.append('phone', phone); mail.append('whatsapp', 'https://wa.me/' + wa); mail.append('interest', 'Advisor'); mail.append('message', body); mail.append('page', location.pathname);
    var p1 = fetch(FORM, { method: 'POST', body: mail, headers: { 'Accept': 'application/json' } }).then(function (r) { return r.ok; }).catch(function () { return false; });
    var p2 = fetch(CRM + '/rest/v1/rpc/submit_website_lead', { method: 'POST', headers: { 'Content-Type': 'application/json', 'apikey': KEY, 'Authorization': 'Bearer ' + KEY },
      body: JSON.stringify({ p_name: name, p_email: email, p_phone: phone, p_interest: 'Advisor', p_message: body, p_page: location.pathname }) }).then(function (r) { return r.ok; }).catch(function () { return false; });
    Promise.all([p1, p2]).then(function (r) {
      if (r[0] || r[1]) { form.outerHTML = '<p class="pm-ok">' + e(T.ok) + '</p>'; } else { send.disabled = false; note.textContent = T.fail; }
    });
  });
})();
