import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,'tests','out');os.makedirs(OUT,exist_ok=True)
import json,re,sys
sys.path.insert(0,ROOT)
from tools.build import render_page
from playwright.sync_api import sync_playwright
SRC=open(ROOT+'/dist/vanilla-palette.html',encoding='utf-8').read()
HOST=render_page(preview=True)
CFG=SRC.replace("const SITE={name:'vanilla-palette',itch:'',home:'',tip:''};","const SITE={name:'vanilla-palette',itch:'https://someone.itch.io/vanilla-palette/',home:'https://tools.example/',tip:''};")
assert CFG!=SRC
URL='https://tools.example/palette-sphere-lab.html'
out={}
def serve(ctx,html):
    ctx.route('**/*',lambda r:(r.fulfill(status=200,content_type='text/html; charset=utf-8',body=html) if r.request.url.split('#')[0]==URL else r.fulfill(status=200,content_type='text/html',body='<title>other</title>ok')))
with sync_playwright() as pw:
    b=pw.chromium.launch()
    # ---- A: configured links on the homepage
    ctx=b.new_context(viewport={'width':1100,'height':900});serve(ctx,CFG);pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_timeout(200)
    out['A_links']=pg.evaluate("Object.fromEntries(['tipTop','tipGo','tipMore','ftTip','ftItch','ftHome'].map(i=>{const a=document.getElementById(i);return [i,a.hidden?null:[a.getAttribute('href'),a.textContent.trim(),a.target,a.rel]]}))")
    out['A_aria']=pg.get_attribute('#tipTop','aria-label')
    pg.screenshot(path=OUT+'/cfg-desk-top.png')
    pg.click('#tabs a[data-tab=export]');pg.wait_for_timeout(100);pg.locator('#tipCard').scroll_into_view_if_needed();pg.screenshot(path=OUT+'/cfg-desk-export.png')
    out['A_card']=pg.inner_text('#tipCard')
    with ctx.expect_page() as np: pg.click('#tipTop')
    out['A_popup']=np.value.url
    pg.click('#tipHide');out['A_hide']=[pg.is_hidden('#tipCard'),pg.inner_text('#toast')]
    pg.reload();pg.wait_for_timeout(200);pg.click('#tabs a[data-tab=export]');out['A_hiddenAfterReload']=pg.is_hidden('#tipCard');out['A_footerStill']=pg.is_visible('#ftTip')
    out['A_errs']=errs;ctx.close()
    ctx=b.new_context(viewport={'width':390,'height':844});serve(ctx,CFG);pg=ctx.new_page();pg.goto(URL);pg.wait_for_timeout(200)
    pg.screenshot(path=OUT+'/cfg-phone-top.png');out['A_phoneOverflow']=pg.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
    out['A_tipBox']=pg.evaluate("(()=>{const r=document.getElementById('tipTop').getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})()")
    pg.click('#tabs a[data-tab=export]');pg.locator('#tipCard').scroll_into_view_if_needed();pg.screenshot(path=OUT+'/cfg-phone-export.png');ctx.close()

    # ---- B: storage blocked
    ctx=b.new_context(viewport={'width':1100,'height':900});serve(ctx,SRC)
    ctx.add_init_script("Storage.prototype.setItem=function(){throw new DOMException('blocked','SecurityError')};Storage.prototype.getItem=function(){throw new DOMException('blocked','SecurityError')}")
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(URL);pg.wait_for_timeout(200)
    out['B_count']=pg.inner_text('#count');pg.click('#saveBtn');out['B_save']=pg.inner_text('#toast')
    pg.click('#tabs a[data-tab=saved]');out['B_warn']=[pg.is_visible('#svWarn'),pg.is_hidden('#svAuto'),pg.locator('.sv').count()]
    pg.click('[data-tab=ramps]');pg.click('[data-sw="0,0"]');pg.fill('#edHex','#445566');out['B_editWorks']=pg.evaluate("document.querySelector('[data-sw=\"0,0\"]').getAttribute('aria-label')")
    out['B_errs']=errs;ctx.close()

    # ---- C: state saved by the earlier version (no 'cur', old undo format irrelevant)
    old={"ramps":[{"name":"Old one","colors":["112233","445566","778899"]},{"name":"Two","colors":["aa3344","cc5566"]}],"name":"my-old","ang":"200","res":"32","dith":True,"gen":{"n":6},"hm":{"base":"112233","scheme":"square","model":"hsl"},"v":{"type":"protan","str":0.8,"T":0.05,"max":0.06},"s3":{"space":"cie","lines":False},"fmt":"tex"}
    ctx=b.new_context(viewport={'width':1100,'height':900});serve(ctx,SRC);pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.evaluate("s=>{localStorage.clear();localStorage.setItem('sphereLab.v1',s)}",json.dumps(old));pg.reload();pg.wait_for_timeout(200)
    out['C_old']=[pg.inner_text('#count'),pg.input_value('#palName'),pg.input_value('#ang'),pg.is_checked('#dith')]
    pg.click('#tabs a[data-tab=export]');out['C_fmt']=pg.evaluate("document.querySelector('#fmts [aria-pressed=true]').dataset.f")
    pg.click('#tabs a[data-tab=saved]');out['C_saved']=[pg.inner_text('#svSave'),pg.input_value('#svName')]
    out['C_errs']=errs;ctx.close()

    # ---- D: the preview host (window.claude present)
    ctx=b.new_context(viewport={'width':1100,'height':900});serve(ctx,HOST)
    ctx.add_init_script("""window.__saved=[];window.__snap=null;
      window.claude={use:n=>new Promise(r=>setTimeout(()=>r(n==='downloads'?{save:async o=>{window.__saved.push(o.filename)}}:null),80)),
      hot:{snapshot(f){window.__snap=f},ready(cb){setTimeout(()=>cb(window.__hot||{}),30)}}};""")
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(URL);pg.wait_for_timeout(400)
    out['D_count']=pg.inner_text('#count')
    out['D_tip']=[pg.is_visible('#tipTop'),pg.get_attribute('#tipTop','href')]
    pg.click('#tipTop');out['D_tipMsg']=pg.inner_text('#toast');out['D_hash']=pg.evaluate("location.hash")
    pg.click('#tabs a[data-tab=export]');pg.click('[data-f=pal]');out['D_fmtFile']=pg.inner_text('#fmtFile');pg.click('#saveFmt');pg.wait_for_timeout(100)
    pg.click('#tabs a[data-tab=saved]');pg.click('#bkSave');pg.wait_for_timeout(100)
    out['D_saved']=pg.evaluate("window.__saved")
    out['D_snap']=pg.evaluate("(()=>{const s=window.__snap();return [Object.keys(s),s.state.ramps.length,Object.keys(s.state).join(',')]})()")
    out['D_errs']=errs;ctx.close()
    # host, with a hot state handed back after a reload
    ctx=b.new_context(viewport={'width':1100,'height':900});serve(ctx,HOST)
    ctx.add_init_script("""window.__hot={state:{ramps:[{name:'Hot',colors:['101010','808080','f0f0f0']}],name:'from-hot',ang:'90',res:'40',dith:false,fmt:'css',cur:null}};
      window.claude={use:n=>Promise.resolve(null),hot:{snapshot(f){},ready(cb){setTimeout(()=>cb(window.__hot),30)}}};""")
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(URL);pg.wait_for_timeout(300)
    out['D2_hot']=[pg.inner_text('#count'),pg.input_value('#palName')]
    pg.click('#tabs a[data-tab=export]');out['D2_noSave']=[pg.is_hidden('#saveFmt'),pg.is_hidden('#dlbar'),pg.inner_text('#fmtFile')]
    pg.click('#tabs a[data-tab=saved]');out['D2_bk']=pg.is_hidden('#bkSave')
    out['D2_errs']=errs;ctx.close()
    # host where hot.ready never answers: the page must still start
    ctx=b.new_context(viewport={'width':1100,'height':900});serve(ctx,HOST)
    ctx.add_init_script("window.claude={use:n=>new Promise(()=>{}),hot:{snapshot(f){},ready(cb){}}};")
    pg=ctx.new_page();pg.goto(URL);pg.wait_for_timeout(1900);out['D3_lateStart']=pg.inner_text('#count');ctx.close()
    b.close()
print(json.dumps(out,indent=1))
