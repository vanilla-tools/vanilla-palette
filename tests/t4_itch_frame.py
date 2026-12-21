import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,'tests','out');os.makedirs(OUT,exist_ok=True)
import json
from playwright.sync_api import sync_playwright
SRC=open(ROOT+'/dist/vanilla-palette.html',encoding='utf-8').read()
CFG=SRC.replace("const SITE={name:'vanilla-palette',itch:'',home:'',tip:''};","const SITE={name:'vanilla-palette',itch:'https://someone.itch.io/vanilla-palette',home:'https://tools.example/',tip:''};")
PAGE='https://someone.itch.io/vanilla-palette'
GAME='https://html-classic.itch.zone/html/1234567/index.html'
ALLOW="autoplay; fullscreen *; geolocation; microphone; camera; midi; monetization; xr-spatial-tracking; gamepad; gyroscope; accelerometer; xr; cross-origin-isolated; web-share"
def parent(w,h):
    return f'''<!doctype html><title>itch page</title><body style="margin:0;background:#333;color:#eee;font:14px sans-serif">
<p style="margin:8px">Palette sphere lab by someone (stand-in for the itch.io page)</p>
<iframe id="game_drop" src="{GAME}" width="{w}" height="{h}" frameborder="0" scrolling="no" allowfullscreen allow="{ALLOW}" style="display:block;border:0"></iframe>
<p style="margin:8px">Support This Tool</p></body>'''
out={}
def run(b,name,vp,fw,fh):
    ctx=b.new_context(viewport=vp,accept_downloads=True)
    ctx.grant_permissions(['clipboard-read'],origin='https://someone.itch.io')
    def h(r):
        u=r.request.url.split('#')[0]
        if u==PAGE: r.fulfill(status=200,content_type='text/html',body=parent(fw,fh))
        elif u==GAME: r.fulfill(status=200,content_type='text/html; charset=utf-8',body=CFG)
        else: r.fulfill(status=200,content_type='text/html',body='<title>stub</title>stub')
    ctx.route('**/*',h)
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append('console:'+m.text) if m.type=='error' else None)
    pg.goto(PAGE);pg.wait_for_timeout(400)
    fr=[f for f in pg.frames if f.url.startswith('https://html-classic.itch.zone')][0]
    o={}
    o['inframe']=fr.evaluate("document.documentElement.className")
    o['count']=fr.inner_text('#count')
    o['scrollable']=fr.evaluate("[document.body.scrollHeight>document.body.clientHeight, getComputedStyle(document.body).overflowY, document.documentElement.scrollHeight-document.documentElement.clientHeight]")
    box=pg.locator('#game_drop').bounding_box()
    pg.mouse.move(box['x']+box['width']/2,box['y']+box['height']/2);pg.mouse.wheel(0,700);pg.wait_for_timeout(300)
    o['afterWheel']=fr.evaluate("[document.body.scrollTop, Math.round(document.getElementById('tabs').getBoundingClientRect().top), window.scrollY]")
    o['parentScroll']=pg.evaluate("window.scrollY")
    pg.screenshot(path=f'{OUT}/itch-{name}-scrolled.png')
    # Edit on a ramp card jumps to the generator and back to the top
    fr.click('[data-act=gen][data-i="3"]');pg.wait_for_timeout(150)
    o['goTop']=fr.evaluate("[document.body.scrollTop, location.hash]")
    # storage inside the frame, kept over a reload of the itch page
    fr.click('#saveBtn');o['save']=fr.inner_text('#toast')
    o['toastInView']=fr.evaluate("(()=>{const r=document.getElementById('toast').getBoundingClientRect();return r.top>0&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth})()")
    pg.reload();pg.wait_for_timeout(400)
    fr=[f for f in pg.frames if f.url.startswith('https://html-classic.itch.zone')][0]
    fr.click('#tabs a[data-tab=saved]');o['afterReload']=[fr.locator('.sv').count(),fr.inner_text('#svSave')]
    # copy inside the frame (clipboard permission is not passed to the frame)
    fr.click('#tabs a[data-tab=export]');fr.click('[data-f=hex]')
    o['clipApi']=fr.evaluate("navigator.clipboard.writeText('x').then(()=>'allowed',e=>'refused: '+e.name)")
    fr.click('#copyFmt');pg.wait_for_timeout(200);o['copy']=fr.inner_text('#toast')
    try:
        pg.bring_to_front();o['clipboard']=pg.evaluate("navigator.clipboard.readText().then(t=>t.slice(0,21))")
    except Exception as e: o['clipboard']='read failed: '+str(e)[:60]
    # download inside the frame
    fr.click('[data-f=gpl]')
    with pg.expect_download() as d: fr.click('#saveFmt')
    o['download']=d.value.suggested_filename
    with pg.expect_download() as d: fr.click('#dlSwatch')
    o['downloadPng']=d.value.suggested_filename
    # links
    o['links']=fr.evaluate("Object.fromEntries(['tipTop','tipMore','ftTip','ftItch','ftHome'].map(i=>{const a=document.getElementById(i);return [i,a.hidden?null:[a.getAttribute('href'),a.textContent.trim(),a.target]]}))")
    with ctx.expect_page() as np: fr.click('#tipTop')
    o['tipOpens']=np.value.url;np.value.close()
    o['frameStillTool']=fr.evaluate("document.title")
    # swatch editor bar stays at the bottom of the frame
    fr.click('#tabs a[data-tab=ramps]');fr.click('[data-sw="1,2"]');pg.wait_for_timeout(100)
    o['editorAtBottom']=fr.evaluate("(()=>{const r=document.getElementById('editor').getBoundingClientRect();return Math.abs(r.bottom-innerHeight)<2})()")
    fr.click('#tabs a[data-tab=space]');pg.wait_for_timeout(200)
    o['overflowX']=fr.evaluate("document.body.scrollWidth-document.body.clientWidth")
    pg.screenshot(path=f'{OUT}/itch-{name}-space.png')
    fr.click('#tabs a[data-tab=saved]');pg.wait_for_timeout(100);pg.screenshot(path=f'{OUT}/itch-{name}-saved.png')
    o['errs']=errs;out[name]=o;ctx.close()
with sync_playwright() as pw:
    b=pw.chromium.launch()
    run(b,'desk',{'width':1100,'height':800},1000,680)
    run(b,'phone',{'width':390,'height':844},390,760)
    b.close()
print(json.dumps(out,indent=1))
