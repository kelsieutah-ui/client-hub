import re, sys, os, json, glob
CLIPS={}
IMG=os.environ.get('IMG','img/')
CLIPDIR=os.environ.get('CLIPDIR','clips/')
PLANNED=os.environ.get('PLANNED')
if PLANNED:
    CLIPS={int(n):CLIPDIR+n+'.mp4' for n in PLANNED.split(',')}
BOOKLET=os.environ.get('BOOKLET','booklet.html')
BOOKPDF=os.environ.get('BOOKPDF','guide-photos/Home-Buying-Guide.pdf')
CLIPS_JSON=json.dumps({str(k):v for k,v in sorted(CLIPS.items())})
from bs4 import BeautifulSoup
# usage: build_seller_guide.py source.html out.html config.json
CFG=json.load(open(sys.argv[3], encoding='utf-8'))
SHOTS=CFG['shots']  # intro, one per stage, outro
BOOKLET=CFG.get('booklet',BOOKLET)

src = open(sys.argv[1], encoding="utf-8").read()
soup = BeautifulSoup(src, "html.parser")

steps = soup.select("div.step")
# Photo crops: one hero photo for now, different framing per stage.
# Swap any entry for a stage-specific image later (e.g. "stage-08.jpg").
crops = ["center 70%", "20% 60%", "80% 55%", "50% 30%", "10% 80%", "65% 75%", "35% 45%",
         "90% 70%", "45% 85%", "25% 35%", "70% 40%", "55% 60%", "15% 50%", "85% 85%"]

def clean(text):
    return re.sub(r"\s+", " ", text).strip()

slides = []
nav_items = []
for i, st in enumerate(steps):
    sid = st["id"]
    num = f"{i+1:02d}"
    title = clean(st.find("h3").get_text())
    st.find("div", class_="step-num").decompose()
    st.find("h3").decompose()
    tl = st.find("p", class_="text-line")
    tl_html = ""
    if tl:
        strong = tl.find("strong")
        if strong:
            strong.decompose()
        line = clean(tl.get_text())
        tl.decompose()
        tl_html = (f'<div class="textme"><p>{line}</p>'
                   f'<a class="pill pill-dark" href="sms:+18014202284">Text Kelsie</a></div>')
    body = st.decode_contents().strip()
    if i+1 < len(steps):
        nxt_id = steps[i+1]["id"]; nxt_title = f"Stage {i+2:02d}, " + clean(steps[i+1].find("h3").get_text())
    else:
        nxt_id = "text-kelsie"; nxt_title = "Text is the fastest"
    cf = CFG.get('chap_from')
    chapter = f'<span class="chap">{CFG["chap_label"]}</span>' if cf is not None and i >= cf else ""
    slides.append(f'''
<section class="slide" id="{sid}" data-n="{num}" aria-label="Stage {num}, {title}">
  <div class="photo" style="--img:url({IMG}{SHOTS[i+1]})">
    <div class="bg"></div><div class="scrim"></div>
    <div class="photo-text">
      {chapter}
      <span class="num"><em>Stage</em> {num}</span>
      <h2>{title}</h2>
    </div>
  </div>
  <div class="paper"><div class="paper-in">
    {body}
    {tl_html}
    <a class="next-link" href="#{nxt_id}"><span>Next</span>{nxt_title}</a>
  </div></div>
</section>''')
    nav_items.append(f'<li><a href="#{sid}"><span>{num}</span>{title}</a></li>')

