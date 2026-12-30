# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""Yaprak palettes. Every color in the theme comes from here."""
import math, json
def _lin2s(c): return 12.92*c if c<=.0031308 else 1.055*c**(1/2.4)-.055
def _s2lin(c): return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def _ok(L,C,h):
    a=C*math.cos(math.radians(h)); b=C*math.sin(math.radians(h))
    l=(L+.3963377774*a+.2158037573*b)**3; m=(L-.1055613458*a-.0638541728*b)**3; s=(L-.0894841775*a-1.2914855480*b)**3
    return (4.0767416621*l-3.3077115913*m+.2309699292*s,-1.2684380046*l+2.6097574011*m-.3413193965*s,-.0041960863*l-.7034186147*m+1.7076147010*s)
def ok(L,C,h):
    while C>0:
        r=_ok(L,C,h)
        if all(-.0005<=x<=1.0005 for x in r): break
        C-=.003
    r=_ok(L,max(C,0),h); return '#%02X%02X%02X'%tuple(round(255*_lin2s(min(1,max(0,x)))) for x in r)
def rgb(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def csv(h): return '%d,%d,%d'%rgb(h)
def lum(h):
    r,g,b=[_s2lin(x/255) for x in rgb(h)]; return .2126*r+.7152*g+.0722*b
def cr(a,b):
    a,b=sorted((lum(a),lum(b)),reverse=True); return (a+.05)/(b+.05)
def mix(a,b,t): return '#%02X%02X%02X'%tuple(round(x+(y-x)*t) for x,y in zip(rgb(a),rgb(b)))
def push(L,C,h,bgs,target,step):
    """move lightness until contrast against every bg reaches target"""
    for _ in range(80):
        c=ok(L,C,h)
        if min(cr(c,b) for b in bgs)>=target: return c
        L+=step
        if not 0<L<1: break
    return ok(min(1,max(0,L)),C,h)

# id: (Turkish name, English name, neutral hue, neutral chroma x, (light accent L C h), (dark accent L C h), negative hue)
FAMILY={
 'turkuaz':('Turkuaz','Turquoise',205,1.0,(.54,.10,190),(.79,.12,187),25),
 'mercan': ('Mercan','Coral',285,.45,(.635,.195,30),(.73,.17,28),5),
 'visne':  ('Vişne','Cherry',350,.95,(.45,.18,3),(.74,.17,4),30),
 'yosun':  ('Yosun','Moss',145,.95,(.50,.13,146),(.80,.15,144),25),
 'kobalt': ('Kobalt','Cobalt',265,.85,(.48,.21,264),(.75,.13,264),20),
 'menekse':('Menekşe','Violet',300,.85,(.50,.19,300),(.77,.14,303),20),
 'kiremit':('Kiremit','Brick',40,.65,(.52,.13,38),(.75,.12,42),15),
 'buz':    ('Buz','Ice',235,.75,(.54,.11,232),(.84,.08,225),25),
 'gul':    ('Gül','Rose',355,.7,(.57,.14,355),(.83,.09,354),28),
 'grafit': ('Grafit','Graphite',260,.12,(.28,.01,260),(.93,.004,260),25),
}
def seltone(p,lch):
    """Selected files. Apps write on it in `onaccent` but leave line icons in `ink`, so it must carry both."""
    best=None
    for i in range(20,96):
        c=ok(i/100,min(lch[1]*(1.32 if p['dark'] else 1.08),.19) if lch[1]>.03 else lch[1],lch[2]); t,g=cr(p['onaccent'],c),cr(p['ink'],c)
        if t>=4.6 and cr(c,p['view'])>=1.7 and (best is None or min(g,3.6)>best[0]+.02 or (abs(min(g,3.6)-best[0])<=.02 and cr(c,p['accent'])>best[2])): best=(min(g,3.6),c,cr(c,p['accent']))
    return best[1]
def make(fid,dark,*,accent=None):
    tr,en,H,k,la,da,nh=FAMILY[fid]; n=lambda L,C:ok(L,C*k,H); p={'id':fid,'tr':tr,'en':en,'dark':dark}
    if dark:
        p.update(window=n(.238,.020),window2=n(.262,.022),view=n(.192,.016),view2=n(.212,.018),header=n(.275,.024),header2=n(.258,.021),
                 button=n(.318,.028),button2=n(.36,.032),line=n(.43,.034),ink=n(.945,.010))
        bgs=[p['window'],p['view'],p['header'],p['button']]; s=+.01
        p['sub']=push(.70,.026*k,H,bgs,4.6,s)
        p['accent']=accent.upper() if accent else push(*da,[p['view'],p['window'],p['header']],5.2,s)
        p['neg']=push(.72,.17,nh,bgs,4.6,s);p['neu']=push(.77,.13,58,bgs,4.6,s);p['pos']=push(.77,.14,152,bgs,4.6,s);p['link']=push(.76,.11,250,bgs,4.6,s);p['visited']=push(.76,.11,310,bgs,4.6,s)
        p['negbg']=mix(p['view'],p['neg'],.22);p['neubg']=mix(p['view'],p['neu'],.22);p['posbg']=mix(p['view'],p['pos'],.20)
    else:
        p.update(window=n(.945,.011),window2=n(.925,.014),view=n(.989,.004),view2=n(.970,.007),header=n(.905,.018),header2=n(.930,.013),
                 button=n(.977,.006),button2=n(.948,.012),line=n(.755,.028),ink=n(.235,.034))
        bgs=[p['window'],p['view'],p['header'],p['button']]; s=-.01
        p['sub']=push(.50,.034*k,H,bgs,4.6,s)
        p['accent']=accent.upper() if accent else push(*la,[p['view'],p['window']],3.0 if fid=='mercan' else 4.6,s)
        p['neg']=push(.52,.20,nh,bgs,4.6,s);p['neu']=push(.54,.14,52,bgs,4.6,s);p['pos']=push(.50,.13,152,bgs,4.6,s);p['link']=push(.50,.17,258,bgs,4.6,s);p['visited']=push(.48,.17,310,bgs,4.6,s)
        p['negbg']=mix(p['view'],p['neg'],.16);p['neubg']=mix(p['view'],p['neu'],.18);p['posbg']=mix(p['view'],p['pos'],.16)
    # For arbitrary RGB fills, pure black or white always gives at least 4.5:1.
    white,dk=('#FFFFFF','#000000') if accent else (ok(.995,.002,H),ok(.17,.03*k,H))
    p['onaccent']=white if cr(white,p['accent'])>=cr(dk,p['accent']) else dk
    # Colored text sits on the app surfaces, not on the accent fill.
    readable = min(cr(p['accent'],bg) for bg in bgs) if accent else cr(p['accent'],p['window'])
    p['acctext']=p['accent'] if readable>=4.5 else push(*(da if dark else la),bgs,4.6,s)
    p['accent2']=mix(p['accent'],p['view'],.28)
    p['selfile']=seltone(p,da if dark else la)
    return p
ALL={(f,d):make(f,d) for f in FAMILY for d in (False,True)}
if __name__=='__main__':
    bad=0
    for (f,d),p in ALL.items():
        t={'ink/view':cr(p['ink'],p['view']),'ink/header':cr(p['ink'],p['header']),'sub/window':cr(p['sub'],p['window']),'onacc/acc':cr(p['onaccent'],p['accent']),'acct/view':cr(p['acctext'],p['view']),'acct/win':cr(p['acctext'],p['window']),'neg/btn':cr(p['neg'],p['button'])}
        low={k:round(v,2) for k,v in t.items() if v<4.5}; bad+=len(low)
        print(f"{f:8} {'gece  ' if d else 'gündüz'} acc {p['accent']} on {p['onaccent']} win {p['window']} view {p['view']} | min {min(t.values()):.2f} {low or ''}")
    print('4.5 altında kalan:',bad)
