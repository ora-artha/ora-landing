#!/usr/bin/env python3
"""Собирает страницу /guide (ora-app #314) из tools/guide_content.py.

Запуск из корня репозитория:  python3 tools/build_guide.py
Результат: guide.html (Vercel cleanUrls отдаёт его по /guide).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from build_persona_pages import (  # noqa: E402
    APP_ID, APPLE_SVG, CSS, HEAD_LANG_JS, ORA_PT, ROOT, SUPABASE_KEY, SUPABASE_URL, WORDMARK, both, e,
)
from guide_content import FAQ, GUIDE, HOME  # noqa: E402

EMAIL = "hello@ora-app.io"
STORE = f"https://apps.apple.com/app/id{APP_ID}"

META = {
    "ru": ("Руководство и частые вопросы — ORA ARTHA",
           "Как пользоваться ORA: с чего начать, режимы диалога, напоминания, цели, прогресс, подписка и ответы на частые вопросы."),
    "en": ("Guide and FAQ — ORA ARTHA",
           "How to use ORA: getting started, conversation modes, reminders, goals, progress, subscription and frequently asked questions."),
}

EXTRA_CSS = r"""
.hero{padding-bottom:28px}
.toc{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:22px}
.toc a{border:1px solid var(--border-default);border-radius:999px;padding:6px 16px;font-size:14px;text-decoration:none;color:var(--text-secondary)}
.toc a:hover{border-color:var(--border-active);color:var(--gold-300)}
section,.entry{scroll-margin-top:72px}
h3{font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--gold-300);margin:26px 0 10px}
h2+h3{margin-top:0}
.entry{background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:16px;margin-bottom:10px}
.entry[open]{border-color:var(--border-active)}
.entry summary{display:flex;gap:14px;justify-content:space-between;align-items:center;cursor:pointer;padding:16px 18px;font-weight:500;line-height:1.45;list-style:none}
.entry summary::-webkit-details-marker{display:none}
.entry summary::after{content:"+";flex:none;font-size:22px;font-weight:300;color:var(--gold-300);line-height:1}
.entry[open] summary::after{content:"−"}
.entry__body{padding:0 18px 18px;color:var(--text-secondary)}
.entry__body p{margin-bottom:12px}
.entry__body p:last-child{margin-bottom:0}
.entry__body ol{padding-left:22px;margin-bottom:12px}
.entry__body li{margin-bottom:6px}
.entry__body strong{font-weight:600;color:var(--text-primary)}
"""


def link(text, href):
    return f'<a href="{href}">{e(text)}</a>'


def answer(text, lang):
    return e(text).replace("{home}", link(*HOME[lang])).replace("{email}", link(EMAIL, f"mailto:{EMAIL}"))


def post_link(entry, lang):
    if not entry.get("post"):
        return ""
    text = {"ru": "Пост об этом в Telegram", "en": "Telegram post on this (in Russian)"}[lang]
    return f'<p><a href="{entry["post"]}" target="_blank" rel="noopener">{text}</a></p>'


def guide_body(entry, lang):
    _, short, steps, tip, tier = entry[lang]
    labels = {"ru": ("Коротко:", "Как это сделать:", "Как лучше:", "Тариф:"),
              "en": ("In short:", "How to do it:", "Tip:", "Plan:")}[lang]
    items = "".join(f"<li>{e(s)}</li>" for s in steps)
    return (f'<div data-l="{lang}"><p><strong>{labels[0]}</strong> {e(short)}</p>'
            f'<p><strong>{labels[1]}</strong></p><ol>{items}</ol>'
            f'<p><strong>{labels[2]}</strong> {e(tip)}</p>'
            f'<p><strong>{labels[3]}</strong> {e(tier)}</p>{post_link(entry, lang)}</div>')


def details(anchor, ru_q, en_q, body):
    return (f'<details class="entry" id="{anchor}"><summary><span>{both(e(ru_q), e(en_q))}</span></summary>'
            f'<div class="entry__body">{body}</div></details>')


def store_button():
    return (f'<a class="btn" data-appstore href="{STORE}">{APPLE_SVG}'
            f'{both("Скачать в App Store", "Download on the App Store")}</a>')


JS = r"""
(function(){
  var q=new URLSearchParams(location.search),H=document.documentElement;
  function lang(){return H.getAttribute('data-ol')==='en'?'en':'ru'}
  // Метки ?s= — как на главной: запоминаются на визит, переносятся в ссылку App Store.
  var ct=(q.get('s')||q.get('utm_source')||'').toLowerCase().replace(/[^a-z0-9_-]/g,'').slice(0,30);
  try{if(ct)sessionStorage.setItem('ora_ct',ct);else ct=sessionStorage.getItem('ora_ct')||''}catch(e){}
  if(ct)document.querySelectorAll('a[data-appstore]').forEach(function(a){
    a.href='https://apps.apple.com/app/apple-store/id'+C.appId+'?pt='+C.pt+'&ct='+encodeURIComponent(ct)+'&mt=8'});

  // Визит: public.landing_events (event=visit, page=guide), раз за сессию вкладки. Без IP и cookies.
  (function(){
    if(navigator.webdriver||document.prerendering)return;
    try{var m=q.get('me');if(m==='1')localStorage.setItem('ora_me','1');if(m==='0')localStorage.removeItem('ora_me');if(localStorage.getItem('ora_me')==='1')return}catch(e){}
    try{if(sessionStorage.getItem('ora_visit_guide')==='1')return;sessionStorage.setItem('ora_visit_guide','1')}catch(e){}
    var ref='';try{ref=new URL(document.referrer).hostname.replace(/^www\./,'').slice(0,40)}catch(e){}
    if(ref===location.hostname.replace(/^www\./,''))ref='';
    var ua=navigator.userAgent||'';
    var browser=/bot|crawl|spider|slurp|preview|headless|lighthouse|pagespeed|facebookexternalhit|telegrambot|whatsapp\/|curl|wget|python|node-fetch|vercel/i.test(ua)?'bot':
      /Instagram/i.test(ua)?'instagram':/FBAN|FBAV|FB_IAB|FBIOS/i.test(ua)?'facebook':/Barcelona|Threads/i.test(ua)?'threads':
      /Telegram/i.test(ua)?'telegram':/LinkedInApp/i.test(ua)?'linkedin':/VKClient|vkontakte/i.test(ua)?'vk':/WhatsApp/i.test(ua)?'whatsapp':
      /SamsungBrowser/i.test(ua)?'samsung':/Edg\//i.test(ua)?'edge':/Firefox|FxiOS/i.test(ua)?'firefox':/Chrome|CriOS/i.test(ua)?'chrome':/Safari/i.test(ua)?'safari':'other';
    var tz='';try{tz=(Intl.DateTimeFormat().resolvedOptions().timeZone||'').replace(/[^A-Za-z0-9_\/+-]/g,'').slice(0,40)}catch(e){}
    try{fetch(C.sb+'/landing_events',{method:'POST',keepalive:true,headers:{apikey:C.key,'Content-Type':'application/json',Prefer:'return=minimal'},
      body:JSON.stringify({event:'visit',page:'guide',ct:ct||null,ref:ref||null,lang:lang(),device:innerWidth<=720?'mobile':'desktop',browser:browser,tz:tz||null})}).catch(function(){})}catch(e){}
  })();

  function applyLang(l){
    H.lang=l;H.setAttribute('data-ol',l);
    document.title=C.meta[l][0];var d=document.querySelector('meta[name=description]');if(d)d.content=C.meta[l][1];
    document.querySelectorAll('.lang-switch button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.lang===l))});
  }
  document.querySelectorAll('.lang-switch button').forEach(function(b){b.addEventListener('click',function(){
    var l=b.dataset.lang;try{localStorage.setItem('ora_lang',l)}catch(e){}
    try{var u=new URL(location.href);u.searchParams.set('lang',l);history.replaceState(null,'',u)}catch(e){}
    applyLang(l)})});
  applyLang(lang());

  // Ссылка из поста на запись (/guide#id) раскрывает её.
  function openFromHash(){
    var el=location.hash&&document.getElementById(location.hash.slice(1));
    if(el&&el.tagName==='DETAILS'){el.open=true;el.scrollIntoView()}
  }
  addEventListener('hashchange',openFromHash);openFromHash();
})();
"""


def build():
    guide = []
    for ru_title, en_title, entries in GUIDE:
        guide.append(f"<h3>{both(e(ru_title), e(en_title))}</h3>")
        for x in entries:
            guide.append(details(x["id"], x["ru"][0], x["en"][0], guide_body(x, "ru") + guide_body(x, "en")))
    faq = [details(x["id"], x["ru"][0], x["en"][0],
                   "".join(f'<p data-l="{l}">{answer(x[l][1], l)}</p>' for l in ("ru", "en")))
           for x in FAQ]
    cfg = {"sb": SUPABASE_URL, "key": SUPABASE_KEY, "appId": APP_ID, "pt": ORA_PT, "meta": META}
    title, desc = META["ru"]
    nl = "\n"
    return f"""<!DOCTYPE html>
<html lang="ru" data-ol="ru">
<head>
<meta charset="UTF-8" />
<!-- СГЕНЕРИРОВАНО tools/build_guide.py из tools/guide_content.py — правьте там, не здесь. -->
<script>{HEAD_LANG_JS}</script>
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}" />
<meta property="og:title" content="{e(title)}" />
<meta property="og:description" content="{e(desc)}" />
<meta property="og:url" content="https://www.ora-app.io/guide" />
<meta name="apple-itunes-app" content="app-id={APP_ID}" />
<link rel="canonical" href="https://www.ora-app.io/guide" />
<link rel="icon" type="image/png" href="/ora-icon.png" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet" />
<style>{CSS}{EXTRA_CSS}</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">{WORDMARK}</svg>
<nav class="nav"><div class="container nav__inner">
  <a class="nav__logo" href="/" aria-label="ORA ARTHA"><img src="/ora-icon.png" alt="ORA" width="32" height="32" /><svg class="nav__wordmark" role="img" aria-label="ORA ARTHA"><use href="#ora-artha-wordmark"/></svg></a>
  <div class="lang-switch" role="group" aria-label="Язык / Language"><button type="button" data-lang="ru" aria-pressed="true">RU</button><button type="button" data-lang="en" aria-pressed="false">EN</button></div>
