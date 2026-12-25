# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""Plasma shell theme: one set of SVGs (colors resolve at runtime) + a `colors` file per family."""
import os, json, gzip, shutil, math
from svg import *
from palette import *
import schemes
R=14
def write(root,path,doc):
    f=f'{root}/{path}.svgz'; os.makedirs(os.path.dirname(f),exist_ok=True)
    with open(f,'wb') as fh: fh.write(gzip.compress(doc.svg().encode(),9,mtime=0))
def path(d,c,o=1): return f'<path d="{d}" {cls(c)} fill-rule="evenodd"'+(f' fill-opacity="{n(o)}"' if o!=1 else '')+'/>'
SH=[(3,10,.26,0),(1,3,.22,0)]
def surface(rad,margin,fill='Background',cell=16,inset=0,shadow_pad=12,thick=None,line='Frame'):
    d=Doc(); d.frame('',rad,cell,fill=fill,stroke=line,mask=True); d.margins('',*(margin,)*4)
    if inset is not None: d.margins('',*(inset,)*4,kind='inset')
    if thick is not None:
        d.raw('thick-center',24,24,lambda x,y:path(rr(x,y,24,24,(0,)*4),fill)); d.margins('thick',*(thick,)*4)
    d.shadow('shadow',rad,shadow_pad,shadow_pad+cell,SH); d.margins('shadow',*(shadow_pad,)*4); d.margins('shadow',*(shadow_pad,)*4,kind='inset'); d.tile()
    return d
