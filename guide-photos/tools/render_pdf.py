import sys,os
from playwright.sync_api import sync_playwright
src,out=sys.argv[1],sys.argv[2]
with sync_playwright() as pw:
    b=pw.chromium.launch(); pg=b.new_page(viewport={'width':816,'height':1056}); pg.goto('file://'+os.path.abspath(src)); pg.wait_for_timeout(2500)
    pg.emulate_media(media='print')
    r=pg.evaluate("""()=>{const H=1056,res=[];document.querySelectorAll('.stage').forEach(s=>{if(s.scrollHeight>H+2)s.classList.add('long');if(s.scrollHeight>H+2)s.classList.add('longer');res.push(s.id+':'+s.scrollHeight)});return res}""")
    print(r)
    pg.pdf(path=out,width='8.5in',height='11in',print_background=True,margin={'top':'0','bottom':'0','left':'0','right':'0'})
    b.close()
