# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""Leaf geometry + nine-slice helpers. A leaf has two round corners on one diagonal and two crisp ones on the other."""
import base64, io, json, os
# Blurred shadows are the only pictures in the frames. They do not depend on the color, so the build saves them and
# `own.py` can draw a new color family on any computer without Pillow and numpy.
SHADOWS=os.path.join(os.path.dirname(os.path.abspath(__file__)),'shadows.json'); _ready=json.load(open(SHADOWS)) if os.path.exists(SHADOWS) else {}
def save_shadows(path): json.dump(_ready,open(path,'w'),separators=(',',':'),sort_keys=True)
CLASSES=['Text','Background','Highlight','HighlightedText','PositiveText','NeutralText','NegativeText','ButtonText','ButtonBackground','ButtonHover','ButtonFocus','ViewText','ViewBackground','ViewHover','ViewFocus','HeaderText','HeaderBackground','TooltipText','TooltipBackground','ComplementaryText','ComplementaryBackground','Frame']
def leaf(R,r=2,flip=False):
    """radii tl,tr,br,bl"""
    return (r,R,r,R) if flip else (R,r,R,r)
def cls(c): return f'class="ColorScheme-{c}" fill="currentColor"' if not c.startswith('#') else f'fill="{c}"'
def n(x): return ('%.4f'%x).rstrip('0').rstrip('.') or '0'
def rr(x,y,w,h,rad):
    a,b,c,d=[max(0,min(q,w/2,h/2)) if False else max(0,q) for q in rad]
    P=f'M{n(x+a)},{n(y)}H{n(x+w-b)}'
    if b:P+=f'A{n(b)},{n(b)} 0 0 1 {n(x+w)},{n(y+b)}'
    P+=f'V{n(y+h-c)}'
    if c:P+=f'A{n(c)},{n(c)} 0 0 1 {n(x+w-c)},{n(y+h)}'
    P+=f'H{n(x+d)}'
    if d:P+=f'A{n(d)},{n(d)} 0 0 1 {n(x)},{n(y+h-d)}'
    P+=f'V{n(y+a)}'
    if a:P+=f'A{n(a)},{n(a)} 0 0 1 {n(x+a)},{n(y)}'
    return P+'Z'
def ring(x,y,w,h,rad,t):
    inner=[max(0,q-t) for q in rad]
    return rr(x,y,w,h,rad)+' '+rr(x+t,y+t,w-2*t,h-2*t,inner)