html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta name="robots" content="noindex,nofollow" />
<meta name="theme-color" content="#2B3D30" />
<title>{CFG['title']}, Kelsie Jimenez</title>
<meta name="description" content="{CFG['desc']}" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600&display=swap" rel="stylesheet" />
<style>
:root{{--forest:#2B3D30;--forest-2:#344A39;--deep:#1C2A22;--paper:#F6F1EA;--paper-2:#EFE8DE;--ink:#1C1C1C;--soft:#6B6B64;--sage:#99A189;--line:rgba(43,61,48,.16);
--serif:"Instrument Serif",Georgia,serif;--sans:"Inter",system-ui,sans-serif;--edge:clamp(22px,4.4vw,72px);}}
*{{box-sizing:border-box;}}
html,body{{margin:0;height:100%;overflow:hidden;background:var(--deep);}}
body{{font-family:var(--sans);color:var(--ink);-webkit-font-smoothing:antialiased;}}
a{{color:var(--forest);}}
/* top bar */
.top{{position:fixed;inset:0 0 auto 0;z-index:30;display:flex;align-items:center;justify-content:space-between;padding:22px var(--edge);pointer-events:none;}}
.top > *{{pointer-events:auto;}}
.brand{{color:#F6F1EA;text-decoration:none;font-family:"Times New Roman",Times,serif;font-size:1.05rem;letter-spacing:.01em;display:flex;align-items:center;gap:14px;}}
.brand small{{font-family:var(--sans);font-size:.66rem;letter-spacing:.2em;text-transform:uppercase;opacity:.8;border-left:1px solid rgba(246,241,234,.45);padding-left:14px;}}
.menu-btn{{background:none;border:0;color:var(--ink);font:500 .85rem var(--sans);cursor:pointer;display:flex;align-items:center;gap:12px;padding:6px 0;}}
.menu-btn i{{display:block;width:22px;height:1px;background:currentColor;box-shadow:0 5px 0 currentColor;}}
/* slides */
.deck{{position:fixed;inset:0;}}
.slide{{position:absolute;inset:0;display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);opacity:0;visibility:hidden;z-index:1;}}
.slide.on{{opacity:1;visibility:visible;z-index:2;}}
.slide.leave{{opacity:0;visibility:visible;z-index:3;transition:opacity .85s ease;}}
.photo{{position:relative;overflow:hidden;background:var(--deep);}}
.bg{{position:absolute;inset:0;background:var(--img) center/cover no-repeat;transform:scale(1.06);will-change:transform;}}
.slide.on .bg{{transform:scale(1);transition:transform 1.6s cubic-bezier(.16,.8,.24,1);}}
.slide.leave .bg{{transform:scale(1.14);transition:transform 1s cubic-bezier(.55,0,.8,.2);}}
.clip{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:1;opacity:0;transform-origin:50% 55%;transform:scale(1);transition:opacity .2s;pointer-events:none;}}
.clip.noz.play{{transform:none;}}
.clip.play{{opacity:1;transform:scale(1.7);transition:opacity .2s,transform 3.4s cubic-bezier(.45,0,.2,1);}}
.photo .scrim,.photo .photo-text{{z-index:2;}}

