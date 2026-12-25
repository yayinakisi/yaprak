# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""Window decoration (Aurorae v2 SVG themes): one folder per palette, fixed colors."""
import os,re,shutil
from svg import *
from palette import *
PAD=34; TITLE=36; BL,BR_,BB=4,5,5; RT=20; RB=16
def merged(name,rad,frame_kw,layers,cells,line=None):
    """frame whose slices already contain the blurred shadow; cells=(l,t,r,b) beyond the padding"""
    l,t,r,b=cells; c=max(cells); mid=24
    sh=Doc(); sh.shadow('s',rad,PAD,PAD+c,layers,mid=mid,k=2); im={x.split('id="s-')[1].split('"')[0]:x for x in sh.b}
    d=Doc(); d.frame(name,rad,PAD+c,inset=PAD,mid=mid,**frame_kw); out=[]
    for x in d.b:
        k=re.search(r'<g id="[^"]*?([a-z]+)">',x).group(1); gx,gy=[float(v) for v in re.search(r'<rect x="([\d.]+)" y="([\d.]+)"',x).groups()]
        i=re.sub(r' x="[\d.]+" y="[\d.]+"',f' x="{n(gx)}" y="{n(gy)}"',im[k].replace(f'id="s-{k}" ',''),count=1); out.append(re.sub(r'(<g id="[^"]+">)',lambda m:m.group(1)+i,x,count=1))
    d.b=out; return d
def deco(p):
    dk=p['dark']; ln=mix(p['header'],p['ink'],.26 if dk else .40); lni=mix(p['header2'],p['ink'],.18 if dk else .28)
    a=[(10,30,.46 if dk else .30,0),(2,7,.34 if dk else .20,0)]; i=[(5,18,.32 if dk else .18,0),(1,4,.22 if dk else .12,0)]
    rad=(RT,3,RB,3); d=merged('decoration',rad,dict(fill=p['header'],stroke=ln),a,(TITLE,)*4)
    e=merged('decoration-inactive',rad,dict(fill=p['header2'],stroke=lni),i,(TITLE,)*4)
    off=d.y
    for x in e.b: d.add(re.sub(r'(?<=[ M])',lambda m:'',x) if False else f'<!-- -->'+shift(x,off))
    d.y+=e.y
    for nme,c in (('decoration-maximized',p['header']),('decoration-maximized-inactive',p['header2'])): d.raw(nme+'-center',24,24,lambda x,y:f'<path d="{rr(x,y,24,24,(0,)*4)}" fill="{c}"/>')
    return d
def shift(x,dy):
    """move absolute y coordinates of a slice"""
    x=re.sub(r'(<(?:rect|image)[^>]*? y=")([\d.]+)"',lambda m:m.group(1)+n(float(m.group(2))+dy)+'"',x)
    def p(m):
        s=m.group(1); s=re.sub(r'([ML])([-\d.]+),([-\d.]+)',lambda q:f'{q[1]}{q[2]},{n(float(q[3])+dy)}',s); s=re.sub(r'V([-\d.]+)',lambda q:'V'+n(float(q[1])+dy),s)
        return ' d="'+re.sub(r'(A[-\d.]+,[-\d.]+ 0 0 1 [-\d.]+),([-\d.]+)',lambda q:f'{q[1]},{n(float(q[2])+dy)}',s)+'"'
    return re.sub(r' d="([^"]*)"',p,x)
BW,BH=32,TITLE
def button(p,glyph,danger=False,menu=False):
    d=Doc(); ink,sub,dis=p['ink'],mix(p['sub'],p['header2'],.15),mix(p['header'],p['ink'],.3)
    def st(name,col,bg=None,flip=False,o=1):
        def body(x,y):
            s=''
            if bg:
                h=26; s=f'<path d="{rr(x+2,y+5,BW-4,h,leaf(10,2,flip))}" fill="{bg}"/>'
            return s+glyph(x+BW/2,y+BH/2,col)
        d.raw(name+'-center',BW,BH,body)
    hv=mix(p['header'],p['ink'],.13); pr=mix(p['header'],p['ink'],.22)
    if danger: w='#FFFFFF' if cr('#FFFFFF',p['neg'])>=cr('#111111',p['neg']) else '#140A0A'; st('hover',w,p['neg']); st('pressed',w,mix(p['neg'],p['ink'],.18),True); st('hover-inactive',w,p['neg']); st('pressed-inactive',w,mix(p['neg'],p['ink'],.18),True)
    else: st('hover',ink,hv); st('pressed',ink,pr,True); st('hover-inactive',ink,mix(p['header2'],p['ink'],.11)); st('pressed-inactive',ink,pr,True)
    st('active',ink); st('inactive',sub); st('deactivated',dis); st('deactivated-inactive',dis); return d