def ghost(x,y,w,h): return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="#000" fill-opacity="0"/>'
class Doc:
    def __init__(s,w=800,h=800): s.b=[];s.y=0;s.w=w;s.x=0
    def add(s,t): s.b.append(t)
    def room(s,h):
        y=s.y; s.y+=h+4; return y
    def hint(s,id,w,h):
        y=s.room(max(h,1)); s.add(f'<rect id="{id}" x="700" y="{n(y)}" width="{n(max(w,.001))}" height="{n(max(h,.001))}" fill="#f0f" fill-opacity="0"/>' if False else f'<rect id="{id}" x="700" y="{n(y)}" width="{n(max(w,.001))}" height="{n(max(h,.001))}" fill="#ff00ff"/>')
    def margins(s,pre,l,t,r,b,kind='margin'):
        q=pre+'-' if pre else ''
        s.hint(f'{q}hint-left-{kind}',l,2);s.hint(f'{q}hint-right-{kind}',r,2);s.hint(f'{q}hint-top-{kind}',2,t);s.hint(f'{q}hint-bottom-{kind}',2,b)
    def frame(s,pre,rad,cell,fill=None,fo=1,stroke=None,so=1,sw=1,inset=0,mid=24,extra=None,mask=False,edge=None):
        """nine-slice frame. cell: slice size (int or l,t,r,b). inset: transparent margin baked into slices.
        edge: (side,thickness,color,opacity) bar on one side."""
        L,T,R_,B=(cell,)*4 if not isinstance(cell,tuple) else cell
        q=pre+'-' if pre else ''; W=L+mid+R_; H=T+mid+B; oy=s.room(H); ox=10
        X=[0,L,L+mid,W];Y=[0,T,T+mid,H]
        names=[['topleft','top','topright'],['left','center','right'],['bottomleft','bottom','bottomright']]
        i=inset; w,h=W-2*i,H-2*i
        for ry in range(3):
            for rx in range(3):
                x0,x1,y0,y1=X[rx],X[rx+1],Y[ry],Y[ry+1]; g=[ghost(ox+x0,oy+y0,x1-x0,y1-y0)]
                def piece(shape,c,o):
                    return f'<path d="{shape}" {cls(c)} fill-rule="evenodd"'+(f' fill-opacity="{n(o)}"' if o!=1 else '')+'/>'
                if fill: g.append(piece(s.cut(ox,oy,w,h,i,rad,x0,x1,y0,y1,0),fill,fo))
                if stroke:
                    d=s.cutring(ox,oy,w,h,i,rad,sw,x0,x1,y0,y1)
                    if d: g.append(piece(d,stroke,so))
                if edge:
                    side,t,c,o=edge
                    bar={'left':(i,i,t,h),'right':(i+w-t,i,t,h),'top':(i,i,w,t),'bottom':(i,i+h-t,w,t)}[side]
                    bx0,by0=max(bar[0],x0),max(bar[1],y0);bx1,by1=min(bar[0]+bar[2],x1),min(bar[1]+bar[3],y1)
                    if bx1>bx0 and by1>by0: g.append(f'<rect x="{n(ox+bx0)}" y="{n(oy+by0)}" width="{n(bx1-bx0)}" height="{n(by1-by0)}" {cls(c)} fill-opacity="{n(o)}"/>')
                s.add(f'<g id="{q}{names[ry][rx]}">'+''.join(g)+'</g>')
        if mask: s.frame('mask' if not pre else 'mask-'+pre,rad,cell,fill='#000000',inset=inset,mid=mid)
    @staticmethod
    def cut(ox,oy,w,h,i,rad,x0,x1,y0,y1,t):
        """intersection of a rounded rect (offset i, shrunk by t) with a cell; each cell touches at most one corner"""
        X0,Y0,X1,Y1=i+t,i+t,i+w-t,i+h-t; a=[max(0,q-t) for q in rad]
        cx0,cy0,cx1,cy1=max(x0,X0),max(y0,Y0),min(x1,X1),min(y1,Y1)
        if cx1<=cx0 or cy1<=cy0: return 'M0,0Z'
        r=[a[0] if (cx0==X0 and cy0==Y0) else 0, a[1] if (cx1==X1 and cy0==Y0) else 0, a[2] if (cx1==X1 and cy1==Y1) else 0, a[3] if (cx0==X0 and cy1==Y1) else 0]
        m=min(cx1-cx0,cy1-cy0); r=[min(q,m) for q in r]
        return rr(ox+cx0,oy+cy0,cx1-cx0,cy1-cy0,r)
    @staticmethod
    def cutring(ox,oy,w,h,i,rad,t,x0,x1,y0,y1):
        o=Doc.cut(ox,oy,w,h,i,rad,x0,x1,y0,y1,0); q=Doc.cut(ox,oy,w,h,i,rad,x0,x1,y0,y1,t)
        return None if o==q or o=='M0,0Z' else (o if q=='M0,0Z' else o+' '+q)
    def shadow(s,pre,rad,pad,cell,layers,mid=24,k=3):
        """blurred shadow as nine embedded slices. pad: how far it reaches out; cell: slice size (>pad)."""
        q=pre+'-'; key=json.dumps([rad,pad,cell,layers,mid,k]); png=_ready.get(key)
        if png is None: png=_ready[key]=Doc.blur(rad,pad,cell,layers,mid,k)
        oy=s.room(2*cell+mid); X=[0,cell,cell+mid,2*cell+mid]
        names=[['topleft','top','topright'],['left','center','right'],['bottomleft','bottom','bottomright']]
        for ry in range(3):
            for rx in range(3):
                x0,x1,y0,y1=X[rx],X[rx+1],X[ry],X[ry+1]
                s.add(f'<image id="{q}{names[ry][rx]}" x="{10+x0}" y="{oy+y0}" width="{x1-x0}" height="{y1-y0}" preserveAspectRatio="none" xlink:href="data:image/png;base64,{png[ry*3+rx]}"/>')
    @staticmethod
    def blur(rad,pad,cell,layers,mid,k):
        from PIL import Image, ImageDraw, ImageFilter
        import numpy as np
        S=(2*cell+mid)*k; acc=np.zeros((S,S),float); X=[0,cell,cell+mid,2*cell+mid]; out=[]
        for dy,blur,alpha,grow in layers:
            m=Image.new('L',(S,S),0); d=ImageDraw.Draw(m); a,b=(pad-grow)*k,S-1-(pad-grow)*k; drawleaf(d,a,a+dy*k,b,b+dy*k,[x*k for x in rad],255)
            m=m.filter(ImageFilter.GaussianBlur(blur*k/2)); acc=1-(1-acc)*(1-np.asarray(m,float)/255*alpha)
        al=Image.fromarray((acc*255).round().astype('uint8')); rgba=Image.merge('RGBA',[Image.new('L',(S,S),0)]*3+[al])
        for ry in range(3):
            for rx in range(3):
                f=io.BytesIO(); rgba.crop((X[rx]*k,X[ry]*k,X[rx+1]*k,X[ry+1]*k)).save(f,'PNG'); out.append(base64.b64encode(f.getvalue()).decode())
        return out
    def raw(s,id,w,h,body):
        """body: function(ox,oy)->svg"""
        oy=s.room(h); s.add(f'<g id="{id}">{ghost(10,oy,w,h)}{body(10,oy)}</g>')
    def tile(s): s.hint('hint-tile-center',4,4)
    def stretch(s): s.hint('hint-stretch-borders',4,4)
    def svg(s):
        st=''.join(f'.ColorScheme-{c}{{color:#808080;}}' for c in CLASSES)
        H=max(s.y,10)
        return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{s.w}" height="{n(H)}" viewBox="0 0 {s.w} {n(H)}"><style id="current-color-scheme" type="text/css">{st}</style>\n'+'\n'.join(s.b)+'\n</svg>\n'
def drawleaf(d,x0,y0,x1,y1,rad,v):
    a,b,c,e=[max(0,int(round(q))) for q in rad]
    pts=[]
    import math
    def arc(cx,cy,r,s0):
        for i in range(0,13): t=math.radians(s0+90*i/12); pts.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    arc(x0+a,y0+a,a,180);arc(x1-b,y0+b,b,270);arc(x1-c,y1-c,c,0);arc(x0+e,y1-e,e,90)
    d.polygon(pts,fill=v)
