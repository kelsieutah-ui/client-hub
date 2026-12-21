import re, sys, os
from bs4 import BeautifulSoup
import json
# usage: build_seller_booklet.py source.html out.html config.json
CFG=json.load(open(sys.argv[3], encoding='utf-8'))
SHOTS=CFG['shots']
# usage: build_booklet.py buyer_source.html out.html  (IMG env = image prefix, GUIDE env = online guide url)
IMG = os.environ.get('IMG', 'guide-photos/web/')
GUIDE = CFG['page']
PDF = os.environ.get('PDF', 'guide-photos/Home-Buying-Guide.pdf')
src = open(sys.argv[1], encoding='utf-8').read()
soup = BeautifulSoup(src, 'html.parser')
steps = soup.select('div.step')

def clean(t): return re.sub(r'\s+', ' ', t).strip()

pages, toc = [], []
for i, st in enumerate(steps):
    sid = st['id']; num = f'{i+1:02d}'
    title = clean(st.find('h3').get_text())
    st.find('div', class_='step-num').decompose(); st.find('h3').decompose()
    for v in st.select('.video-embed'):
        note = soup.new_tag('p', attrs={'class': 'vid'})
        a = soup.new_tag('a', href=f'{GUIDE}#{sid}', target='_top')
        a.string = 'Watch the short video for this stage in your online guide'
        note.append(a); v.replace_with(note)
    for btn in st.select('a.ed-link'):
        href = btn.get('href', '')
        if href and not href.startswith(('http', 'sms:', 'mailto:', 'tel:')):
            btn['href'] = 'https://clients.kelsiejimenez.com/' + href
        btn['target'] = '_top'
    tl = st.find('p', class_='text-line'); tl_html = ''
    if tl:
        s = tl.find('strong')
        if s: s.decompose()
        tl_html = f'<p class="textme"><span>Text Kelsie</span>{clean(tl.get_text())}</p>'
        tl.decompose()
    body = st.decode_contents().strip()
    cf = CFG.get('chap_from')
    chap = CFG['chap_label'] if cf is not None and i >= cf else CFG['first_label']
    pages.append(f'''
<section class="page stage" id="b-{sid}">
  <div class="ph" style="background-image:url({IMG}{SHOTS[i+1]})"></div>
  <div class="txt">
    <div class="kick"><span>{chap}</span><span>Stage {num}</span></div>
    <h2>{title}</h2>
    {body}
    {tl_html}
  </div>
  <div class="foot"><span>{CFG['title']}</span><span>{num}</span></div>
</section>''')
    toc.append(f'<li><a href="#b-{sid}"><span>{num}</span>{title}</a></li>')

cf = CFG.get('chap_from')
if cf is None:
    TOC = f'<p class="chapnote">{CFG["first_label"]}</p><ol>{"".join(toc)}</ol>'
else:
    TOC = (f'<p class="chapnote">{CFG["first_label"]}</p><ol>{"".join(toc[:cf])}</ol>'
           f'<p class="chapnote">{CFG["chap_label"]}</p><ol>{"".join(toc[cf:])}</ol>')
