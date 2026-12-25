# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""Wallpapers: overlapping matte leaves with contour lines; one of them has turned."""
import os,sys,json,math,shutil
import cairocffi as C, numpy as np, cv2
from palette import *
W,H=3840,2160
def leafpath(c,x,y,w,h,R,r,flip=False):
    a=(r,R,r,R) if flip else (R,r,R,r)
    c.new_path(); c.arc(x+a[0],y+a[0],a[0],math.pi,1.5*math.pi); c.arc(x+w-a[1],y+a[1],a[1],1.5*math.pi,2*math.pi); c.arc(x+w-a[2],y+h-a[2],a[2],0,.5*math.pi); c.arc(x+a[3],y+h-a[3],a[3],.5*math.pi,math.pi); c.close_path()
def F(h): return tuple(v/255 for v in rgb(h))
def surf(): return C.ImageSurface(C.FORMAT_ARGB32,W,H)
def arr(s): return np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4)
def shades(p):
    a,v,w,hd,ink=p['accent'],p['view'],p['window'],p['header'],p['ink']
    if p['dark']:
        d=ALL[(p['id'],False)]['accent']; base=mix(v,a,.05); return dict(bg0=mix(v,'#000000',.25),bg1=mix(v,a,.10),leaves=[mix(v,a,.13),mix(v,a,.24),mix(v,d,.72) if p['id']!='grafit' else mix(v,a,.20),mix(d,a,.22) if p['id']!='grafit' else mix(v,a,.34),mix(v,a,.80)],sh=.62)
    return dict(bg0=mix(w,a,.16),bg1=mix(w,'#FFFFFF',.45),leaves=[mix(w,a,.26),mix(w,a,.10),a,mix(w,'#FFFFFF',.70),mix(a,ink,.30)],sh=.34)