def build(root):
    if os.path.isdir(root): shutil.rmtree(root)
    # --- large surfaces -------------------------------------------------
    panel=surface(leaf(14,3),5,thick=8); dialog=surface(leaf(16,3),8,cell=18); tip=surface(leaf(11,3),7,fill='Background',cell=12)
    for v in ('','solid/','opaque/','translucent/'):
        write(root,v+'widgets/panel-background',panel); write(root,v+'dialogs/background',dialog); write(root,v+'widgets/tooltip',tip)
    # desktop widgets: shadow is baked into the frame
    pad=10; cell=30; d=Doc()
    d.shadow('base',leaf(18,3),pad,cell,[(3,9,.30,0),(1,3,.20,0)])   # drawn first, then covered by the sheet
    base=d.b; d.b=[]; imgs={}
    for t in base:
        k=t.split('id="base-')[1].split('"')[0]; imgs[k]=t.replace(f'id="base-{k}" ','')
    d2=Doc(); d2.frame('',leaf(18,3),cell,fill='Background',stroke='Frame',inset=pad)
    # merge: put each shadow image inside the matching slice
    import re
    out=[]
    for t in d2.b:
        k=re.match(r'<g id="([a-z]+)">',t).group(1); im=imgs[k]; gx,gy=[float(v) for v in re.search(r'<rect x="([\d.]+)" y="([\d.]+)"',t).groups()]
        im=re.sub(r' x="[\d.]+" y="[\d.]+"',f' x="{n(gx)}" y="{n(gy)}"',im,1); out.append(t.replace(f'<g id="{k}">',f'<g id="{k}">'+im))
    d2.b=out; d2.margins('',*(pad+8,)*4); d2.margins('',*(pad,)*4,kind='inset'); d2.stretch()
    for v in ('','solid/','translucent/'): write(root,v+'widgets/background',d2)
    d=surface(leaf(18,3),10,cell=20); write(root,'widgets/translucentbackground',d)
    # --- buttons ---------------------------------------------------------
    L=leaf(10,2); F=leaf(10,2,True); d=Doc()
    d.frame('normal',L,11,fill='ButtonBackground',stroke='Frame'); d.margins('normal',8,6,8,6); d.frame('mask-normal',L,11,fill='#000000')
    d.frame('hover',L,11,stroke='Highlight',sw=1.5); d.margins('hover',0,0,0,0)
    d.frame('pressed',F,11,fill='Highlight',fo=.34,stroke='Highlight',sw=1.5); d.margins('pressed',8,6,8,6)
    d.frame('focus',leaf(12,4),13,stroke='Highlight',sw=2,so=.65); d.margins('focus',2,2,2,2)
    d.frame('shadow',L,11,fill='#000000',fo=0); d.margins('shadow',0,0,0,0)
    d.frame('toolbutton-hover',L,11,fill='Text',fo=.10); d.margins('toolbutton-hover',6,6,6,6)
    d.frame('toolbutton-pressed',F,11,fill='Text',fo=.20); d.margins('toolbutton-pressed',6,6,6,6)
    d.frame('toolbutton-focus',leaf(12,4),13,stroke='Highlight',sw=2,so=.65); d.margins('toolbutton-focus',2,2,2,2)
    d.hint('normal-hint-compose-over-border',4,4); d.hint('pressed-hint-compose-over-border',4,4); d.tile(); write(root,'widgets/button',d)
    # places you write in stay plain sheets
    q=(3,3,3,3); d=Doc(); d.frame('base',q,5,fill='ViewBackground',stroke='Frame'); d.margins('base',7,6,7,6)
    d.frame('hover',q,5,stroke='Highlight',so=.75); d.margins('hover',0,0,0,0); d.frame('focus',q,5,stroke='Highlight',sw=1.5); d.margins('focus',0,0,0,0)
    d.frame('focusframe',(5,)*4,7,stroke='Highlight',sw=2,so=.5); d.margins('focusframe',2,2,2,2); d.hint('hint-focus-over-base',2,2); d.tile(); write(root,'widgets/lineedit',d)
    # --- rows and items --------------------------------------------------
    L=leaf(9,2); F=leaf(9,2,True); d=Doc()
    d.frame('normal',L,10,fill='Text',fo=0); d.margins('normal',7,6,7,6); d.frame('hover',L,10,fill='Text',fo=.09); d.frame('pressed',F,10,fill='Highlight',fo=.34,stroke='Highlight',so=.9); d.margins('pressed',7,6,7,6)
    d.frame('section',q,5,fill='Text',fo=.05); d.margins('section',7,6,7,6); d.raw('separator',24,1,lambda x,y:path(rr(x,y,24,1,(0,)*4),'Text',.18)); d.tile(); write(root,'widgets/listitem',d)
    L=leaf(11,2); F=leaf(11,2,True); d=Doc()
    d.frame('normal',L,12,fill='Text',fo=0); d.frame('hover',L,12,fill='Text',fo=.10); d.frame('selected',F,12,fill='Highlight',fo=.32,stroke='Highlight',so=.95); d.frame('selected+hover',F,12,fill='Highlight',fo=.42,stroke='Highlight'); d.tile(); write(root,'widgets/viewitem',d)
    d=Doc(); L=leaf(8,2);F=leaf(8,2,True)
    d.frame('normal',L,9,fill='Text',fo=0); d.margins('normal',9,8,9,8); d.frame('hover',L,9,fill='Text',fo=.12); d.margins('hover',9,8,9,8); d.frame('pressed',F,9,fill='Highlight',fo=.4); d.margins('pressed',9,8,9,8); d.tile(); write(root,'widgets/menubaritem',d)
    # --- task switcher in the panel ---------------------------------------
    d=Doc(); L=leaf(13,3); F=leaf(13,3,True); c=18; I=4
    for pre in ('','north-','west-','east-'):
        d.frame(pre+'normal',L,c,fill='Text',fo=.10,inset=I); d.frame(pre+'hover',L,c,fill='Text',fo=.20,inset=I); d.frame(pre+'minimized',L,c,stroke='Text',so=.24,sw=1,inset=I)
        d.frame(pre+'focus',F,c,fill='Highlight',fo=.40,stroke='Highlight',sw=2,inset=I); d.frame(pre+'attention',L,c,fill='NeutralText',fo=.45,stroke='NeutralText',sw=2,inset=I); d.frame(pre+'progress',L,c,fill='Highlight',fo=.55,inset=I)
        d.margins(pre+'normal',6,6,6,6)
    ch={'top':'M3,7.5L5.5,5L8,7.5','bottom':'M3,4L5.5,6.5L8,4','left':'M7,3L4.5,5.5L7,8','right':'M4,3L6.5,5.5L4,8'}
    for k,v in ch.items():
        d.raw('group-expander-'+k,11,11,lambda x,y,v=v:f'<path transform="translate({x},{n(y)})" d="{v}" class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')
    d.tile(); write(root,'widgets/tasks',d)
    # --- tabs -------------------------------------------------------------
    d=Doc()
    for s in ('north','south','east','west'):
        d.frame(s+'-active-tab',leaf(9,2,True),10,fill='Highlight',fo=.34,stroke='Highlight',so=.9); d.margins(s+'-active-tab',7,6,7,6)
    d.tile(); write(root,'widgets/tabbar',d)
    # --- switch, slider, bars --------------------------------------------
    d=Doc()
    def third(pre,rad,c,o,st=None,so=1):
        H=16
        for part,(x0,x1) in {'left':(0,8),'center':(8,13),'right':(13,21)}.items():
            def body(ox,oy,x0=x0,x1=x1):
                a=Doc.cut(ox,oy,21,H,0,rad,x0,x1,0,H,0) if part=='center' else None
                r=[rad[0] if x0==0 else 0,rad[1] if x1==21 else 0,rad[2] if x1==21 else 0,rad[3] if x0==0 else 0]
                w=x1-x0; s=path(rr(ox,oy,w,H,r),c,o)
                if st:
                    t=1; inner=[max(0,v-t) for v in r]; ix=ox+(t if x0==0 else 0); iw=w-(t if x0==0 else 0)-(t if x1==21 else 0)
                    s+=path(rr(ox,oy,w,H,r)+' '+rr(ix,oy+t,iw,H-2*t,inner),st,so)
                return s
            d.raw(f'{pre}-{part}',x1-x0,H,body)
    third('inactive',leaf(8,3),'Text',.16,'Text',.35); third('active',leaf(8,3,True),'Highlight',1); d.hint('hint-bar-size',38,16)
    hl=leaf(8,3)
    d.raw('handle',22,22,lambda x,y:path(rr(x+1,y+1,20,20,hl),'ButtonBackground')+path(ring(x+1,y+1,20,20,hl,1),'Frame')+path(rr(x+7,y+7,8,8,leaf(4,1)),'Text',.55))
    d.raw('handle-hover',22,22,lambda x,y:path(rr(x+1,y+1,20,20,hl),'ButtonBackground')+path(ring(x+1,y+1,20,20,hl,1.5),'Highlight')+path(rr(x+7,y+7,8,8,leaf(4,1)),'Text',.8))
    d.raw('handle-pressed',22,22,lambda x,y:path(rr(x+1,y+1,20,20,leaf(8,3,True)),'Highlight'))
    d.raw('handle-focus',26,26,lambda x,y:path(ring(x+1,y+1,24,24,leaf(10,5),2),'Highlight',.65)); d.raw('handle-shadow',28,28,lambda x,y:''); d.stretch(); write(root,'widgets/switch',d)
    d=Doc(); b=leaf(3,1); d.frame('groove',b,3,fill='Text',fo=.22,mid=3); d.frame('groove-highlight',b,3,fill='Highlight',mid=3)
    for o in ('horizontal','vertical'):
        d.raw(f'{o}-slider-handle',20,20,lambda x,y:path(rr(x+1,y+1,18,18,leaf(8,3)),'ButtonBackground')+path(ring(x+1,y+1,18,18,leaf(8,3),2),'Highlight'))
        d.raw(f'{o}-slider-hover',20,20,lambda x,y:path(rr(x+1,y+1,18,18,leaf(8,3,True)),'Highlight'))
        d.raw(f'{o}-slider-focus',24,24,lambda x,y:path(ring(x,y,24,24,leaf(11,6),2),'Highlight',.6)); d.raw(f'{o}-slider-shadow',26,26,lambda x,y:'')
    d.hint('hint-handle-size',20,20); d.tile(); write(root,'widgets/slider',d)
    for nm in ('horizontal','vertical'):
        d=Doc(); d.frame('bar-inactive',b,3,fill='Text',fo=.20,mid=3); d.frame('bar-active',b,3,fill='Highlight',mid=3); d.hint('hint-bar-size',6,6); d.tile(); write(root,f'widgets/bar_meter_{nm}',d)
    d=Doc()
    for o in ('horizontal','vertical'):
        d.frame(f'background-{o}',b,3,fill='Text',fo=.10,mid=3); d.margins(f'background-{o}',6,6,6,6,kind='inset')
    d.frame('slider',b,3,fill='Text',fo=.45,mid=3); d.margins('slider',6,6,6,6,kind='inset'); d.frame('mouseover-slider',b,3,fill='Highlight',mid=3); d.margins('mouseover-slider',6,6,6,6,kind='inset'); d.hint('hint-scrollbar-size',6,6); d.tile(); write(root,'widgets/scrollbar',d)
    # --- check marks -------------------------------------------------------
    d=Doc(); d.raw('checkbox',16,16,lambda x,y:f'<path transform="translate({x},{n(y)})" d="M4,8.4L7,11.2L12,5" class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="2"/>')
    d.raw('radiobutton',16,16,lambda x,y:path(rr(x+5,y+5,6,6,(3,3,3,3)),'Text')); write(root,'widgets/checkmarks',d)
    d=Doc(); ci=(8,)*4
    d.raw('normal',16,16,lambda x,y:path(rr(x,y,16,16,ci),'ButtonBackground')+path(ring(x,y,16,16,ci,1),'Frame')); d.raw('checked',16,16,lambda x,y:path(rr(x,y,16,16,ci),'Highlight',.34)+path(ring(x,y,16,16,ci,1.5),'Highlight'))
    d.raw('hover',16,16,lambda x,y:path(ring(x,y,16,16,ci,1.5),'Highlight')); d.raw('focus',20,20,lambda x,y:path(ring(x,y,20,20,(10,)*4,2),'Highlight',.6)); d.raw('shadow',22,22,lambda x,y:''); d.raw('symbol',6,6,lambda x,y:path(rr(x,y,6,6,(3,)*4),'Text')); d.hint('hint-size',16,16); write(root,'widgets/radiobutton',d)
    # --- small parts ---------------------------------------------------------
    d=Doc(); d.frame('normal',leaf(5,1),6,fill='Text',fo=.08,stroke='Text',so=.35,mid=6); d.frame('hover',leaf(5,1),6,fill='Text',fo=.22,stroke='Text',so=.6,mid=6); d.frame('active',leaf(5,1,True),6,fill='Highlight',fo=.5,stroke='Highlight',mid=6); d.tile(); write(root,'widgets/pager',d)
    d=Doc(); d.frame('plain',q,4,stroke='Frame'); d.margins('plain',6,6,6,6); d.frame('raised',leaf(12,2),13,fill='ButtonBackground',stroke='Frame'); d.margins('raised',7,7,7,7); d.frame('sunken',q,4,fill='Text',fo=.05,stroke='Frame'); d.margins('sunken',6,6,6,6); d.tile(); write(root,'widgets/frame',d)
    d=Doc(); d.frame('',leaf(8,2),9,fill='Text',fo=.06); d.margins('',4,4,4,4); d.tile(); write(root,'widgets/toolbar',d)
    d=Doc(); d.frame('header',(15,2,0,0),16,fill='Background',edge=('bottom',1,'Text',.14)); d.frame('footer',(0,0,15,2),16,fill='Background',edge=('top',1,'Text',.14)); d.margins('',6,6,6,6); d.stretch(); write(root,'widgets/plasmoidheading',d)
    d=Doc(); d.frame('',leaf(8,2,True),9,stroke='Highlight',sw=2,mask=True); d.margins('',2,2,2,2); d.hint('hint-compose-over-border',4,4); d.stretch(); write(root,'widgets/picker',d)
    d=Doc()
    for s in ('',"16-16-","22-22-","24-24-"):
        z=int(s[:2]) if s else 32; k=z*.34; d.raw(s+'normal',z,z,lambda x,y:path(rr(x,y,z,z,leaf(k,2)),'ButtonBackground')+path(ring(x,y,z,z,leaf(k,2),1),'Frame')); d.raw(s+'hover',z,z,lambda x,y:path(ring(x,y,z,z,leaf(k,2),1.5),'Highlight')); d.raw(s+'focus',z,z,lambda x,y:path(ring(x,y,z,z,leaf(k,2),2),'Highlight',.7)); d.raw(s+'pressed',z,z,lambda x,y:path(rr(x,y,z,z,leaf(k,2,True)),'Highlight',.4)+path(ring(x,y,z,z,leaf(k,2,True),1.5),'Highlight'))
    write(root,'widgets/actionbutton',d)
    def petals(x,y,z):
        s=''; a=z*.31
        for i in range(4):
            s+=f'<g transform="rotate({i*90} {n(x+z/2)} {n(y+z/2)})">'+path(rr(x+z/2-a-z*.05,y+z/2-a-z*.05,a,a,(a*.72,1,a*.72,1)),'Highlight',[1,.62,.34,.14][(4-i)%4])+'</g>'
        return s
    d=Doc()
    for s,z in (('',36),('16-16-',16),('22-22-',22)): d.raw(s+'busywidget',z,z,lambda x,y,z=z:petals(x,y,z))
    d.hint('hint-rotation-angle',4,4); write(root,'widgets/busywidget',d)
    d=Doc(); 
    for k,v in {'up':'M2.5,9L7,4.5L11.5,9','down':'M2.5,5L7,9.5L11.5,5','left':'M9,2.5L4.5,7L9,11.5','right':'M5,2.5L9.5,7L5,11.5'}.items():
        d.raw(k+'-arrow',14,14,lambda x,y,v=v:f'<path transform="translate({x},{n(y)})" d="{v}" class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
    write(root,'widgets/arrows',d)
    d=Doc(); d.raw('horizontal-line',1,1,lambda x,y:path(rr(x,y,1,1,(0,)*4),'Text',.2)); d.raw('vertical-line',1,1,lambda x,y:path(rr(x,y,1,1,(0,)*4),'Text',.2)); write(root,'widgets/line',d)
def shell(fid):
    p=dict(ALL[(fid,True)]); p['window'],p['view'],p['header'],p['window2']=p['view2'],p['window'],p['window'],p['window']; return p
def themes(out):
    base=f'{out}/plasma/desktoptheme/yaprak-turkuaz'
    for fid,(tr,en,*_) in FAMILY.items():
        r=f'{out}/plasma/desktoptheme/yaprak-{fid}'; build(r)
        open(f'{r}/colors','w').write(schemes.scheme(shell(fid),f'Yaprak {tr}',f'Yaprak {en}',shell=True))
        json.dump({'KPlugin':{'Authors':[{'Name':'Muse'}],'Description':f'Yaprak shell, {en}','Description[tr]':f'Yaprak kabuğu, {tr}','EnabledByDefault':True,'Id':f'yaprak-{fid}','License':'GPL-2.0-or-later','Name':f'Yaprak {en}','Name[tr]':f'Yaprak {tr}','Version':'1.0.0'},'X-Plasma-API':'5.0'},open(f'{r}/metadata.json','w'),ensure_ascii=False,indent=1)
        open(f'{r}/plasmarc','w').write('[ContrastEffect]\nenabled=false\n\n[BlurBehindEffect]\nenabled=false\n\n[AdaptiveTransparency]\nenabled=false\n')
