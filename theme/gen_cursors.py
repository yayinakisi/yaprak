# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""Cursor themes: ink (Yaprak) and paper (Yaprak Açık). 32px canvas, nominal size 24."""
import os,shutil,json,subprocess,math,sys
import cairosvg
from svg import rr,leaf,n
S=32
def arrow(x=0,y=0,k=1): return f'<path transform="translate({x},{y}) scale({k})" d="M5,4C5,4 5,15.4 5,21.4C5,23.4 7.3,24.3 8.7,22.8L12.4,18.8C13,18.2 13.7,17.9 14.5,17.9H20.2C22.3,17.9 23.2,15.4 21.6,14.1C17,10.4 5,4 5,4Z" />'
def T(p): return p
def st(d,w=2.6): return ('s',d,w)
def fl(d): return ('f',d)
def dd(a,b):  # double arrow along x, centred
    return [st('M7,16H25',2.8),st('M11,11L6,16L11,21',2.8),st('M21,11L26,16L21,21',2.8)]
def draw(parts,ink,pap,rot=0):
    under='';over=''
    for p in parts:
        if p[0]=='s': under+=f'<path d="{p[1]}" fill="none" stroke="{pap}" stroke-width="{n(p[2]+2.8)}" stroke-linecap="round" stroke-linejoin="round"/>'; over+=f'<path d="{p[1]}" fill="none" stroke="{ink}" stroke-width="{p[2]}" stroke-linecap="round" stroke-linejoin="round"/>'
        elif p[0]=='f': under+=f'<path d="{p[1]}" fill="{pap}" stroke="{pap}" stroke-width="2.8" stroke-linejoin="round"/>'; over+=f'<path d="{p[1]}" fill="{ink}"/>'
        elif p[0]=='F': under+=f'<path d="{p[1]}" fill="{pap}" stroke="{pap}" stroke-width="2.8" stroke-linejoin="round"/>'; over+=f'<path d="{p[1]}" fill="{p[2]}"/>'
        elif p[0]=='a': under+=f'<g fill="{pap}" stroke="{pap}" stroke-width="3" stroke-linejoin="round">{arrow()}</g>'; over+=f'<g fill="{ink}">{arrow()}</g>'
        elif p[0]=='p': under+=f'<path d="{p[1]}" fill="{pap}"/>'; over+=f'<path d="{p[1]}" fill="{p[2]}"/>'
    g=f'<g filter="url(#d)">{under}</g>{over}'
    if rot: g=f'<g transform="rotate({rot} 16 16)">{g}</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}">{g.replace(chr(32)+"filter=\"url(#d)\"","")}</svg>'
hand='M11.4,17.8V7.4A2.1,2.1 0 0 1 15.6,7.4V13.4L21.8,14.6A3.4,3.4 0 0 1 24.4,18.2L23.4,24A4,4 0 0 1 19.4,27H14.4A5,5 0 0 1 10.4,25L6.2,18.8C5,16.8 7.6,15 9,16.4Z'
grab='M9,15.4V11A1.7,1.7 0 0 1 12.4,10.6V8.6A1.7,1.7 0 0 1 15.8,8.4V8A1.7,1.7 0 0 1 19.2,8.4V9.6A1.7,1.7 0 0 1 22.6,10V19C22.6,24 20,26.6 16,26.6C12.4,26.6 10.6,25 9,22.4L6.6,18.4C5.6,16.6 7.8,14.8 9,16.2Z'
fist='M9,15.6A2,2 0 0 1 12.4,13.4A2,2 0 0 1 15.8,12.9A2,2 0 0 1 19.2,12.9A2,2 0 0 1 22.6,13.6V19.4C22.6,24 20,26.6 16,26.6C11.4,26.6 8.6,24 8.4,20.4V17.4Z'
nogo=[('s','M16,7A9,9 0 1 1 15.99,7Z',3),('s','M9.7,9.7L22.3,22.3',3)]
badge=lambda g,c:[('p',rr(17,18,12.6,12.6,leaf(5.6,1.4)),c)]+[('p',d,'#FFFFFF') for d in g]
plus=['M22.5,20.8H24.1V23.5H26.8V25.1H24.1V27.8H22.5V25.1H19.8V23.5H22.5Z']
def petals(i,N,cx,cy,z,ink,pap):
    """four leaves; the bright one travels"""
    out='';a=z*.42
    for k in range(4):
        ph=((k/4-i/N)%1); o=.22+.78*max(0,1-ph*1.35)
        d=rr(cx+z*.05,cy-z*.05-a,a,a,(a*.72,.6,a*.72,.6)); out+=f'<g transform="rotate({k*90} {cx} {cy})"><path d="{d}" fill="{pap}" stroke="{pap}" stroke-width="2.6" stroke-linejoin="round"/></g>'
    for k in range(4):
        ph=((k/4-i/N)%1); o=.22+.78*max(0,1-ph*1.35); d=rr(cx+z*.05,cy-z*.05-a,a,a,(a*.72,.6,a*.72,.6)); out+=f'<g transform="rotate({k*90} {cx} {cy})"><path d="{d}" fill="{ink}" fill-opacity="{o:.2f}"/></g>'
    return out