def menu(p):
    d=Doc(); W=44
    def st(name,bg,fg,op=0):
        def body(x,y):
            c=(x+22,y+18); a=7; k=leaf(7,1.5,op); 
            return f'<path d="{rr(x,y,W,BH,(RT,0,16,0))}" fill="{bg}"/><path d="{ring(c[0]-a,c[1]-a,2*a,2*a,k,2)}" fill="{fg}" fill-rule="evenodd"/>'
        d.raw(name+'-center',W,BH,body)
    ac,on=p['accent'],p['onaccent']; mu=mix(p['header2'],p['ink'],.12); ms=mix(p['sub'],p['header2'],.1)
    st('active',ac,on); st('hover',mix(ac,p['ink'],.14),on); st('pressed',mix(ac,p['ink'],.24),on,1); st('inactive',mu,ms); st('hover-inactive',mix(mu,p['ink'],.1),p['ink']); st('pressed-inactive',mix(mu,p['ink'],.2),p['ink'],1); return d
def line(d,w=1.7): return lambda x,y,c:f'<path transform="translate({n(x)},{n(y)})" d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def shape(rad,s=11,t=1.7): return lambda x,y,c:f'<path d="{ring(x-s/2,y-s/2,s,s,rad,t)}" fill="{c}" fill-rule="evenodd"/>'
def write(out):
    for (fid,dk),p in ALL.items():
        nm=f"yaprak-{fid}-{'gece' if dk else 'gunduz'}"; r=f'{out}/aurorae/themes/{nm}'; shutil.rmtree(r,ignore_errors=True); os.makedirs(r)
        W=lambda f,d:open(f'{r}/{f}.svg','w').write(d.svg())
        W('decoration',deco(p)); W('menu',menu(p))
        W('close',button(p,line('M-4.6,-4.6L4.6,4.6M4.6,-4.6L-4.6,4.6',1.8),danger=True)); W('minimize',button(p,line('M-5,3.5H5',1.8)))
        W('maximize',button(p,shape((5.5,1,5.5,1)))); W('restore',button(p,shape((1,5.5,1,5.5))))
        W('alldesktops',button(p,lambda x,y,c:shape((3,.8,3,.8),7,1.5)(x-2.5,y-2.5,c)+f'<path d="{rr(x-.5,y-.5,7,7,(.8,3,.8,3))}" fill="{c}"/>')); W('keepabove',button(p,line('M-4.5,2L0,-2.8L4.5,2'))); W('keepbelow',button(p,line('M-4.5,-2L0,2.8L4.5,-2')))
        W('shade',button(p,line('M-5,-4H5M-4,3.5L0,-.3L4,3.5'))); W('help',button(p,lambda x,y,c:line('M-3,-2.2C-3,-6.2 3.2,-6 3,-2.2C2.9,-.2 0,.1 0,2')(x,y,c)+f'<circle cx="{n(x)}" cy="{n(y+5)}" r="1.1" fill="{c}"/>'))
        W('appmenu',button(p,line('M-5,-4H5M-5,0H5M-5,4H5')))
        q=lambda c:'%d,%d,%d'%rgb(c)
        open(f'{r}/{nm}rc','w').write(f'''[General]
ActiveTextColor={q(p['ink'])}
InactiveTextColor={q(p['sub'])}
Animation=140
DecorationPosition=0
Shadow=true
TitleAlignment=Left
TitleVerticalAlignment=Center
UseTextShadow=false

[Layout]
BorderLeft={BL}
BorderRight={BR_}
BorderBottom={BB}
BorderTop=0
TitleEdgeTop=0
TitleEdgeBottom=0
TitleEdgeLeft=0
TitleEdgeRight=4
TitleEdgeTopMaximized=0
TitleEdgeBottomMaximized=0
TitleEdgeLeftMaximized=0
TitleEdgeRightMaximized=2
TitleBorderLeft=12
TitleBorderRight=8
TitleHeight={TITLE}
ButtonWidth={BW}
ButtonWidthMenu=44
ButtonHeight={BH}
ButtonSpacing=0
ButtonMarginTop=0
ExplicitButtonSpacer=8
PaddingLeft={PAD}
PaddingRight={PAD}
PaddingTop={PAD}
PaddingBottom={PAD}
''')
        en=f"Yaprak {p['en']} {'Night' if dk else 'Day'}"; tr=f"Yaprak {p['tr']} {'Gece' if dk else 'Gündüz'}"
        open(f'{r}/metadata.desktop','w').write(f'[Desktop Entry]\nName={en}\nName[tr]={tr}\nComment=Leaf-shaped window frames\nComment[tr]=Yaprak biçimli pencere çerçevesi\nX-KDE-PluginInfo-Author=Muse\nX-KDE-PluginInfo-License=GPL-2.0-or-later\nX-KDE-PluginInfo-Name={nm}\nX-KDE-PluginInfo-Version=1.0.0\n')
