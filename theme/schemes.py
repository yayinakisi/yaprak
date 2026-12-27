# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""KDE color schemes, Konsole schemes and KSyntaxHighlighting themes."""
import json, os
from palette import *
def block(name,bg,alt,p,fg=None,sel=False,sub=None):
    if sel: v=dict(BackgroundAlternate=p['selfile'],BackgroundNormal=bg,DecorationFocus=p['accent'],DecorationHover=p['accent'],ForegroundActive=fg,ForegroundInactive=mix(fg,bg,.22),ForegroundLink=fg,ForegroundNegative=fg,ForegroundNeutral=fg,ForegroundNormal=fg,ForegroundPositive=fg,ForegroundVisited=fg)
    else: v=dict(BackgroundAlternate=alt,BackgroundNormal=bg,DecorationFocus=p['accent'],DecorationHover=p['accent'],ForegroundActive=p['acctext'],ForegroundInactive=p['sub'],ForegroundLink=p['link'],ForegroundNegative=p['neg'],ForegroundNeutral=p['neu'],ForegroundNormal=fg or p['ink'],ForegroundPositive=p['pos'],ForegroundVisited=p['visited'])
    return f'[Colors:{name}]\n'+''.join(f'{k}={csv(x)}\n' for k,x in v.items())+'\n'
def scheme(p,tr,en,shell=False):
    g,w,v,h=p['line'],p['window'],p['view'],p['header']
    s='''[ColorEffects:Disabled]
Color=%s
ColorAmount=0
ColorEffect=0
ContrastAmount=0.62
ContrastEffect=1
IntensityAmount=0
IntensityEffect=0

[ColorEffects:Inactive]
ChangeSelectionColor=false
Color=%s
ColorAmount=0
ColorEffect=0
ContrastAmount=0.12
ContrastEffect=1
Enable=false
IntensityAmount=0
IntensityEffect=0

'''%(csv(g),csv(g))
    s+=block('Button',p['button'],p['button2'],p)+block('Complementary',ALL[(p['id'],True)]['view'],ALL[(p['id'],True)]['window'],ALL[(p['id'],True)])
    s+=block('Header',h,p['header2'],p)+block('Header][Inactive',p['header2'],h,p)+block('Selection',p['accent'],None,p,p['onaccent'],True)
    d=ALL[(p['id'],True)]; s+=block('Tooltip',d['window2'],d['button'],d)+block('View',v,p['view2'],p)+block('Window',w,p['window2'],p)
    s+=f'[General]\nColorScheme=Yaprak{p["id"].capitalize()}{"Gece" if p["dark"] else "Gunduz"}\nName={en}\nName[tr]={tr}\nshadeSortColumn=true\n\n[KDE]\ncontrast=4\nframeContrast=0.24\n\n'
    s+=f'[WM]\nactiveBackground={csv(h)}\nactiveBlend={csv(p["ink"])}\nactiveForeground={csv(p["ink"])}\ninactiveBackground={csv(p["header2"])}\ninactiveBlend={csv(p["sub"])}\ninactiveForeground={csv(p["sub"])}\n'
    return s
# panel and popups are always dark
def shell(fid):
    p=dict(ALL[(fid,True)]); p['window'],p['view'],p['header'],p['window2']=p['view2'],p['window'],p['window'],p['window']; return p
def ansi(p):
    dk=p['dark']; L=(.72,.83) if dk else (.50,.42)
    if p['dark']: H=dict(r=(.70,.17),g=(.78,.14),y=(.82,.10),b=(.73,.12),m=(.74,.14),c=(.80,.09))
    else: H=dict(r=(.52,.19),g=(.50,.12),y=(.53,.10),b=(.49,.17),m=(.50,.17),c=(.52,.09))
    hue=dict(r=24,g=148,y=70,b=255,m=325,c=200); col=[]
    for k in 'rgybmc':
        l,c=H[k]; col.append(push(l,c,hue[k],[p['view']],4.6,.01 if dk else -.01))
    bright=[push(ok_l(c,dk),0,0,[p['view']],4.6,0) if False else mix(c,'#FFFFFF' if dk else '#000000',.22) for c in col]
    black=mix(p['view'],p['ink'],.16) if dk else p['ink']; white=p['ink'] if dk else mix(p['view'],p['ink'],.18)
    return [black]+col+[white],[p['sub']]+bright+['#FFFFFF' if dk else mix(p['view'],p['ink'],.06)]
def konsole(p,name):
    a,b=ansi(p); s=f'[Background]\nColor={csv(p["view"])}\n\n[BackgroundFaint]\nColor={csv(p["view2"])}\n\n[BackgroundIntense]\nColor={csv(p["window"])}\n\n[Foreground]\nColor={csv(p["ink"])}\n\n[ForegroundFaint]\nColor={csv(p["sub"])}\n\n[ForegroundIntense]\nBold=true\nColor={csv(p["ink"])}\n\n'
    for i in range(8): s+=f'[Color{i}]\nColor={csv(a[i])}\n\n[Color{i}Faint]\nColor={csv(mix(a[i],p["view"],.3))}\n\n[Color{i}Intense]\nColor={csv(b[i])}\n\n'
    return s+f'[General]\nBlur=false\nDescription={name}\nOpacity=1\nWallpaper=\n'
