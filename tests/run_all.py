"""Builds dist/vanilla-palette.html, runs every test and checks the results.
   Needs Python 3 with Playwright and its Chromium:  pip install playwright && playwright install chromium
   Run from anywhere:  python3 tests/run_all.py"""
import json,os,subprocess,sys
from pathlib import Path
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION=(Path(ROOT)/'VERSION').read_text().strip()
RGB=(Path(ROOT)/'palettes/inperfect-128.pal').read_text().splitlines()[3:]
COLORS=['%02x%02x%02x'%tuple(map(int,row.split())) for row in RGB]
PAGE='https://someone.itch.io/vanilla-palette'
def run(name):
    r=subprocess.run([sys.executable,os.path.join(ROOT,'tests',name)],capture_output=True,text=True,cwd=ROOT)
    if r.returncode: raise RuntimeError(name+' crashed:\n'+r.stderr[-1500:])
    return json.loads(r.stdout)
def t1(d):
    for k,v in d.items():
        yield k+' pixel font loads',v['font'] is True
        yield k+' no sideways overflow on any tab',set(v['overflow'].values())=={0}
        yield k+' only the page itself is requested',len(v['reqs'])==1
        yield k+' no errors',v['errs']==[]
        yield k+' support links hidden while not configured',v['tipHidden'] is True
        yield k+' normal scrolling outside itch',v['inframe']==''
def t2(d):
    yield 'save from the top bar',d['save1']=='Saved \u201cinperfect-128\u201d to your list.'
    yield 'card shows unsaved changes','changes not saved yet' in d['changed']
    yield 'undo of a list change restores the entry',d['libFirstColorAfterUndo']==COLORS[0]
    yield 'same name gets a number',d['names2']==['inperfect-128','night test','night test 2']
    yield 'open follows name and link',d['nameAfterOpen']=='inperfect-128' and d['curAfterOpen'] is True
    yield 'top-bar undo after open restores colors, name and link',d['afterTopUndo']==['223344','night test 2',True]
    yield 'delete and undo',d['delCounts']==[3,2,3]
    yield 'list and working palette survive a reload',d['afterReload']==[3,'night test 2','Save changes']
    yield 'backup file',d['bkName']=='vanilla-palette-backup.json' and d['bk']==['vanilla-palette',3,16]
    yield 'files download with real extensions',d['palFile'][0]=='night test 2.pal' and d['cssFile']=='night test 2.css' and d['png'][0].endswith('-spheres.png')
    yield 'copy',d['copy']=='JSON copied.'
    yield 'backup restores into an empty browser',d['restore']==['#saved','Backup loaded: 3 added, 0 updated.',3]
    yield 'second restore adds nothing',d['restoreTwice'][1]==3 and d['restoreTwice'][0].startswith('Nothing new')
    yield 'JSON export loads back with ramp names',d['jsonLoad'][1]==['Gray','Warm gray','Dusty rose'] and d['jsonLoad'][2]=='128 colors \u00b7 16 ramps'
    yield '.pal file loads and undo restores the name',d['palLoad'][1]=='16 colors \u00b7 2 ramps' and d['undoPal']==['128 colors \u00b7 16 ramps','night test 2']
    yield 'wrong file is refused as a backup',d['badBackup'].startswith('That file is not')
    yield 'no errors, no phone overflow',d['errs']==[] and d['errs2']==[] and d['overflowPhone']==0
def t3(d):
    L=d['A_links']
    yield 'tip links point at the itch payment page',all(L[k][0]==PAGE+'/purchase' for k in ('tipTop','tipGo','ftTip'))
    yield 'homepage and itch links',L['ftHome'][0]=='https://tools.example' and L['ftItch'][0]==PAGE and L['tipMore'][0]==PAGE
    yield 'support button opens a new tab',d['A_popup']==PAGE+'/purchase'
    yield 'hide keeps the card away, footer link stays',d['A_hide'][0] is True and d['A_hiddenAfterReload'] is True and d['A_footerStill'] is True
    yield 'phone: 44px button, no overflow',d['A_tipBox']==[44,44] and d['A_phoneOverflow']==0
    yield 'blocked storage: page works and warns',d['B_count']=='128 colors \u00b7 16 ramps' and d['B_warn']==[True,True,0] and d['B_save'].startswith('This browser is not letting') and d['B_editWorks']=='#445566'
    yield 'state saved by the earlier version loads',d['C_old']==['5 colors \u00b7 2 ramps','my-old','200',True] and d['C_fmt']=='tex'
    yield 'preview host: demo support button',d['D_tip']==[True,'#'] and d['D_hash']==''
    yield 'preview host: saves through the host',d['D_saved']==['inperfect-128.pal.txt','vanilla-palette-backup.json']
    yield 'preview host: state handed back after reload',d['D2_hot']==['3 colors \u00b7 1 ramp','from-hot'] and d['D2_noSave'][:2]==[True,True]
    yield 'preview host: starts even if the host never answers',d['D3_lateStart']=='128 colors \u00b7 16 ramps'
    yield 'no errors',all(d[k]==[] for k in d if k.endswith('errs'))
