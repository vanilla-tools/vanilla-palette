import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,'tests','out');os.makedirs(OUT,exist_ok=True)
import json,re,sys,os
from playwright.sync_api import sync_playwright
SRC=open(ROOT+'/dist/vanilla-palette.html',encoding='utf-8').read()
URL='https://tools.example/palette-sphere-lab.html'
res={}
def serve(ctx,html=SRC):
    ctx.route('**/*',lambda r:(r.fulfill(status=200,content_type='text/html; charset=utf-8',body=html) if r.request.url.split('#')[0]==URL else r.abort()))
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for name,vp in (('desk',{'width':1100,'height':900}),('phone',{'width':390,'height':844})):
        ctx=b.new_context(viewport=vp,accept_downloads=True);serve(ctx)
        pg=ctx.new_page();errs=[];reqs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append('console:'+m.text) if m.type=='error' else None)
        pg.on('request',lambda r:reqs.append(r.url))
        pg.goto(URL);pg.wait_for_timeout(300)
        r={}
        r['font']=pg.evaluate("document.fonts.check('700 30px \"Lab Pixel\"')")
        r['h1font']=pg.evaluate("getComputedStyle(document.querySelector('h1')).fontFamily")
        r['count']=pg.inner_text('#count')
        r['tipHidden']=pg.evaluate("[...document.querySelectorAll('#tipTop,#tipCard,#ftTip,#ftHome,#ftItch')].every(e=>e.hidden)")
        r['inframe']=pg.evaluate("document.documentElement.className")
        over={}
        for t in ['ramps','generator','harmony','analysis','space','vision','export','saved']:
            pg.click(f'#tabs a[data-tab={t}]');pg.wait_for_timeout(120)
            over[t]=pg.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
            vis=pg.evaluate(f"!document.getElementById('t-{t}').hidden")
            assert vis,t
            pg.screenshot(path=f'{OUT}/{name}-{t}.png')
        r['overflow']=over
        r['reqs']=[u for u in reqs if not u.startswith('data:') and not u.startswith('blob:')]
        r['errs']=errs
        res[name]=r;ctx.close()
    b.close()
print(json.dumps(res,indent=1))
