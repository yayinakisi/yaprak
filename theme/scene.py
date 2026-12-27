# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""The leaves of the wallpaper: where they lie and which shade of the palette they have."""
from palette import *
def shades(p):
    a,v,w,hd,ink=p['accent'],p['view'],p['window'],p['header'],p['ink']
    if p['dark']:
        d=ALL[(p['id'],False)]['accent']; base=mix(v,a,.05); return dict(bg0=mix(v,'#000000',.25),bg1=mix(v,a,.10),leaves=[mix(v,a,.13),mix(v,a,.24),mix(v,d,.72) if p['id']!='grafit' else mix(v,a,.20),mix(d,a,.22) if p['id']!='grafit' else mix(v,a,.34),mix(v,a,.80)],sh=.62)
    return dict(bg0=mix(w,a,.16),bg1=mix(w,'#FFFFFF',.45),leaves=[mix(w,a,.26),mix(w,a,.10),a,mix(w,'#FFFFFF',.70),mix(a,ink,.30)],sh=.34)
# x,y,w,h,R,flip,shade,contours
SCENE=[(2050,-700,2500,1900,1050,False,0,1),(-420,900,2100,1900,980,True,1,1),(1240,520,1750,2100,900,False,2,1),(2360,900,1900,1700,860,True,3,1),(2790,330,760,760,400,False,4,0)]
def text(p):
    """the scene as plain lines for `yaprak-tiles --scene`: background, then each leaf with its finished colors"""
    s=shades(p); dk=p['dark']; out=[f"background {s['bg0']} {s['bg1']} {s['sh']} {2.4 if dk else 2.0}"]
    for x,y,w,h,R,flip,sd,cont in SCENE:
        col=s['leaves'][sd]; hi=mix(col,'#FFFFFF',.07 if dk else .12); lo=mix(col,'#000000',.16 if dk else .07)
        lc=mix(col,'#FFFFFF' if lum(col)<.35 else p['ink'],.13 if lum(col)<.35 else .09) if cont else '-'
        out.append(f"leaf {x} {y} {w} {h} {R} {int(flip)} {hi} {lo} {lc} {.10 if dk else .16}")
    return '\n'.join(out)+'\n'
