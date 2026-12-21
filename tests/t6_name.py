import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,'tests','out');os.makedirs(OUT,exist_ok=True)
import json
from playwright.sync_api import sync_playwright
SRC=open(ROOT+'/dist/vanilla-palette.html',encoding='utf-8').read()
ALT=SRC.replace("name:'vanilla-palette'","name:'Other Name 2'");assert ALT!=SRC
URL='https://tools.example/vanilla-palette/'
out={}
def handler(html):
    def h(route): route.fulfill(status=200,content_type='text/html; charset=utf-8',body=html)
    return h
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for tag,html,vp in (('std',SRC,{'width':390,'height':844}),('alt',ALT,{'width':1100,'height':900})):
        ctx=b.new_context(viewport=vp,accept_downloads=True)
        ctx.route('**/*',handler(html))
        pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(URL);pg.wait_for_timeout(250)
        o={'title':pg.title(),'h1':pg.inner_text('h1'),'footer':pg.inner_text('#ftName'),'overflow':pg.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")}
        pg.click('#tabs a[data-tab=saved]')
        with pg.expect_download() as d: pg.click('#bkSave')
        o['backup']=[d.value.suggested_filename,json.load(open(d.value.path()))['app']]
        o['errs']=errs;out[tag]=o;ctx.close()
    b.close()
print(json.dumps(out,indent=1))
