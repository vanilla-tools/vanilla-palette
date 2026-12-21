import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,'tests','out');os.makedirs(OUT,exist_ok=True)
import json,re,sys,os
from playwright.sync_api import sync_playwright
SRC=open(ROOT+'/dist/vanilla-palette.html',encoding='utf-8').read()
URL='https://tools.example/palette-sphere-lab.html'
def serve(ctx,html=SRC):
    ctx.route('**/*',lambda r:(r.fulfill(status=200,content_type='text/html; charset=utf-8',body=html) if r.request.url.split('#')[0]==URL else r.abort()))
out={}
def T(pg):return pg.inner_text('#toast')
with sync_playwright() as pw:
    b=pw.chromium.launch()
    ctx=b.new_context(viewport={'width':1100,'height':900},accept_downloads=True);serve(ctx)
    pg=ctx.new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append('console:'+m.text) if m.type=='error' else None)
    pg.goto(URL);pg.wait_for_timeout(200)
    # --- save from the header, on the ramps tab
    pg.click('#saveBtn');out['save1']=T(pg)
    pg.click('#tabs a[data-tab=saved]')
    out['cards1']=pg.evaluate("[...document.querySelectorAll('.sv')].map(e=>e.innerText.replace(/\\n+/g,' | '))")
    out['btns1']=[pg.inner_text('#svSave'),pg.is_hidden('#svNew')]
    # --- edit a color, card must say changed
    pg.click('#tabs a[data-tab=ramps]');pg.click('[data-sw="0,0"]');pg.fill('#edHex','#223344');pg.click('#edClose')
    pg.click('#tabs a[data-tab=saved]')
    out['changed']=pg.inner_text('.sv .note')
    pg.click('#svSave');out['save2']=pg.inner_text('#svMsgT');out['undoShown']=pg.is_visible('#svUndo')
    out['afterSave2']=pg.inner_text('.sv .note')
    # undo the list change -> entry back to original first color
    pg.click('#svUndo');out['undoMsg']=pg.inner_text('#svMsgT')
    out['libFirstColorAfterUndo']=pg.evaluate("JSON.parse(localStorage.getItem('sphereLab.lib.v1'))[0].ramps[0].colors[0]")
    # --- save as new under a new name
    pg.fill('#svName','night test');pg.click('#svNew');out['saveNew']=pg.inner_text('#svMsgT')
    out['names']=pg.evaluate("JSON.parse(localStorage.getItem('sphereLab.lib.v1')).map(e=>e.name)")
    # same name again -> gets a number
    pg.click('#svNew');out['names2']=pg.evaluate("JSON.parse(localStorage.getItem('sphereLab.lib.v1')).map(e=>e.name)")
    out['palNameSynced']=pg.input_value('#palName')
    # --- open the first one; working palette + name follow; top undo restores
    first=pg.evaluate("JSON.parse(localStorage.getItem('sphereLab.lib.v1'))[0].id")
    pg.click(f'[data-open="{first}"]');out['open']=pg.inner_text('#svMsgT')
    out['nameAfterOpen']=pg.input_value('#svName')
    out['curAfterOpen']=pg.evaluate("JSON.parse(localStorage.getItem('sphereLab.v1')).cur")==first
    out['firstColorAfterOpen']=pg.evaluate("JSON.parse(localStorage.getItem('sphereLab.v1')).ramps[0].colors[0]")
    pg.click('#undo');out['afterTopUndo']=pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('sphereLab.v1'));return [s.ramps[0].colors[0],s.name,s.cur!==null]})()")
    # --- delete + undo
    n0=pg.locator('.sv').count();pg.click(f'[data-del="{first}"]');n1=pg.locator('.sv').count();out['del']=pg.inner_text('#svMsgT')
    pg.click('#svUndo');n2=pg.locator('.sv').count();out['delCounts']=[n0,n1,n2]
    # --- reload: list and working palette persist
    pg.reload();pg.wait_for_timeout(200);pg.click('#tabs a[data-tab=saved]')
    out['afterReload']=[pg.locator('.sv').count(),pg.input_value('#svName'),pg.inner_text('#svSave')]
    # --- backup download
    with pg.expect_download() as d: pg.click('#bkSave')
    dl=d.value;path=dl.path();out['bkName']=dl.suggested_filename
    bk=json.load(open(path));out['bk']=[bk['app'],len(bk['saved']),len(bk['working']['ramps'])]
    open(OUT+'/bk.json','w').write(open(path).read())
    # --- export save: real extension
    pg.click('#tabs a[data-tab=export]');pg.click('[data-f=pal]')
    with pg.expect_download() as d: pg.click('#saveFmt')
    dl=d.value;out['palFile']=[dl.suggested_filename,open(dl.path(),'rb').read(20)]
    out['fmtFile']=pg.inner_text('#fmtFile')
    pg.click('[data-f=css]')
    with pg.expect_download() as d: pg.click('#saveFmt')
    out['cssFile']=d.value.suggested_filename
    with pg.expect_download() as d: pg.click('#dlBalls')
    out['png']=[d.value.suggested_filename,open(d.value.path(),'rb').read(4)]
    # json export -> file -> load back keeps ramp names
    pg.click('[data-f=json]')
    with pg.expect_download() as d: pg.click('#saveFmt')
    jpath=OUT+'/exp.json';d.value.save_as(jpath)
    pg.click('#copyFmt');pg.wait_for_timeout(100);out['copy']=T(pg)
    out['errs']=errs
    ctx.close()

    # fresh browser: load the backup, then a JSON palette, then pasted backup text
    ctx=b.new_context(viewport={'width':390,'height':844},accept_downloads=True);serve(ctx)
    pg=ctx.new_page();errs2=[];pg.on('pageerror',lambda e:errs2.append(str(e)))
    pg.goto(URL);pg.wait_for_timeout(200)
    pg.set_input_files('#file',OUT+'/bk.json');pg.wait_for_timeout(200)
    out['restore']=[pg.evaluate("location.hash"),pg.inner_text('#svMsgT'),pg.locator('.sv').count()]
    pg.set_input_files('#bkFile',OUT+'/bk.json');pg.wait_for_timeout(200)
    out['restoreTwice']=[pg.inner_text('#svMsgT'),pg.locator('.sv').count()]
    pg.click('#tabs a[data-tab=ramps]')
    pg.set_input_files('#file',jpath);pg.wait_for_timeout(200)
    out['jsonLoad']=[T(pg),pg.evaluate("[...document.querySelectorAll('.card input.nm')].slice(0,3).map(e=>e.value)"),pg.inner_text('#count')]
    # A small flat palette tests regrouping independently of the built-in preset.
    sample = {'name':'sample.pal','mimeType':'text/plain',
              'buffer':('JASC-PAL\r\n0100\r\n16\r\n'+''.join(f'{i} {i} {i}\r\n' for i in range(16))).encode()}
    pg.set_input_files('#file',sample);pg.wait_for_timeout(200)
    out['palLoad']=[T(pg),pg.inner_text('#count'),pg.input_value('#palName')]
    pg.click('#undo');out['undoPal']=[pg.inner_text('#count'),pg.input_value('#palName')]
    pg.set_input_files('#bkFile',sample);pg.wait_for_timeout(150);out['badBackup']=T(pg)
    out['overflowPhone']=pg.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
    pg.click('#tabs a[data-tab=saved]');pg.screenshot(path=OUT+'/phone-saved-list.png',full_page=True)
    out['errs2']=errs2
    ctx.close();b.close()
print(json.dumps(out,indent=1,default=str))