</div></nav>

<header class="hero"><div class="container">
  {both("Как пользоваться ORA", "How to use ORA", "h1")}
  {both("Короткие инструкции и ответы на частые вопросы. Нажми на вопрос, чтобы открыть ответ.", "Short instructions and answers to common questions. Tap a question to open the answer.", "p", "sub")}
  <p class="note" data-l="en">The ORA app is currently in Russian only. Button names are shown as they appear in the app, with a translation.</p>
  <div style="margin-top:24px">{store_button()}</div>
  <div class="toc"><a href="#guide">{both("Руководство", "Guide")}</a><a href="#faq">{both("Частые вопросы", "FAQ")}</a></div>
</div></header>

<main>
<section id="guide"><div class="container">
  {both("Руководство", "Guide", "h2")}
{nl.join(guide)}
</div></section>

<section id="faq"><div class="container">
  {both("Частые вопросы", "Frequently asked questions", "h2")}
{nl.join(faq)}
</div></section>

<section><div class="container">
  <div class="price">
    {both("Не нашёл ответ?", "Didn't find an answer?", "h2")}
    <p>{both("Напиши нам:", "Write to us:")} <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    {store_button()}
  </div>
</div></section>
</main>

<footer><div class="container">
  <span>© 2026 ORA ARTHA</span>
  <span>
    <a href="/">{both("Главная", "Home")}</a> &nbsp;·&nbsp;
    <a data-l="ru" href="/privacy">Политика конфиденциальности</a><a data-l="en" href="/privacy?lang=en">Privacy Policy</a> &nbsp;·&nbsp;
    <a data-l="ru" href="/terms">Условия использования</a><a data-l="en" href="/terms?lang=en">Terms of Use</a> &nbsp;·&nbsp;
    <a href="mailto:{EMAIL}">{EMAIL}</a>
  </span>
</div></footer>

<script>var C={json.dumps(cfg, ensure_ascii=False)};{JS}</script>
</body>
</html>
"""


if __name__ == "__main__":
    out = os.path.join(ROOT, "guide.html")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(build())
    print("wrote", out, os.path.getsize(out), "bytes")
