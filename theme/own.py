# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""Draws an eleventh color family from any color. Runs on the user's computer and needs nothing but Python itself.

    python3 own.py "#3A7BD5" DATA_DIR STATE_DIR ID TOOL

DATA_DIR is ~/.local/share with Yaprak installed, ID is ozel or ozelb, TOOL draws the wallpapers (- for none). Prints
nothing if all went well. Every new file is listed in STATE_DIR/ozel-dosyalar so that `yaprak remove` finds it."""
import json, math, os, shutil, subprocess, sys
sys.dont_write_bytecode=True; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import palette
def lch(h):
    r,g,b=[palette._s2lin(x/255) for x in palette.rgb(h)]
    l=(.4122214708*r+.5363325363*g+.0514459929*b)**(1/3); m=(.2119034982*r+.6806995451*g+.1073969566*b)**(1/3); s=(.0883024619*r+.2817188376*g+.6299787005*b)**(1/3)
    L=.2104542553*l+.7936177850*m-.0040720468*s; a=1.9779984951*l-2.4285922050*m+.4505937099*s; b=.0259040371*l+.7827717662*m-.8086757660*s
    return L,math.hypot(a,b),math.degrees(math.atan2(b,a))%360
def family(color):
    """Derive the surface tints and readable text tones. The accent itself stays in sRGB."""
    L,C,H=lch(color)
    if C<.02: return ('Kendi Rengin','Your Color',H if C>.004 else 260,.12,(.28,min(C,.01),H),(.93,min(C,.006),H),25)
    c=min(C,.24); k=.40+.45*min(1,c/.15)
    red=min(abs(H-25),360-abs(H-25))
    neg=25 if red>28 else (2 if H>=25 else 48)     # an error must not look like the accent
    return ('Kendi Rengin','Your Color',H,k,(min(max(L,.46),.62),max(.05,c),H),(min(max(L,.74),.85),max(.05,min(c,.18)),H),neg)
def wallpapers(out,ID,tool,scene):
    names={False:('gunduz','Day','Gündüz'),True:('gece','Night','Gece')}; tr,en=palette.FAMILY[ID][:2]
    meta=lambda d,i,a,b: json.dump({'KPlugin':{'Authors':[{'Name':'Muse'}],'Id':i,'License':'CC-BY-SA-4.0','Name':f'Yaprak {en} {a}','Name[tr]':f'Yaprak {tr} {b}'}},open(f'{d}/metadata.json','w'),ensure_ascii=False,indent=1)
    pair=f'{out}/wallpapers/Yaprak-{ID}'
    for dark,(m,a,b) in names.items():
        r=f'{out}/wallpapers/Yaprak-{ID}-{m}'; i=f'{r}/contents/images/3840x2160.jpg'; os.makedirs(os.path.dirname(i)); f=f'{out}/sahne'; open(f,'w').write(scene.text(palette.ALL[(ID,dark)]))
        ok=not subprocess.run([tool,'--scene',f,i]).returncode and not subprocess.run([tool,'--scene',f,f'{r}/contents/screenshot.jpg','800','450']).returncode; os.remove(f)
        if not ok: shutil.rmtree(f'{out}/wallpapers'); return False
        meta(r,f'Yaprak-{ID}-{m}',a,b); d=f"{pair}/contents/{'images_dark' if dark else 'images'}"; os.makedirs(d); os.link(i,f'{d}/3840x2160.jpg')
        if not dark: os.link(f'{r}/contents/screenshot.jpg',f'{pair}/contents/screenshot.jpg')
    meta(pair,f'Yaprak-{ID}','(Day and Night)','(Gündüz ve Gece)'); return True
def main(color,data,state,ID,tool):
    palette.FAMILY.clear(); palette.FAMILY[ID]=family(color); palette.ALL.clear()
    for d in (False,True): palette.ALL[(ID,d)]=palette.make(ID,d,accent=color)
    import schemes, gen_deco, gen_lnf, gen_editor, scene
    tmp=os.path.join(state,'ozel-yeni'); shutil.rmtree(tmp,ignore_errors=True); os.makedirs(tmp)
    schemes.write(tmp,shared=False); gen_deco.write(tmp); gen_lnf.write(tmp,shared=False)
    # the panel theme takes its colors from one file; the drawings are the same for every family
    base,mine=f'{data}/plasma/desktoptheme/yaprak-turkuaz',f'{tmp}/plasma/desktoptheme/yaprak-{ID}'
    shutil.copytree(base,mine); tr,en=palette.FAMILY[ID][:2]
    open(f'{mine}/colors','w').write(schemes.scheme(schemes.shell(ID),f'Yaprak {tr}',f'Yaprak {en}',shell=True))
    m=json.load(open(f'{mine}/metadata.json')); m['KPlugin'].update({'Id':f'yaprak-{ID}','Name':f'Yaprak {en}','Name[tr]':f'Yaprak {tr}',
        'Description':f'Yaprak shell, {en}', 'Description[tr]':f'Yaprak kabuğu, {tr}'}); json.dump(m,open(f'{mine}/metadata.json','w'),ensure_ascii=False,indent=1)
    gen_editor.write(tmp,own=True)
    walls=tool!='-' and wallpapers(tmp,ID,tool,scene)
    if not walls:   # the desktop keeps its picture
        for d in ('gece','gunduz'):
            for f in ('defaults','defaults.asil'):
                f=f'{tmp}/plasma/look-and-feel/org.yaprak.{ID}.{d}/contents/{f}'; t=open(f).read(); a=t.index('[Wallpaper]'); b=t.index('[',a+1); open(f,'w').write(t[:a]+t[b:])
    os.makedirs(f'{tmp}/yaprak',exist_ok=True)
    keys=dict(vurgu='accent',ustu='onaccent',zemin='view',pencere='window',baslik='header',yazi='ink',cizgi='line')
    pick=lambda p:{k:p[v] for k,v in keys.items()}
    json.dump({'id':ID,'ad':en,'renk':color.upper(),'gunduz':pick(palette.ALL[(ID,False)]),'gece':pick(palette.ALL[(ID,True)])},open(f'{tmp}/yaprak/ozel.json','w'))
    names=[]
    for r,_,fs in os.walk(tmp):
        for f in fs:
            n=os.path.relpath(os.path.join(r,f),tmp); names.append(n); t=os.path.join(data,n); os.makedirs(os.path.dirname(t),exist_ok=True); os.replace(os.path.join(r,f),t)
    shutil.rmtree(tmp); open(f'{state}/ozel-dosyalar','w').write('\n'.join(sorted(names))+'\n')
if __name__=='__main__':
    if len(sys.argv)!=6 or sys.argv[4] not in ('ozel','ozelb') or len(sys.argv[1])!=7 or sys.argv[1][0]!='#': sys.exit(__doc__)
    int(sys.argv[1][1:],16); main(*sys.argv[1:])
