import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,'tests','out');os.makedirs(OUT,exist_ok=True)
import json
from playwright.sync_api import sync_playwright
out={}
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for name,vp in (('desk',{'width':1100,'height':900}),('phone',{'width':390,'height':844})):
        ctx=b.new_context(viewport=vp);pg=ctx.new_page();errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append('console:'+m.text) if m.type=='error' else None)
        pg.goto('file://'+ROOT+'/dist/vanilla-palette.html');pg.wait_for_timeout(300)
        o={'count0':pg.inner_text('#count')}
        pg.click('#tabs a[data-tab=generator]');pg.click('#genAdd');pg.wait_for_timeout(100);o['genAdd']=pg.inner_text('#count')
        pg.click('#undo');o['undo']=pg.inner_text('#count')
        pg.click('#tabs a[data-tab=harmony]')
        for s in pg.locator('#hScheme button').all(): s.click()
        pg.uncheck('#hSnap');pg.click('#hRamps');pg.wait_for_timeout(100);o['harmonyAdd']=pg.inner_text('#count');pg.click('#undo')
        pg.click('#tabs a[data-tab=analysis]');o['dups']=pg.locator('#dups li').count()
        pg.click('#tabs a[data-tab=space]')
        for v in ['top','side','3d']: pg.click(f'[data-view="{v}"]');pg.wait_for_timeout(250)
        pg.click('[data-space=cie]');pg.wait_for_timeout(100)
        pg.click('#tabs a[data-tab=vision]');pg.click('#vSep');pg.wait_for_timeout(300)
        o['fix']=pg.locator('#vFix button').count()
        pg.locator('#vFix button').first.click();pg.wait_for_timeout(200);o['afterFix']=pg.inner_text('#toast')
        pg.click('#undo')
        pg.click('[data-tab=ramps]')
        pg.click('[data-sw="0,0"]');pg.fill('#edHex','#112233');pg.click('#edClose')
        o['choices']=pg.locator('#preset option').evaluate_all("opts=>opts.map(o=>o.value).filter(Boolean)")
        pg.select_option('#preset','inperfect-128');pg.wait_for_timeout(100);o['preset']=[pg.inner_text('#count'),pg.input_value('#palName')]
        o['colors']=pg.locator('[data-sw]').evaluate_all("els=>els.map(el=>el.getAttribute('aria-label').slice(1))")
        pg.click('#pasteBtn');pg.fill('#pastetxt','#112233 #445566 #778899 aabbcc');pg.click('#pasteGo');o['paste']=pg.inner_text('#count')
        pg.click('#saveBtn');pg.reload();pg.wait_for_timeout(300)
        o['fileUrlKeeps']=[pg.inner_text('#count'),pg.evaluate("(JSON.parse(localStorage.getItem('sphereLab.lib.v1'))||[]).length")]
        o['errs']=errs;out[name]=o;ctx.close()
    # favicon picture
    pg=b.new_page(viewport={'width':300,'height':160})
    import re
    src=open(ROOT+'/dist/vanilla-palette.html',encoding='utf-8').read()
    ico=re.search(r'<link rel="icon" href="([^"]+)"',src).group(1)
    pg.set_content(f'<body style="margin:16px;background:#fff"><img src="{ico}" width="128" height="128"><img src="{ico}" width="32" height="32" style="margin-left:20px"><img src="{ico}" width="16" height="16" style="margin-left:20px"></body>')
    pg.screenshot(path=OUT+'/favicon.png');b.close()
print(json.dumps(out,indent=1))