def table(ink,pap,acc,neg):
    A=('a',); t={}
    def add(nm,parts,hx,hy,rot=0): t[nm]=([draw(parts,ink,pap,rot)],hx,hy)
    add('default',[A],5,4); 
    for q in ('right_ptr',): t[q]=([f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32"><g transform="matrix(-1,0,0,1,32,0)">{draw([A],ink,pap)[draw([A],ink,pap).index(">")+1:-6]}</g></svg>'],27,4)
    add('pointer',[fl(hand)],13,6); add('openhand',[fl(grab)],16,16); add('dnd-move',[fl(fist)],16,18)
    I=[st('M16,8V24',2.2),st('M12.4,6.4C14.4,6.4 16,7 16,8.6C16,7 17.6,6.4 19.6,6.4',2.2),st('M12.4,25.6C14.4,25.6 16,25 16,23.4C16,25 17.6,25.6 19.6,25.6',2.2)]
    add('text',I,16,16); add('vertical-text',I,16,16,90); add('crosshair',[st('M16,5V12.4',2.2),st('M16,19.6V27',2.2),st('M5,16H12.4',2.2),st('M19.6,16H27',2.2)],16,16); add('cell',[st('M16,8V24',3.6),st('M8,16H24',3.6)],16,16)
    mv=[st('M16,6V26',2.6),st('M6,16H26',2.6),st('M12.6,8.8L16,5.4L19.4,8.8',2.6),st('M12.6,23.2L16,26.6L19.4,23.2',2.6),st('M8.8,12.6L5.4,16L8.8,19.4',2.6),st('M23.2,12.6L26.6,16L23.2,19.4',2.6)]
    add('all-scroll',mv,16,16); add('fleur',mv,16,16)
    h=dd(0,0); add('size_hor',h,16,16); add('size_ver',h,16,16,90); add('size_fdiag',h,16,16,45); add('size_bdiag',h,16,16,-45)
    cr=[st('M16,7V25',2.4),st('M9.4,11.6L5,16L9.4,20.4',2.6),st('M22.6,11.6L27,16L22.6,20.4',2.6),st('M5.4,16H11',2.6),st('M21,16H26.6',2.6)]; add('col-resize',cr,16,16); add('row-resize',cr,16,16,90)
    sd=[st('M25,7V25',2.6),st('M6,16H19.4',2.6),st('M14.4,11L19.6,16L14.4,21',2.6)]; add('right_side',sd,25,16); add('left_side',sd,7,16,180); add('bottom_side',sd,16,25,90); add('top_side',sd,16,7,-90)
    cn=[st('M24,11V24H11',2.6),st('M7,7L18,18',2.6),st('M18.4,11.4V18.4H11.4',2.6)]; add('bottom_right_corner',cn,24,24); add('bottom_left_corner',cn,8,24,90); add('top_left_corner',cn,8,8,180); add('top_right_corner',cn,24,8,270)
    add('not-allowed',[('s',p[1],p[2]) for p in nogo],16,16); t['not-allowed']=([draw([('s',p[1],p[2]) for p in nogo],neg,pap)],16,16)
    add('copy',[A]+badge(plus,acc),5,4); add('alias',[A]+badge(['M20.6,27.6V25.4C20.6,23 22,21.8 24,21.8V20L27.6,22.8L24,25.6V23.8C22.8,23.8 22.4,24.4 22.4,25.4V27.6Z'],acc),5,4); add('no-drop',[A]+badge([rr(19.8,23.4,7,1.9,(.6,)*4)],neg),5,4); add('dnd-no-drop',[A]+badge([rr(19.8,23.4,7,1.9,(.6,)*4)],neg),5,4)
    add('context-menu',[A]+badge([rr(20,21.4,6.6,1.4,(.4,)*4),rr(20,23.7,6.6,1.4,(.4,)*4),rr(20,26,6.6,1.4,(.4,)*4)],ink if ink!='#FFFFFF' else acc),5,4)
    add('help',[A]+badge(['M20.8,22.8C20.8,19.4 26,19.5 25.8,22.9C25.7,24.6 24.1,24.7 24.1,26H22.5C22.5,23.9 24.2,23.9 24.2,22.8C24.2,21.6 22.4,21.6 22.4,22.8Z','M22.4,26.8H24.2V28.5H22.4Z'],acc),5,4)
    mg=[('s','M14,6.4A7.6,7.6 0 1 1 13.99,6.4Z',2.6),st('M19.6,19.6L26,26',3.4)]; add('zoom-in',mg+[st('M14,10.8V17.2',2),st('M10.8,14H17.2',2)],14,14); add('zoom-out',mg+[st('M10.8,14H17.2',2)],14,14)
    add('pencil',[fl('M5,27L6.8,20.6L20,7.4L24.6,12L11.4,25.2Z')],5,27); add('draft',[fl('M5,27L6.8,20.6L20,7.4L24.6,12L11.4,25.2Z')],5,27); add('color-picker',[fl('M5,27L6,22.6L15.4,13.2L18.8,16.6L9.4,26Z'),st('M14.4,11.6L20.4,17.6',2.6),fl('M17.4,12.6L21,7.6A3.2,3.2 0 0 1 25.4,12L19.4,16Z')],5,27)
    for nm,r,hx,hy in (('up-arrow',0,16,5),('right-arrow',90,27,16),('down-arrow',180,16,27),('left-arrow',270,5,16)): add(nm,[st('M16,8V26',3),st('M9.6,12.4L16,6L22.4,12.4',3)],hx,hy,r)
    t['center_ptr']=t['up-arrow']; add('x-cursor',[st('M8,8L24,24',3.2),st('M24,8L8,24',3.2)],16,16); t['pirate']=t['x-cursor']; add('wayland-cursor',[A],5,4)
    N=16; w=lambda b:f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">{b}</svg>'
    t['wait']=([w(petals(i,N,16,16,24,ink,pap)) for i in range(N)],16,16); inner=lambda s:s[s.index('>')+1:-6]
    t['progress']=([w(petals(i,N,23.4,8.8,13,ink,pap)+f'<g>{inner(draw([A],ink,pap))}</g>') for i in range(N)],5,4)
    return t
def write(out,gen):
    link=[l.split() for l in open('names/cursor-links.txt') if l.strip()]; lk=dict(link)|{'circle':'not-allowed','closedhand':'dnd-move'}
    def end(b):
        for _ in range(6):
            if b in lk and b not in ('default',): b=lk[b]
        return b
    link=[(a,end(b)) for a,b in link]+[(a,b) for a,b in (('circle','not-allowed'),('closedhand','dnd-move')) if a not in dict(link)]
    for nm,tr,en,ink,pap in (('Yaprak','Yaprak','Yaprak','#10171B','#FFFFFF'),('Yaprak-Acik','Yaprak Açık','Yaprak Light','#FFFFFF','#10171B')):
        r=f'{out}/icons/{nm}'; shutil.rmtree(r,ignore_errors=True); os.makedirs(f'{r}/cursors'); os.makedirs(f'{r}/cursors_scalable'); t=table(ink,pap,'#0A7F79','#C62838'); tmp=f'{gen}/{nm}'; shutil.rmtree(tmp,ignore_errors=True); os.makedirs(tmp); mk=''
        for c,(fr,hx,hy) in t.items():
            os.makedirs(f'{r}/cursors_scalable/{c}'); meta=[]; cfg=''
            for i,s in enumerate(fr):
                fn=f'{c}.svg' if len(fr)==1 else f'{c}-{i+1:02}.svg'; open(f'{r}/cursors_scalable/{c}/{fn}','w').write(s); m=dict(filename=fn,hotspot_x=hx,hotspot_y=hy,nominal_size=24)
                if len(fr)>1: m['delay']=55
                meta.append(m)
                for z in (24,30,36,48,60,72,96):
                    px=round(z*32/24); f=f'{c}-{i}-{z}.png'; cairosvg.svg2png(bytestring=s.encode(),write_to=f'{tmp}/{f}',output_width=px,output_height=px); cfg+=f'{z} {round(hx*px/32)} {round(hy*px/32)} {f}'+(' 55' if len(fr)>1 else '')+'\n'
            json.dump(meta,open(f'{r}/cursors_scalable/{c}/metadata.json','w'),indent=1); open(f'{tmp}/{c}.cfg','w').write(cfg)
        for a,b in link:
            if b in t and a not in t:
                os.symlink(b,f'{r}/cursors_scalable/{a}')
        open(f'{tmp}/links','w').write('\n'.join(f'{a} {b}' for a,b in link if b in t and a not in t)+'\n'); miss=[(a,b) for a,b in link if b not in t]
        open(f'{r}/index.theme','w').write(f'[Icon Theme]\nName={en}\nName[tr]={tr}\nComment=Leaf-shaped pointers\nComment[tr]=Yaprak biçimli imleçler\nInherits=breeze_cursors\n')
        if not shutil.which('xcursorgen'): sys.exit('xcursorgen is missing (Fedora: sudo dnf install xcursorgen)')
        for c in t: subprocess.run(['xcursorgen',f'{c}.cfg',f'{r}/cursors/{c}'],cwd=tmp,check=True)
        for a,b in link:
            if b in t and a not in t: os.symlink(b,f'{r}/cursors/{a}')
        print(nm,len(t),'shapes, unresolved links:',miss)
if __name__=='__main__': write(os.path.abspath('../dist/share'),os.path.abspath('../cursors-tmp'))