def syntax(p,name):
    a,b=ansi(p); r,g,y,bl,m,c=a[1:7]; V=p['view']; ink=p['ink']; acc=p['acctext']; dk=p['dark']
    T=lambda col,**k:dict({'text-color':col,'selected-text-color':ink},**k)
    ts={'Normal':T(ink),'Keyword':T(acc,bold=True),'Function':T(bl),'Variable':T(mix(ink,c,.45)),'ControlFlow':T(acc,bold=True),'Operator':T(p['sub']),'BuiltIn':T(m),'Extension':T(c,bold=True),'Preprocessor':T(m),'Attribute':T(c),
        'Char':T(g),'SpecialChar':T(c),'String':T(g),'VerbatimString':T(g),'SpecialString':T(p['neu']),'Import':T(m),'DataType':T(c),'DecVal':T(p['neu']),'BaseN':T(p['neu']),'Float':T(p['neu']),'Constant':T(p['neu'],bold=True),
        'Comment':T(p['sub'],italic=True),'Documentation':T(p['sub']),'Annotation':T(c),'CommentVar':T(p['sub'],bold=True),'RegionMarker':T(acc,**{'background-color':mix(V,p['accent'],.12)}),'Information':T(p['link']),'Warning':T(p['neu']),'Alert':T(p['neg'],bold=True,**{'background-color':p['negbg']}),'Error':T(p['neg'],underline=True),'Others':T(g)}
    for k,v in ts.items():
        for f in ('bold','italic','underline'): v.setdefault(f,False)
        v.setdefault('strike-through',False)
    sel=mix(V,p['accent'],.32 if dk else .24)
    ed={'BackgroundColor':V,'CodeFolding':mix(V,p['accent'],.18),'BracketMatching':mix(V,p['accent'],.35),'CurrentLine':mix(V,ink,.055),'IconBorder':p['view2'],'IndentationLine':mix(V,ink,.16),'LineNumbers':p['sub'],'CurrentLineNumber':ink,'MarkBookmark':p['link'],'MarkBreakpointActive':p['neg'],'MarkBreakpointReached':p['neu'],'MarkBreakpointDisabled':p['visited'],'MarkExecution':p['sub'],'MarkWarning':p['neu'],'MarkError':p['neg'],'ModifiedLines':p['neu'],'ReplaceHighlight':p['posbg'],'SavedLines':p['pos'],'SearchHighlight':mix(V,p['neu'],.38),'TextSelection':sel,'Separator':mix(V,ink,.2),'SpellChecking':p['neg'],'TabMarker':mix(V,ink,.28),'TemplateBackground':p['window'],'TemplatePlaceholder':p['posbg'],'TemplateFocusedPlaceholder':mix(V,p['pos'],.35),'TemplateReadOnlyPlaceholder':p['negbg'],'WordWrapMarker':mix(V,ink,.14)}
    return json.dumps({'metadata':{'name':name,'revision':1,'copyright':['SPDX-FileCopyrightText: 2026 Muse'],'license':'SPDX-License-Identifier: MIT'},'text-styles':ts,'editor-colors':ed,'custom-styles':{}},indent=1,ensure_ascii=False)
def write(out,shared=True):
    for d in ('color-schemes','konsole','org.kde.syntax-highlighting/themes'): os.makedirs(f'{out}/{d}',exist_ok=True)
    for (fid,dk),p in ALL.items():
        t='Gece' if dk else 'Gunduz'; tr=f"Yaprak {p['tr']} {'Gece' if dk else 'Gündüz'}"; en=f"Yaprak {p['en']} {'Night' if dk else 'Day'}"
        i=f'Yaprak{fid.capitalize()}{t}'
        open(f'{out}/color-schemes/{i}.colors','w').write(scheme(p,tr,en)); open(f'{out}/konsole/{i}.colorscheme','w').write(konsole(p,tr))
        open(f'{out}/org.kde.syntax-highlighting/themes/{i.lower()}.theme','w').write(syntax(p,tr))
    if shared: open(f'{out}/konsole/Yaprak.profile','w').write("""[Appearance]
ColorScheme=YaprakTurkuazGunduz
Font=Hack,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1
TabColor=invalid

[Cursor Options]
CursorShape=1

[General]
Command=/bin/bash
Name=Yaprak
Parent=FALLBACK/
TerminalMargin=10

[Scrolling]
HistoryMode=1
HistorySize=10000
""".replace("Command=/bin/bash\n",""))