def t4(d):
    for k,o in d.items():
        yield k+' scrolls inside itself in the frame',o['inframe']=='inframe' and o['afterWheel']==[700,0,0] and o['parentScroll']==0
        yield k+' jump to another tab returns to the top',o['goTop']==[0,'#generator']
        yield k+' storage works in the frame and survives a reload',o['afterReload']==[1,'Save changes']
        yield k+' copy works although the clipboard call is refused',o['clipApi'].startswith('refused') and o['copy']=='Hex list copied.' and o['clipboard'].startswith(COLORS[0])
        yield k+' downloads work in the frame',o['download']=='inperfect-128.gpl' and o['downloadPng'].endswith('-swatches.png')
        yield k+' support link opens outside the frame',o['tipOpens']==PAGE+'/purchase' and o['frameStillTool']=='vanilla-palette'
        yield k+' message and editor bar stay in view',o['toastInView'] is True and o['editorAtBottom'] is True and o['overflowX']==0
        yield k+' no errors of its own',all('Clipboard API' in e for e in o['errs']) and len(o['errs'])<=1
def t5(d):
    for k,o in d.items():
        yield k+' generator add and undo',o['genAdd']=='136 colors \u00b7 17 ramps' and o['undo']=='128 colors \u00b7 16 ramps'
        yield k+' harmony add',o['harmonyAdd']=='152 colors \u00b7 19 ramps'
        yield k+' vision correction applies',o['fix']==2 and o['afterFix'].startswith('Correction applied')
        yield k+' only inperfect-128 is available',o['choices']==['inperfect-128']
        yield k+' preset matches the palette file',o['colors']==COLORS and len(COLORS)==128
        yield k+' preset and paste',o['preset']==['128 colors \u00b7 16 ramps','inperfect-128'] and o['paste']=='4 colors \u00b7 1 ramp'
        yield k+' opened straight from disk it still saves',o['fileUrlKeeps']==['4 colors \u00b7 1 ramp',1]
        yield k+' no errors',o['errs']==[]
def t6(d):
    yield 'name in title, heading, footer, backup',d['std']['title']=='vanilla-palette' and d['std']['h1']=='vanilla-palette' and d['std']['footer']=='vanilla-palette '+VERSION and d['std']['backup']==['vanilla-palette-backup.json','vanilla-palette']
    yield 'version follows VERSION after renaming',d['alt']['footer']=='Other Name 2 '+VERSION
    yield 'another name in SITE follows everywhere',d['alt']['title']=='Other Name 2' and d['alt']['h1']=='Other Name 2' and d['alt']['backup']==['other-name-2-backup.json','other-name-2']
    yield 'no overflow, no errors',d['std']['overflow']==0 and d['alt']['overflow']==0 and d['std']['errs']==[] and d['alt']['errs']==[]
subprocess.run([sys.executable,os.path.join(ROOT,'tools','build.py')],check=True,cwd=ROOT)
bad=0;total=0
for name,chk in (('t1_smoke.py',t1),('t2_saving.py',t2),('t3_links_storage_host.py',t3),('t4_itch_frame.py',t4),('t5_regression.py',t5),('t6_name.py',t6)):
    try: res=list(chk(run(name)))
    except Exception as e: res=[('ran without crashing: '+str(e)[:300],False)]
    for what,ok in res:
        total+=1;bad+=not ok
        if not ok: print('FAIL',name,'-',what)
    print(('ok  ' if all(ok for _,ok in res) else 'FAIL'),name,f'({len(res)} checks)')
print(f'{total-bad} of {total} checks passed');sys.exit(1 if bad else 0)