# x,y,w,h,R,flip,shade,contours
SCENE=[(2050,-700,2500,1900,1050,False,0,1),(-420,900,2100,1900,980,True,1,1),(1240,520,1750,2100,900,False,2,1),(2360,900,1900,1700,860,True,3,1),(2790,330,760,760,400,False,4,0)]
def draw(p,out):
    s=shades(p); dk=p['dark']
    # background: slow diagonal gradient in float, then dithered by grain
    yy,xx=np.mgrid[0:H:8,0:W:8].astype(np.float32); t=np.clip((xx/W*.72+(1-yy/H)*.42),0,1)[...,None]
    bg=np.array(rgb(s['bg0'])[::-1],np.float32)*(1-t)+np.array(rgb(s['bg1'])[::-1],np.float32)*t
    img=cv2.resize(bg,(W,H),interpolation=cv2.INTER_CUBIC); rng=np.random.default_rng(7)
    g=rng.normal(0,1,(H//2,W//2)).astype(np.float32); grain=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)*.9+rng.normal(0,1,(H,W)).astype(np.float32)*.7
    img=np.clip(img+grain[...,None]*.8,0,255).astype(np.uint8)
    for x,y,w,h,R,flip,sd,cont in SCENE:
        col=s['leaves'][sd]
        # soft shadow at quarter size: wide + tight
        for dx,dy,bl,al in ((0,70,120,.55),(0,16,22,.40)):
            q=C.ImageSurface(C.FORMAT_A8,W//4,H//4); c=C.Context(q); c.scale(.25,.25); leafpath(c,x+dx,y+dy,w,h,R,26,flip); c.set_source_rgba(0,0,0,1); c.fill(); st=q.get_stride()
            m=np.frombuffer(q.get_data(),np.uint8).reshape(H//4,st)[:,:W//4]; m=cv2.GaussianBlur(m,(0,0),bl/4); m=cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR)
            lut=np.clip(255-np.arange(256)*al*s['sh'],0,255).astype(np.uint8); k=cv2.LUT(m,lut); img=cv2.multiply(img,cv2.merge([k]*3),scale=1/255)
        q=surf(); c=C.Context(q); c.set_antialias(C.ANTIALIAS_BEST); leafpath(c,x,y,w,h,R,26,flip)
        gr=C.LinearGradient(x,y,x+w*.55,y+h); hi=mix(col,'#FFFFFF',.07 if dk else .12); lo=mix(col,'#000000',.16 if dk else .07)
        gr.add_color_stop_rgb(0,*F(hi)); gr.add_color_stop_rgb(1,*F(lo)); c.set_source(gr); c.fill_preserve(); c.clip()
        if cont:   # contour lines follow the leaf inwards
            lc=mix(col,'#FFFFFF' if lum(col)<.35 else p['ink'],.13 if lum(col)<.35 else .09); c.set_source_rgb(*F(lc)); c.set_line_width(2.2); i=46
            while i*2<min(w,h)-60: leafpath(c,x+i,y+i,w-2*i,h-2*i,max(R-i,20),max(26-i*.2,8),flip); c.stroke(); i+=46
        leafpath(c,x,y,w,h,R,26,flip); c.set_line_width(3); c.set_source_rgba(1,1,1,.16 if not dk else .10); c.stroke()
        a=arr(q); al=a[...,3:4]; ink=cv2.multiply(img,cv2.merge([255-a[...,3]]*3),scale=1/255); lay=a[...,:3]
        n=np.clip(grain*(2.4 if dk else 2.0),-12,12); lay=np.clip(lay.astype(np.float32)+n[...,None]*(al/255),0,255).astype(np.uint8); img=cv2.add(ink,lay)
    os.makedirs(os.path.dirname(out),exist_ok=True); cv2.imwrite(out,img,[cv2.IMWRITE_JPEG_QUALITY,91,cv2.IMWRITE_JPEG_CHROMA_QUALITY,95]); return img
def write(out,only=None):
    for (fid,dk),p in ALL.items():
        if only and fid not in only: continue
        nm=f"Yaprak-{fid}-{'gece' if dk else 'gunduz'}"; r=f'{out}/wallpapers/{nm}'; shutil.rmtree(r,ignore_errors=True)
        a=draw(p,f'{r}/contents/images/{W}x{H}.jpg'); cv2.imwrite(f'{r}/contents/screenshot.jpg',cv2.resize(a,(800,450),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,88])
        json.dump({'KPlugin':{'Authors':[{'Name':'Muse'}],'Id':nm,'License':'CC-BY-SA-4.0','Name':f"Yaprak {p['en']} {'Night' if dk else 'Day'}",'Name[tr]':f"Yaprak {p['tr']} {'Gece' if dk else 'Gündüz'}"}},open(f'{r}/metadata.json','w'),ensure_ascii=False,indent=1)
    link(out)
def link(out):
    # the pair that follows sunset: hard links to the same two pictures, so it takes no extra space
    for fid in {f for f,_ in ALL}:
        r=f'{out}/wallpapers/Yaprak-{fid}'; shutil.rmtree(r,ignore_errors=True); p=ALL[(fid,False)]
        for sub,m in (('images','gunduz'),('images_dark','gece')):
            os.makedirs(f'{r}/contents/{sub}'); s=f'{out}/wallpapers/Yaprak-{fid}-{m}/contents/images'
            for f in os.listdir(s): os.link(f'{s}/{f}',f'{r}/contents/{sub}/{f}')
        os.link(f'{out}/wallpapers/Yaprak-{fid}-gunduz/contents/screenshot.jpg',f'{r}/contents/screenshot.jpg')
        json.dump({'KPlugin':{'Authors':[{'Name':'Muse'}],'Id':f'Yaprak-{fid}','License':'CC-BY-SA-4.0','Name':f"Yaprak {p['en']} (Day and Night)",'Name[tr]':f"Yaprak {p['tr']} (Gündüz ve Gece)"}},open(f'{r}/metadata.json','w'),ensure_ascii=False,indent=1)
if __name__=='__main__': write(os.path.abspath('../dist/share'),sys.argv[1:] or None)