html = f'''<!DOCTYPE html>
<html lang="en"><head>
<meta charset="UTF-8"/><meta name="viewport" content="width=device-width, initial-scale=1"/>
<meta name="robots" content="noindex,nofollow"/>
<title>{CFG['title']}, the booklet</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600&display=swap" rel="stylesheet"/>
<style>
:root{{--forest:#2B3D30;--deep:#1C2A22;--paper:#F6F1EA;--ink:#1C1C1C;--soft:#6B6B64;--sage:#99A189;--line:#D9D7CD;--serif:"Instrument Serif",Georgia,serif;--sans:"Inter",system-ui,sans-serif;}}
*{{box-sizing:border-box}}
html{{background:#2a332d;scroll-behavior:smooth}}
body{{margin:0;padding:28px 14px 60px;font-family:var(--sans);color:var(--ink);-webkit-font-smoothing:antialiased}}
.page{{position:relative;width:100%;max-width:816px;min-height:1056px;margin:0 auto 28px;background:var(--paper);box-shadow:0 18px 50px rgba(0,0,0,.35);overflow:hidden;display:flex;flex-direction:column}}
a{{color:var(--forest)}}
p,li{{text-wrap:pretty;hyphens:none}} h1,h2,h3,h4{{text-wrap:balance}}
/* cover */
.cover{{color:var(--paper);justify-content:flex-end;background:var(--deep) center bottom/cover no-repeat}}

.cover .in{{position:relative;padding:0 64px 72px}}
.cover .lab{{font-size:.68rem;letter-spacing:.22em;text-transform:uppercase;opacity:.85}}
.cover h1{{font-family:var(--serif);font-weight:400;font-size:5.4rem;line-height:.9;letter-spacing:-.03em;margin:18px 0 22px}}
.cover h1 em{{font-style:italic}}
.cover p{{max-width:40ch;font-size:1.02rem;line-height:1.6;margin:0 0 30px}}
.cover .by{{border-top:1px solid #8a8c84;padding-top:18px;font-family:"Times New Roman",serif;font-size:1.1rem}}
.cover .by small{{display:block;font-family:var(--sans);font-size:.72rem;letter-spacing:.12em;text-transform:uppercase;opacity:.8;margin-top:4px}}
/* contents */
.contents{{padding:64px 72px}}
.contents .lab,.back .lab{{font-size:.68rem;letter-spacing:.22em;text-transform:uppercase;color:var(--soft)}}
.contents h2,.back h2{{font-family:var(--serif);font-weight:400;font-size:3.6rem;line-height:.95;letter-spacing:-.02em;margin:12px 0 22px}}
.contents h2 em,.back h2 em{{font-style:italic}}
.contents ol{{list-style:none;margin:0;padding:0;columns:1}}
.contents li a{{display:flex;gap:18px;align-items:baseline;padding:8px 0;border-bottom:1px solid var(--line);text-decoration:none;color:var(--ink);font-family:var(--serif);font-size:1.28rem;line-height:1.15}}
.contents li a span{{font-family:var(--sans);font-size:.72rem;color:var(--soft);min-width:24px}}
.contents .chapnote{{font-size:.68rem;letter-spacing:.2em;text-transform:uppercase;color:var(--forest);margin:18px 0 2px}}
/* stage pages */
.stage .ph{{height:330px;flex:none;background:var(--deep) center/cover no-repeat}}
.stage .txt{{padding:44px 72px 70px;flex:1}}
.kick{{display:flex;justify-content:space-between;font-size:.66rem;letter-spacing:.2em;text-transform:uppercase;color:var(--soft);margin-bottom:14px}}
.kick span:last-child{{color:var(--forest)}}
.stage h2{{font-family:var(--serif);font-weight:400;font-size:3rem;line-height:1;letter-spacing:-.02em;margin:0 0 22px;color:var(--ink)}}
.stage p,.stage li{{font-size:.98rem;line-height:1.68;color:#2a2a28}}
.stage p{{margin:0 0 1em}}
.stage ul,.stage ol{{padding-left:20px;margin:0 0 1.1em}}
.stage li{{margin-bottom:5px}}
.stage h4{{font-family:var(--serif);font-weight:400;font-size:1.5rem;line-height:1.1;color:var(--forest);margin:26px 0 8px}}
.stage strong{{font-weight:600}}
.stage .callout{{border-left:1px solid var(--sage);padding:2px 0 2px 18px;margin:16px 0;color:var(--soft);font-size:.93rem}}
.stage .warning{{border-left:2px solid #b5615a;background:#FBF1EE;padding:14px 18px 4px;margin:18px 0;border-radius:0 8px 8px 0}}
.stage .warning,.stage .warning *{{color:#6f2620;font-size:.93rem}}
.stage .ed-link{{font-weight:500}}
.vid a{{font-weight:500}}
.textme{{margin-top:26px !important;padding-top:18px;border-top:1px solid var(--line);font-family:var(--serif);font-style:italic;font-size:1.3rem !important;line-height:1.3 !important;color:var(--forest) !important}}
.textme span{{display:block;font-family:var(--sans);font-style:normal;font-size:.66rem;letter-spacing:.2em;text-transform:uppercase;color:var(--soft);margin-bottom:6px}}
.foot{{display:flex;justify-content:space-between;padding:0 72px 30px;font-size:.66rem;letter-spacing:.18em;text-transform:uppercase;color:var(--soft)}}
/* back */
.back{{padding:80px 72px;justify-content:space-between}}
.back .contact a{{display:block;font-family:var(--serif);font-size:1.7rem;color:var(--forest);text-decoration:none;margin-bottom:6px}}
.back .legal{{border-top:1px solid var(--line);padding-top:20px;font-size:.78rem;line-height:1.6;color:var(--soft)}}
.back .legal b{{display:block;font-family:"Times New Roman",serif;font-weight:400;font-size:1.05rem;color:var(--ink)}}
/* phones */
@media (max-width:700px){{
  body{{padding:12px 8px 40px}}
  .page{{min-height:0}}
  .cover{{min-height:92vh}}
  .cover .in,.contents,.stage .txt,.back{{padding-left:26px;padding-right:26px}}
  .cover h1{{font-size:3.4rem}}
  .contents h2,.back h2{{font-size:2.6rem}}
  .stage .ph{{height:220px}}
  .stage h2{{font-size:2.2rem}}
  .foot{{padding:0 26px 22px}}
}}
/* print = the PDF */
@page{{size:8.5in 11in;margin:0}}
@media print{{
  html,body{{background:none;padding:0}}
  .page{{width:8.5in;max-width:none;min-height:11in;margin:0;box-shadow:none;break-after:page}}
  .stage{{min-height:11in}}
  .stage .ph{{height:3in}}
  .stage .txt{{padding:32px 64px 30px}}
  .stage p,.stage li{{font-size:.9rem;line-height:1.6}}
  .stage h2{{font-size:2.6rem;margin-bottom:16px}}
  .foot{{padding:0 64px 26px}}
  .contents li a{{break-inside:avoid}}
  .stage.long .ph{{height:1.7in}}
  .stage.longer .ph{{height:1.1in}}
  .stage.longer p,.stage.longer li{{font-size:.84rem;line-height:1.5}}
  .stage.longer h4{{font-size:1.25rem;margin:16px 0 6px}}
  .stage.longer .txt{{padding-top:22px}}
  a{{text-decoration:none}}
  .cover{{height:11in}}
}}
</style></head><body>
<section class="page cover" id="b-cover" style="background-image:url({IMG}{SHOTS[0]})">
  <div class="in">
    <div class="lab">The booklet</div>
    <h1>{CFG['h1']}</h1>
    <p>{CFG['booklet_intro']}</p>
    <div class="by">Kelsie Jimenez<small>The Perry Group | Real Broker LLC</small></div>
  </div>
</section>
<section class="page contents" id="b-contents">
  <div class="lab">Inside</div>
  <h2><em>Your</em> {len(steps)} stages</h2>
  {TOC}
</section>
{"".join(pages)}
<section class="page back" id="b-back">
  <div>
    <div class="lab">Always available</div>
    <h2><em>Text</em> is the fastest.</h2>
    <p style="font-size:1.02rem;line-height:1.7;max-width:44ch">Any question, any stage, any time. Kelsie reads every message and gets back the same day when she can, next business day at the latest.</p>
    <div class="contact"><a href="sms:+18014202284">801.420.2284</a><a href="mailto:kelsie.jimenez@theperry.group">kelsie.jimenez@theperry.group</a></div>
  </div>
  <div class="legal"><b>Kelsie Jimenez</b>The Perry Group | Real Broker LLC<br/>2168 W Grove Pkwy, Suite 225, Pleasant Grove, UT 84062<br/>Utah Real Estate License 11407496-SA00<br/><br/>This is a private client resource. Not for distribution. Every transaction is different, this guide is a general roadmap, not legal or tax advice.</div>
</section>
</body></html>'''
assert '—' not in html and '&mdash;' not in html
open(sys.argv[2], 'w', encoding='utf-8').write(html)
print(len(steps), 'stages')