body.back .slide.leave .bg{{transform:scale(.95);}}
.photo-text{{transition:opacity .7s ease .45s,transform .9s cubic-bezier(.2,.7,.2,1) .45s;}}
.slide:not(.on) .photo-text{{opacity:0;transform:translateY(26px);transition:opacity .3s,transform .3s;}}
.paper-in{{transition:opacity .7s ease .55s,transform .9s cubic-bezier(.2,.7,.2,1) .55s;}}
.slide:not(.on) .paper-in{{opacity:0;transform:translateY(30px);transition:opacity .3s,transform .3s;}}
.scrim{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(20,28,22,.5) 0%,rgba(20,28,22,.25) 35%,rgba(20,28,22,.62) 65%,rgba(20,28,22,.9) 100%);}}
.photo-text{{position:absolute;left:var(--edge);right:var(--edge);bottom:110px;color:#F6F1EA;}}
.chap{{display:inline-block;font-size:.68rem;letter-spacing:.2em;text-transform:uppercase;border:1px solid rgba(246,241,234,.5);border-radius:99px;padding:7px 14px;margin-bottom:22px;}}
.num{{display:block;font-family:var(--serif);font-size:clamp(1.6rem,2.6vw,2.2rem);line-height:1;margin-bottom:10px;opacity:.95;}}
.num em,.intro h1 em,.paper h2 em{{font-style:italic;}}
.photo-text h2{{font-family:var(--serif);font-weight:400;font-size:clamp(2.4rem,4.6vw,4.6rem);line-height:.98;letter-spacing:-.02em;margin:0;max-width:17ch;text-wrap:balance;}}
.paper{{background:var(--paper);overflow-y:auto;-webkit-overflow-scrolling:touch;}}
.paper-in{{padding:120px clamp(26px,4vw,64px) 140px;max-width:640px;}}
.paper p,.paper li{{font-size:1.02rem;line-height:1.7;color:#2a2a28;}}
.paper p{{margin:0 0 1.1em;}}
.paper p,.paper li,.intro p,.textme p{{text-wrap:pretty;hyphens:none;}}
.paper h4,.outro h2,.next-link{{text-wrap:balance;}}
.paper ul,.paper ol{{padding-left:20px;margin:0 0 1.2em;}}
.paper li{{margin-bottom:6px;}}
.paper h4{{font-family:var(--serif);font-weight:400;font-size:1.6rem;line-height:1.1;color:var(--forest);margin:34px 0 10px;}}
.paper strong{{font-weight:600;}}
.paper .callout{{border-left:1px solid var(--sage);padding:4px 0 4px 20px;margin:18px 0;color:var(--soft);font-size:.95rem;}}
.paper .warning{{border-left:2px solid #b5615a;background:#FBF1EE;padding:16px 18px 6px 20px;margin:20px 0;border-radius:0 10px 10px 0;}}
.paper .warning,.paper .warning *{{color:#6f2620;font-size:.95rem;}}
.paper .ed-link,.pill{{display:inline-flex;align-items:center;justify-content:center;gap:10px;font:500 .9rem var(--sans);text-decoration:none;border-radius:99px;padding:14px 26px;border:1px solid var(--forest);color:var(--forest);transition:background .2s,color .2s;}}
.paper .ed-link:hover,.pill:hover{{background:var(--forest);color:var(--paper);}}
.pill-dark{{background:var(--forest);color:var(--paper);}}
.pill-dark:hover{{background:var(--deep);}}
.pill-glass{{color:#F6F1EA;border-color:rgba(246,241,234,.55);background:rgba(246,241,234,.08);backdrop-filter:blur(8px);}}
.pill-glass:hover{{background:rgba(246,241,234,.2);color:#fff;}}
.video-embed{{position:relative;padding-bottom:56.25%;height:0;margin:22px 0;border-radius:14px;overflow:hidden;background:#000;}}
.video-embed iframe{{position:absolute;inset:0;width:100%;height:100%;border:0;}}
.next-link{{display:block;margin-top:44px;padding:22px 0 0;border-top:1px solid var(--line);text-decoration:none;color:var(--ink);font-family:var(--serif);font-size:1.5rem;line-height:1.15;}}
.next-link span{{display:block;font-family:var(--sans);font-size:.66rem;letter-spacing:.2em;text-transform:uppercase;color:var(--soft);margin-bottom:6px;}}
.next-link:hover{{color:var(--forest);}}
.textme{{margin-top:40px;padding-top:26px;border-top:1px solid var(--line);display:flex;flex-direction:column;align-items:flex-start;gap:16px;}}
.textme p{{font-family:var(--serif);font-style:italic;font-size:1.4rem !important;line-height:1.3 !important;color:var(--forest) !important;margin:0 !important;}}
/* intro + outro full bleed */
.slide.full{{grid-template-columns:1fr;}}
.slide.full .photo{{position:absolute;inset:0;}}
.intro .photo-text{{bottom:auto;top:50%;transform:translateY(-45%);}}
.intro h1{{font-family:var(--serif);font-weight:400;font-size:clamp(2.7rem,7.4vw,7rem);line-height:.92;letter-spacing:-.03em;margin:0 0 26px;}}
.intro p{{font-size:1.08rem;line-height:1.6;max-width:44ch;margin:0 0 34px;color:#F6F1EA;}}
.outro .paper{{position:absolute;right:0;top:0;bottom:0;width:min(560px,100%);}}
.outro h2{{font-family:var(--serif);font-weight:400;font-size:clamp(2.6rem,5vw,4.2rem);line-height:.95;letter-spacing:-.02em;margin:0 0 22px;color:var(--ink);}}
.contact a{{display:block;font-size:1.1rem;color:var(--forest);text-decoration:none;margin-bottom:6px;}}
.legal{{margin-top:44px;padding-top:22px;border-top:1px solid var(--line);font-size:.78rem !important;color:var(--soft) !important;line-height:1.6 !important;}}
.legal b{{display:block;font-family:"Times New Roman",serif;font-weight:400;font-size:1.05rem;color:var(--ink);}}
/* progress + arrows */
.progress{{position:fixed;left:var(--edge);bottom:34px;z-index:25;display:flex;gap:6px;width:calc(52.5% - var(--edge)*2);}}
.progress a{{flex:1;min-width:0;height:32px;display:flex;align-items:center;justify-content:center;text-decoration:none;color:#F6F1EA;font:500 .72rem var(--sans);letter-spacing:.04em;border:1px solid rgba(246,241,234,.45);border-radius:99px;background:rgba(20,28,22,.35);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);cursor:pointer;position:relative;transition:background .2s,border-color .2s,color .2s,transform .2s;}}
.progress a:hover,.progress a:focus-visible{{background:rgba(246,241,234,.22);border-color:#F6F1EA;transform:translateY(-2px);outline:none;}}
.progress a.done{{background:rgba(246,241,234,.16);border-color:rgba(246,241,234,.65);}}
.progress a.cur{{background:#F6F1EA;border-color:#F6F1EA;color:var(--forest);}}
.progress a[data-tip]:hover::after,.progress a[data-tip]:focus-visible::after{{content:attr(data-tip);position:absolute;bottom:calc(100% + 10px);left:50%;transform:translateX(-50%);white-space:nowrap;background:var(--paper);color:var(--ink);font:500 .78rem var(--sans);letter-spacing:0;padding:7px 12px;border-radius:8px;box-shadow:0 6px 20px rgba(0,0,0,.25);pointer-events:none;}}
.progress a[data-tip]:first-child:hover::after,.progress a[data-tip]:first-child:focus-visible::after{{left:0;transform:none;}}
.arrows{{position:fixed;right:var(--edge);bottom:28px;z-index:25;display:flex;gap:10px;}}
.arrows button{{width:46px;height:46px;border-radius:50%;border:1px solid rgba(43,61,48,.35);background:rgba(246,241,234,.85);backdrop-filter:blur(6px);color:var(--forest);font-size:1.1rem;cursor:pointer;}}
.arrows button:disabled{{opacity:.35;cursor:default;}}
body.on-full .menu-btn{{color:#F6F1EA;}}
body.on-full .arrows button{{background:rgba(246,241,234,.12);border-color:rgba(246,241,234,.5);color:#F6F1EA;}}
body.on-outro .arrows button{{background:rgba(246,241,234,.85);color:var(--forest);border-color:rgba(43,61,48,.35);}}
/* contents drawer */
.drawer{{position:fixed;inset:0;z-index:40;background:rgba(20,28,22,.55);opacity:0;visibility:hidden;transition:opacity .3s;}}
.drawer.open{{opacity:1;visibility:visible;}}
.drawer-in{{position:absolute;right:0;top:0;bottom:0;width:min(440px,100%);background:var(--paper);padding:28px 34px;overflow-y:auto;transform:translateX(30px);transition:transform .3s;}}
.drawer.open .drawer-in{{transform:none;}}
.drawer-head{{display:flex;justify-content:space-between;align-items:center;margin-bottom:26px;font-size:.68rem;letter-spacing:.2em;text-transform:uppercase;color:var(--soft);}}
.drawer-head button{{background:none;border:0;font-size:1.6rem;cursor:pointer;color:var(--ink);}}
.drawer ol{{list-style:none;margin:0;padding:0;}}
.drawer li a{{display:flex;gap:16px;align-items:baseline;padding:12px 0;border-bottom:1px solid var(--line);text-decoration:none;color:var(--ink);font-family:var(--serif);font-size:1.3rem;line-height:1.15;}}
.drawer li a span{{font-family:var(--sans);font-size:.7rem;color:var(--soft);min-width:22px;}}
.drawer li a.cur{{color:var(--forest);}}
.drawer li a.cur span{{color:var(--forest);}}
/* booklet */
.top-r{{display:flex;align-items:center;gap:26px;}}
.bk{{position:fixed;inset:0;z-index:50;background:#2a332d;display:none;flex-direction:column;}}
.bk.open{{display:flex;}}
.bk-head{{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:14px var(--edge);background:var(--deep);color:#F6F1EA;}}
.bk-head .lab{{font-size:.66rem;letter-spacing:.2em;text-transform:uppercase;opacity:.85;}}
.bk-head .acts{{display:flex;align-items:center;gap:18px;}}
.bk-head button,.bk-head a{{background:none;border:0;color:#F6F1EA;font:500 .85rem var(--sans);cursor:pointer;text-decoration:none;padding:6px 0;}}
.bk-head .dl{{border:1px solid rgba(246,241,234,.5);border-radius:99px;padding:9px 18px;}}
.bk-head .dl:hover{{background:rgba(246,241,234,.12);}}
.bk-head .x{{font-size:1.6rem;line-height:1;padding:0 2px;}}
.bk iframe{{flex:1;width:100%;border:0;background:#2a332d;}}
@media (max-width:560px){{.bk-head .lab{{display:none;}}.bk-head .acts{{gap:14px;}}.bk-head .dl{{padding:8px 14px;}}}}
/* mobile: photo band on top, page scrolls */
@media (max-width:860px){{
  .slide{{display:block;overflow-y:auto;-webkit-overflow-scrolling:touch;background:var(--paper);}}
  .slide .photo{{height:46vh;min-height:300px;}}
  .photo-text{{bottom:28px;}}
  .paper{{overflow:visible;}}
  .paper-in{{padding:34px 24px 130px;}}
  .slide.full .photo{{position:absolute;height:auto;}}
  .outro .paper{{position:relative;width:100%;min-height:100%;}}
  .outro .photo{{display:none;}}
  .progress{{display:none;}}
  .top{{padding:18px 22px;}}
  .brand small{{display:none;}}
  .menu-btn{{color:#F6F1EA;}}
  body.on-outro .menu-btn{{color:var(--ink);}}
  .arrows{{display:none;}}
}}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{transition:none!important;animation:none!important;}}.bg{{transform:none!important;filter:none!important;}}}}
</style>
</head>
<body class="on-full">
<header class="top">
  <a class="brand" href="/">Kelsie Jimenez<small>{CFG['title']}</small></a>
  <div class="top-r"><button class="menu-btn" id="bookBtn" aria-controls="booklet">Booklet</button><button class="menu-btn" id="menuBtn" aria-controls="drawer" aria-expanded="false">Stages <i></i></button></div>
</header>

<main class="deck" id="deck">
<section class="slide full intro" id="start" aria-label="Start">
  <div class="photo" style="--img:url({IMG}{SHOTS[0]})"><div class="bg"></div><div class="scrim" style="background:linear-gradient(90deg,rgba(20,28,22,.7) 0%,rgba(20,28,22,.25) 60%,rgba(20,28,22,.1) 100%),linear-gradient(180deg,transparent 60%,rgba(20,28,22,.6) 100%)"></div>
    <div class="photo-text">
      <h1>{CFG['h1']}</h1>
      <p>{CFG['intro']}</p>
      <a class="pill pill-glass" href="#{steps[0]["id"]}">Start at Stage 01</a>
    </div>
  </div>
</section>
{"".join(slides)}
<section class="slide full outro" id="text-kelsie" aria-label="Text Kelsie">
  <div class="photo" style="--img:url({IMG}{SHOTS[-1]})"><div class="bg"></div><div class="scrim"></div></div>
  <div class="paper"><div class="paper-in">
    <span class="chap" style="color:var(--soft);border-color:var(--line)">Always available</span>
    <h2><em>Text</em> is the fastest.</h2>
    <p>Any question, any stage, any time. Kelsie reads every message and gets back the same day when she can, next business day at the latest.</p>
    <div class="contact"><a href="sms:+18014202284">801.420.2284</a><a href="mailto:kelsie.jimenez@theperry.group">kelsie.jimenez@theperry.group</a></div>
    <p style="margin-top:26px"><a class="pill pill-dark" href="sms:+18014202284">Text Kelsie</a></p>
    {CFG.get('outro_extra','')}
    <div class="legal"><b>Kelsie Jimenez</b>The Perry Group | Real Broker LLC<br/>2168 W Grove Pkwy, Suite 225, Pleasant Grove, UT 84062<br/>Utah Real Estate License 11407496-SA00<br/><br/>This is a private client resource. Not for distribution. Every transaction is different, this hub is a general roadmap, not legal or tax advice. Reach out with questions any time.</div>
  </div></div>
</section>
</main>

<nav class="progress" id="progress" aria-label="Stage progress"></nav>
<div class="arrows"><button id="prev" aria-label="Previous stage">&#8593;</button><button id="next" aria-label="Next stage">&#8595;</button></div>

<div class="drawer" id="drawer" aria-hidden="true"><div class="drawer-in">
  <div class="drawer-head"><span>Your {len(steps)} stages</span><button id="closeBtn" aria-label="Close">&times;</button></div>
  <ol>{"".join(nav_items)}</ol>
</div></div>

<div class="bk" id="booklet" aria-hidden="true" role="dialog" aria-label="The booklet">
  <div class="bk-head"><span class="lab">{CFG['title']}, the booklet</span>
    <div class="acts"><button id="bkContents">Contents</button><button class="dl" id="bkPrint">Print or save PDF</button><button class="x" id="bkClose" aria-label="Close booklet">&times;</button></div>
  </div>
  <iframe id="bkFrame" title="Home buying guide booklet"></iframe>
</div>

<script>
(function(){{
  var slides=[].slice.call(document.querySelectorAll('.slide'));
  var stages=slides.filter(function(s){{return s.dataset.n;}});
  var prog=document.getElementById('progress');
  stages.forEach(function(s){{var a=document.createElement('a');a.href='#'+s.id;a.textContent=s.dataset.n;var h=s.querySelector('h2');if(h){a.setAttribute('data-tip',h.textContent);a.setAttribute('aria-label','Stage '+s.dataset.n+', '+h.textContent);}prog.appendChild(a);}});
  var bars=[].slice.call(prog.children);
  var links=[].slice.call(document.querySelectorAll('.drawer li a'));
  var cur=-1;
  function go(i,push){{
    i=Math.max(0,Math.min(slides.length-1,i));
    if(i===cur)return;
    document.body.classList.toggle('back',i<cur);
    if(cur>-1){{var old=slides[cur];old.classList.remove('on');old.classList.add('leave');setTimeout(function(){{old.classList.remove('leave');}},1000);}}
    cur=i;var s=slides[i];var pt=s.querySelector('.photo-text');if(pt)pt.style.opacity='';void s.offsetWidth;s.classList.add('on');
    var p=s.querySelector('.paper');if(p)p.scrollTop=0;s.scrollTop=0;
    var si=stages.indexOf(s);
    bars.forEach(function(b,k){{b.classList.toggle('cur',k===si);b.classList.toggle('done',(si>-1&&k<si)||s.id==='text-kelsie');}});
    links.forEach(function(l,k){{l.classList.toggle('cur',k===si);}});
    document.body.classList.toggle('on-full',s.classList.contains('full'));
    document.body.classList.toggle('on-outro',s.id==='text-kelsie');
    document.getElementById('prev').disabled=i===0;
    document.getElementById('next').disabled=i===slides.length-1;
    if(CLIPS[i]){{var l=document.createElement('link');l.rel='preload';l.as='video';l.href=CLIPS[i];document.head.appendChild(l);}}
    var h=i===0?location.pathname:'#'+s.id;
    if(push!==false)history.replaceState(null,'',h);
  }}
  var bk=document.getElementById('booklet'),bkf=document.getElementById('bkFrame');
  function openBk(sec){{if(!bkf.getAttribute('src'))bkf.setAttribute('src','{BOOKLET}'+(sec?'#'+sec:''));else if(sec){{var ok=false;try{{var el=bkf.contentDocument.getElementById(sec);if(el){{el.scrollIntoView();ok=true;}}}}catch(e){{}}if(!ok)bkf.setAttribute('src','{BOOKLET}#'+sec);}}bk.classList.add('open');bk.setAttribute('aria-hidden','false');}}
  function closeBk(){{bk.classList.remove('open');bk.setAttribute('aria-hidden','true');if(location.hash==='#booklet')history.replaceState(null,'',cur>0?'#'+slides[cur].id:location.pathname);}}
  document.getElementById('bookBtn').onclick=function(){{closeD();var s=slides[cur];openBk(s&&s.dataset.n?'b-'+s.id:'');}};
  document.getElementById('bkClose').onclick=closeBk;
  document.getElementById('bkPrint').onclick=function(){{try{{bkf.contentWindow.focus();bkf.contentWindow.print();}}catch(e){{window.open('{BOOKLET}','_blank');}}}};
  document.getElementById('bkContents').onclick=function(){{openBk('b-contents');}};
  function fromHash(){{var id=decodeURIComponent(location.hash.slice(1));if(id==='booklet'){{go(0,false);openBk('');return;}}var k=slides.findIndex(function(s){{return s.id===id;}});go(k<0?0:k,false);}}
  document.addEventListener('click',function(e){{
    var a=e.target.closest('a[href^="#"]');if(!a)return;
    var k=slides.findIndex(function(s){{return '#'+s.id===a.getAttribute('href');}});
    if(k>-1){{e.preventDefault();closeD();if(k===cur+1)next();else go(k);}}
  }});
  window.addEventListener('hashchange',fromHash);
  document.getElementById('prev').onclick=function(){{go(cur-1);}};
  var CLIPS={CLIPS_JSON};
  var busy=false;
  function next(){{
    if(busy)return;
    var src=CLIPS[cur];
    var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
    if(!src||reduce){{go(cur+1);return;}}
    var ph=slides[cur].querySelector('.photo');
    var v=document.createElement('video');v.className='clip';v.src=src;v.muted=true;v.playsInline=true;v.setAttribute('playsinline','');v.preload='auto';
    ph.insertBefore(v,ph.querySelector('.scrim'));
    busy=true;var done=false;
    function fin(){{if(done)return;done=true;busy=false;go(cur+1);setTimeout(function(){{v.remove();}},1200);}}
    slides[cur].querySelector('.photo-text').style.opacity='0';
    v.classList.add('noz');v.onloadedmetadata=function(){{v.playbackRate=Math.min(4,Math.max(1,v.duration/3));}};
    v.play().then(function(){{v.classList.add('play');}}).catch(fin);
    v.onended=fin;v.onerror=fin;setTimeout(fin,7000);
  }}
  document.getElementById('next').onclick=next;
  document.addEventListener('keydown',function(e){{
    if(bk.classList.contains('open')){{if(e.key==='Escape')closeBk();return;}}
    if(e.key==='ArrowRight'||e.key==='PageDown')next();
    if(e.key==='ArrowLeft'||e.key==='PageUp')go(cur-1);
    if(e.key==='Escape'){{closeD();closeBk();}}
  }});
  var tx=null,ty=null;
  document.addEventListener('touchstart',function(e){{tx=e.touches[0].clientX;ty=e.touches[0].clientY;}},{{passive:true}});
  document.addEventListener('touchend',function(e){{if(tx===null||bk.classList.contains('open'))return;var dx=e.changedTouches[0].clientX-tx,dy=e.changedTouches[0].clientY-ty;if(Math.abs(dx)>60&&Math.abs(dx)>Math.abs(dy)*1.5)(dx<0?next():go(cur-1));tx=null;}},{{passive:true}});
  var d=document.getElementById('drawer'),mb=document.getElementById('menuBtn');
  function openD(){{d.classList.add('open');d.setAttribute('aria-hidden','false');mb.setAttribute('aria-expanded','true');}}
  function closeD(){{d.classList.remove('open');d.setAttribute('aria-hidden','true');mb.setAttribute('aria-expanded','false');}}
  mb.onclick=openD;document.getElementById('closeBtn').onclick=closeD;d.onclick=function(e){{if(e.target===d)closeD();}};
  fromHash();
}})();
</script>
</body>
</html>
'''
html = re.sub(r"(?i)\b(text) (Kelsie)", "\\1\u00a0\\2", html)
html = re.sub(r"(\(\d{3}\)) (\d{3}-\d{4})", "\\1\u00a0\\2", html)
assert "\u2014" not in html, "em dash found"
open(sys.argv[2], "w", encoding="utf-8").write(html)
print(len(steps), "stages")
