# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""Themes for VS Code, Cursor and VSCodium (one extension with every color) and for Telegram Desktop."""
import json, os, zipfile
from palette import *
import schemes
def al(c,a): return c+'%02X'%round(a*255)
def label(p): return f"Yaprak {p['en']} {'Night' if p['dark'] else 'Day'}"
def slug(p): return f"{p['id']}-{'gece' if p['dark'] else 'gunduz'}"
def code(p):
    a,b=schemes.ansi(p); r,g,y,bl,m,c=a[1:7]; V,W,H,ink,sub,acc,on,act,line=(p[k] for k in ('view','window','header','ink','sub','accent','onaccent','acctext','line')); dk=p['dark']
    side,bar=(p['window'],p['view2']) if dk else (p['window'],p['window2']); hov=mix(W,ink,.07); sel=mix(W,acc,.30 if dk else .22); soft=mix(W,line,.55); shell=mix(V,W,.5) if dk else p['window2']
    ed={'editor':dict(background=V,foreground=ink,lineHighlightBackground=mix(V,ink,.045),lineHighlightBorder='#00000000',selectionBackground=mix(V,acc,.34 if dk else .26),inactiveSelectionBackground=mix(V,acc,.18),selectionHighlightBackground=al(acc,.16),wordHighlightBackground=al(sub,.18),wordHighlightStrongBackground=al(acc,.20),
             findMatchBackground=mix(V,p['neu'],.50),findMatchHighlightBackground=al(p['neu'],.26),hoverHighlightBackground=al(acc,.12),rangeHighlightBackground=al(acc,.09),foldBackground=al(acc,.08),stackFrameHighlightBackground=al(p['neu'],.18),focusedStackFrameHighlightBackground=al(p['pos'],.18)),
        'editorLineNumber':dict(foreground=mix(V,sub,.72),activeForeground=act),'editorCursor':dict(foreground=acc),'editorWhitespace':dict(foreground=mix(V,ink,.16)),
        'editorIndentGuide':dict(background1=mix(V,ink,.09),activeBackground1=mix(V,acc,.45)),'editorRuler':dict(foreground=mix(V,ink,.10)),'editorCodeLens':dict(foreground=sub),'editorLink':dict(activeForeground=p['link']),
        'editorBracketMatch':dict(background=al(acc,.20),border=al(acc,.7)),'editorBracketHighlight':dict(foreground1=ink,foreground2=act,foreground3=c,foreground4=m,foreground5=g,foreground6=bl,**{'unexpectedBracket.foreground':p['neg']}),
        'editorError':dict(foreground=p['neg']),'editorWarning':dict(foreground=p['neu']),'editorInfo':dict(foreground=p['link']),'editorHint':dict(foreground=p['pos']),'editorUnnecessaryCode':dict(opacity='#000000AA'),
        'editorGutter':dict(background=V,modifiedBackground=p['link'],addedBackground=p['pos'],deletedBackground=p['neg'],foldingControlForeground=sub),'editorInlayHint':dict(background=al(sub,.12),foreground=sub),
        'editorWidget':dict(background=W,foreground=ink,border=soft),'editorSuggestWidget':dict(background=W,border=soft,foreground=ink,highlightForeground=act,selectedBackground=sel,selectedForeground=ink,focusHighlightForeground=act),
        'editorHoverWidget':dict(background=W,border=soft),'editorGroup':dict(border=soft,dropBackground=al(acc,.18)),'editorGroupHeader':dict(tabsBackground=shell,noTabsBackground=V,tabsBorder='#00000000'),'editorPane':dict(background=V),
        'editorOverviewRuler':dict(border='#00000000',errorForeground=p['neg'],warningForeground=p['neu'],findMatchForeground=al(p['neu'],.7),modifiedForeground=al(p['link'],.7),addedForeground=al(p['pos'],.7),deletedForeground=al(p['neg'],.7)),
        'editorStickyScroll':dict(background=V),'editorStickyScrollHover':dict(background=mix(V,ink,.06)),
        'tab':dict(activeBackground=V,activeForeground=ink,activeBorderTop=acc,inactiveBackground=shell,inactiveForeground=sub,border='#00000000',hoverBackground=hov,hoverForeground=ink,unfocusedActiveBorderTop=al(acc,.4),selectedBackground=mix(V,acc,.12)),
        'activityBar':dict(background=shell,foreground=acc if cr(acc,shell)>=3 else act,inactiveForeground=sub,border='#00000000',activeBorder=acc,activeBackground=al(acc,.14)),'activityBarBadge':dict(background=acc,foreground=on),
        'activityBarTop':dict(foreground=act,inactiveForeground=sub,activeBorder=acc),
        'sideBar':dict(background=W,foreground=ink,border='#00000000',dropBackground=al(acc,.16)),'sideBarTitle':dict(foreground=sub),'sideBarSectionHeader':dict(background=W,foreground=sub,border=al(line,.35)),
        'statusBar':dict(background=shell,foreground=sub,border='#00000000',debuggingBackground=mix(shell,p['neu'],.35),debuggingForeground=ink,noFolderBackground=shell),'statusBarItem':dict(hoverBackground=al(acc,.18),hoverForeground=ink,remoteBackground=acc,remoteForeground=on,errorBackground=p['negbg'],errorForeground=p['neg'],warningBackground=p['neubg'],warningForeground=p['neu'],prominentBackground=al(acc,.18)),
        'titleBar':dict(activeBackground=H if not dk else shell,activeForeground=ink,inactiveBackground=p['header2'] if not dk else shell,inactiveForeground=sub,border='#00000000'),'menu':dict(background=W,foreground=ink,selectionBackground=acc,selectionForeground=on,separatorBackground=soft,border=soft),'menubar':dict(selectionBackground=al(acc,.18),selectionForeground=ink),
        'commandCenter':dict(background=al(ink,.05),foreground=sub,border=soft,activeBackground=al(acc,.16),activeForeground=ink,activeBorder=al(acc,.5)),
        'panel':dict(background=W,border=soft),'panelTitle':dict(activeForeground=ink,inactiveForeground=sub,activeBorder=acc),'panelSectionHeader':dict(background=W),
        'list':dict(activeSelectionBackground=sel,activeSelectionForeground=ink,inactiveSelectionBackground=mix(W,acc,.15),inactiveSelectionForeground=ink,hoverBackground=hov,hoverForeground=ink,focusBackground=sel,focusForeground=ink,focusOutline=al(acc,.0),highlightForeground=act,focusHighlightForeground=act,errorForeground=p['neg'],warningForeground=p['neu'],dropBackground=al(acc,.2),deemphasizedForeground=sub),
        'tree':dict(indentGuidesStroke=mix(W,ink,.16)),'quickInput':dict(background=W,foreground=ink),'quickInputList':dict(focusBackground=sel,focusForeground=ink),'pickerGroup':dict(foreground=act,border=soft),
        'input':dict(background=V,foreground=ink,border=line,placeholderForeground=sub),'inputOption':dict(activeBackground=al(acc,.30),activeForeground=ink,activeBorder=acc),'inputValidation':dict(errorBackground=p['negbg'],errorBorder=p['neg'],warningBackground=p['neubg'],warningBorder=p['neu'],infoBackground=mix(V,p['link'],.18),infoBorder=p['link']),
        'dropdown':dict(background=p['button'],foreground=ink,border=line,listBackground=W),'button':dict(background=acc,foreground=on,hoverBackground=mix(acc,on,.12),secondaryBackground=p['button2'],secondaryForeground=ink,secondaryHoverBackground=mix(p['button2'],ink,.08)),'checkbox':dict(background=V,foreground=ink,border=line),
        'badge':dict(background=acc,foreground=on),'progressBar':dict(background=acc),'scrollbar':dict(shadow='#00000033'),'scrollbarSlider':dict(background=al(sub,.28),hoverBackground=al(sub,.45),activeBackground=al(acc,.7)),'minimap':dict(background=V,selectionHighlight=al(acc,.6),findMatchHighlight=al(p['neu'],.8)),'minimapSlider':dict(background=al(sub,.16),hoverBackground=al(sub,.26),activeBackground=al(acc,.3)),
        'notifications':dict(background=W,foreground=ink,border=soft),'notificationCenterHeader':dict(background=p['window2'],foreground=ink),'notificationLink':dict(foreground=p['link']),'notificationsErrorIcon':dict(foreground=p['neg']),'notificationsWarningIcon':dict(foreground=p['neu']),'notificationsInfoIcon':dict(foreground=p['link']),
        'breadcrumb':dict(background=V,foreground=sub,focusForeground=ink,activeSelectionForeground=act),'breadcrumbPicker':dict(background=W),'peekView':dict(border=acc),'peekViewEditor':dict(background=mix(V,acc,.05),matchHighlightBackground=al(p['neu'],.35)),'peekViewResult':dict(background=W,selectionBackground=sel,selectionForeground=ink,matchHighlightBackground=al(p['neu'],.35)),'peekViewTitle':dict(background=W),'peekViewTitleLabel':dict(foreground=ink),'peekViewTitleDescription':dict(foreground=sub),
        'diffEditor':dict(insertedTextBackground=al(p['pos'],.20),removedTextBackground=al(p['neg'],.20),insertedLineBackground=al(p['pos'],.10),removedLineBackground=al(p['neg'],.10),diagonalFill=mix(V,ink,.10)),
        'gitDecoration':dict(modifiedResourceForeground=p['link'],addedResourceForeground=p['pos'],untrackedResourceForeground=p['pos'],deletedResourceForeground=p['neg'],ignoredResourceForeground=mix(W,sub,.72),conflictingResourceForeground=p['neu'],renamedResourceForeground=c,stageModifiedResourceForeground=p['link']),
        'textLink':dict(foreground=p['link'],activeForeground=p['link']),'textPreformat':dict(foreground=act,background=al(acc,.10)),'textBlockQuote':dict(background=W,border=acc),'textCodeBlock':dict(background=W),'keybindingLabel':dict(background=p['button'],foreground=ink,border=line,bottomBorder=line),
        'settings':dict(headerForeground=ink,modifiedItemIndicator=acc),'welcomePage':dict(tileBackground=W,tileHoverBackground=hov),'chat':dict(requestBackground=al(ink,.04),slashCommandForeground=act,slashCommandBackground=al(acc,.14)),
        'debugToolBar':dict(background=W,border=soft),'charts':dict(foreground=ink,red=p['neg'],blue=p['link'],yellow=p['neu'],orange=p['neu'],green=p['pos'],purple=m),'testing':dict(iconPassed=p['pos'],iconFailed=p['neg'],iconQueued=p['neu'])}
    col={f'{k}.{x}':v for k,d in ed.items() for x,v in d.items()}
    col.update({'foreground':ink,'descriptionForeground':sub,'disabledForeground':al(sub,.6),'errorForeground':p['neg'],'icon.foreground':ink,'focusBorder':al(acc,.75),'selection.background':al(acc,.4),'widget.shadow':'#00000055' if dk else '#00000026','widget.border':soft,'sash.hoverBorder':acc,'contrastBorder':None,
        'terminal.background':V,'terminal.foreground':ink,'terminalCursor.foreground':acc,'terminal.selectionBackground':al(acc,.32),'terminal.border':soft})
    for i,n in enumerate(('Black','Red','Green','Yellow','Blue','Magenta','Cyan','White')): col[f'terminal.ansi{n}']=a[i]; col[f'terminal.ansiBright{n}']=b[i]
    col={k:v for k,v in col.items() if v}
    var=mix(ink,c,.45)
    T=[('comment, punctuation.definition.comment, string.comment',sub,'italic'),('comment.block.documentation',sub,''),('keyword, storage, storage.type, storage.modifier, keyword.control, keyword.operator.new, keyword.operator.expression, keyword.operator.logical.python, variable.language.this, variable.language.self, variable.language.super',act,'bold'),
       ('keyword.operator, punctuation, meta.brace, punctuation.separator, punctuation.terminator, punctuation.accessor',sub,''),('string, string.template, punctuation.definition.string',g,''),('string.regexp, constant.character.escape, constant.other.placeholder, punctuation.definition.template-expression',c,''),('meta.template.expression',ink,''),
       ('constant.numeric, constant.language, keyword.other.unit',p['neu'],''),('constant, variable.other.constant, variable.other.enummember',p['neu'],''),('entity.name.function, support.function, meta.function-call entity.name.function, variable.function',bl,''),('entity.name.type, entity.name.class, entity.name.namespace, entity.other.inherited-class, support.type, support.class, storage.type.java, storage.type.cs',c,''),
       ('variable, variable.other.readwrite, variable.parameter, meta.object-literal.key, support.type.property-name.json',var,''),('variable.other.property, variable.other.object.property, support.variable.property',ink,''),('meta.decorator, entity.name.function.decorator, punctuation.decorator, meta.annotation, storage.type.annotation, meta.preprocessor, keyword.control.directive, keyword.control.import, keyword.control.export, keyword.control.from',m,''),
       ('entity.name.tag, punctuation.definition.tag',act,''),('entity.other.attribute-name',c,''),('support.type.property-name.css, support.type.vendored.property-name.css',ink,''),('support.constant.property-value.css, support.constant.color, constant.other.color',p['neu'],''),('entity.other.attribute-name.class.css, entity.other.attribute-name.id.css',bl,''),
       ('markup.heading, entity.name.section',act,'bold'),('markup.bold','', 'bold'),('markup.italic','','italic'),('markup.underline.link, string.other.link',p['link'],''),('markup.inline.raw, markup.fenced_code.block',g,''),('markup.quote',sub,'italic'),('markup.list punctuation.definition.list',acc if cr(acc,V)>=4.5 else act,''),('markup.inserted',p['pos'],''),('markup.deleted',p['neg'],''),('markup.changed',p['link'],''),('invalid',p['neg'],'underline')]
    tok=[{'scope':s.split(', '),'settings':{**({'foreground':f} if f else {}),**({'fontStyle':st} if st else {})}} for s,f,st in T]
    sem={'variable.readonly':p['neu'],'enumMember':p['neu'],'property.readonly':p['neu'],'parameter':var,'variable':var,'property':ink,'function':bl,'method':bl,'class':c,'interface':c,'type':c,'enum':c,'typeParameter':c,'namespace':c,'decorator':m,'macro':m,'keyword':{'foreground':act,'bold':True},'*.defaultLibrary':m,'selfKeyword':{'foreground':act,'bold':True}}
    return {'$schema':'vscode://schemas/color-theme','name':label(p),'type':'dark' if dk else 'light','semanticHighlighting':True,'colors':col,'tokenColors':tok,'semanticTokenColors':sem}
def telegram(p):
    """Telegram Desktop fills every color that is not listed from the ones that are"""
    V,W,ink,sub,acc,on,act,line=(p[k] for k in ('view','window','ink','sub','accent','onaccent','acctext','line')); hov=mix(W,ink,.06); dk=p['dark']; out=mix(V,acc,.24 if dk else .16); link=p['link']
    k=dict(windowBg=W,windowFg=ink,windowBgOver=hov,windowBgRipple=mix(W,ink,.11),windowFgOver=ink,windowSubTextFg=sub,windowSubTextFgOver=sub,windowBoldFg=ink,windowBoldFgOver=ink,windowBgActive=acc,windowFgActive=on,windowActiveTextFg=act,windowShadowFg='#000000',windowShadowFgFallback=W,
      shadowFg='#00000018',slideFadeOutBg='#0000003c',slideFadeOutShadowFg='#000000',imageBg='#000000',imageBgTransparent='#ffffff',activeButtonBg=acc,activeButtonBgOver=mix(acc,on,.10),activeButtonBgRipple=mix(acc,on,.20),activeButtonFg=on,activeButtonFgOver=on,activeButtonSecondaryFg=mix(on,acc,.2),activeLineFg=acc,activeLineFgError=p['neg'],
      lightButtonBg=W,lightButtonBgOver=mix(W,acc,.12),lightButtonBgRipple=mix(W,acc,.22),lightButtonFg=act,lightButtonFgOver=act,attentionButtonFg=p['neg'],attentionButtonFgOver=p['neg'],attentionButtonBgOver=p['negbg'],attentionButtonBgRipple=mix(p['negbg'],p['neg'],.15),menuBg=W,menuBgOver=hov,menuBgRipple=mix(W,ink,.11),menuIconFg=sub,menuIconFgOver=ink,menuFgDisabled=mix(W,sub,.6),menuSeparatorFg=mix(W,line,.6),
      scrollBarBg=sub+'60',scrollBarBgOver=sub+'90',scrollBg=ink+'10',scrollBgOver=ink+'1a',boxBg=W,boxTextFg=ink,boxTitleFg=ink,boxSearchBg=W,inputBorderFg=line,filterInputBorderFg=acc,filterInputInactiveBg=V,filterInputActiveBg=V,checkboxFg=sub,placeholderFg=sub,placeholderFgActive=mix(W,sub,.8),
      titleBg=p['view2'] if dk else p['header'],titleBgActive=p['view2'] if dk else p['header'],titleButtonFg=sub,titleFg=sub,titleFgActive=ink,trayCounterBg=acc,trayCounterFg=on,dialogsBg=W,dialogsNameFg=ink,dialogsTextFg=sub,dialogsTextFgService=act,dialogsDraftFg=p['neg'],dialogsDateFg=sub,dialogsBgOver=hov,dialogsBgActive=acc,dialogsNameFgActive=on,dialogsTextFgActive=on,dialogsTextFgServiceActive=on,dialogsDateFgActive=on,dialogsChatIconFgActive=on,dialogsVerifiedIconBgActive=on,dialogsVerifiedIconFgActive=acc,dialogsSentIconFgActive=on,dialogsDraftFgActive=on,dialogsSentIconFg=act,dialogsUnreadBg=acc,dialogsUnreadFg=on,dialogsUnreadBgMuted=mix(W,sub,.7),dialogsUnreadFgMuted=W,dialogsUnreadBgActive=on,dialogsUnreadFgActive=acc,dialogsOnlineBadgeFg=p['pos'],
      searchedBarBg=p['window2'],searchedBarFg=sub,topBarBg=W,historyTextInFg=ink,historyTextOutFg=ink,historyFileNameInFg=ink,historyFileNameOutFg=ink,historyLinkInFg=link,historyLinkOutFg=link if cr(link,out)>=4 else ink,msgInBg=W if dk else V,msgInBgSelected=mix(W,acc,.30),msgOutBg=out,msgOutBgSelected=mix(out,acc,.35),msgInShadow='#00000000',msgOutShadow='#00000000',msgInDateFg=sub,msgOutDateFg=mix(ink,out,.32),msgInServiceFg=act,msgOutServiceFg=act if cr(act,out)>=4 else ink,msgInReplyBarColor=acc,msgOutReplyBarColor=act,historyOutIconFg=act if cr(act,out)>=3 else ink,historySendingOutIconFg=mix(ink,out,.4),msgServiceBg=mix(V,'#000000',.4)+'b0' if dk else mix(acc,ink,.45)+'a0',msgServiceFg='#ffffff',msgFileInBg=acc,msgFileOutBg=acc,historyFileInIconFg=on,historyFileOutIconFg=on,msgWaveformInActive=acc,msgWaveformInInactive=mix(W,acc,.4),msgWaveformOutActive=act,msgWaveformOutInactive=mix(out,acc,.45),
      historyComposeAreaBg=W,historyComposeAreaFg=ink,historyComposeIconFg=sub,historyComposeIconFgOver=ink,historySendIconFg=act,historySendIconFgOver=act,historyPinnedBg=W,historyReplyBg=W,historyToDownBg=W,historyToDownFg=sub,historyToDownFgOver=ink,emojiPanBg=W,emojiPanCategories=p['window2'],emojiPanHeaderFg=sub,sideBarBg=p['view2'],sideBarBgActive=mix(p['view2'],acc,.26),sideBarBgRipple=hov,sideBarTextFg=sub,sideBarTextFgActive=ink,sideBarIconFg=sub,sideBarIconFgActive=act,sideBarBadgeBg=acc,sideBarBadgeBgMuted=mix(W,sub,.6),sideBarBadgeFg=on,profileStatusFgOver=act,notificationBg=W,introBg=W,introTitleFg=ink,mainMenuBg=W,mainMenuCoverBg=acc,mainMenuCoverFg=on,mediaPlayerBg=W,mediaPlayerActiveFg=acc,mediaPlayerInactiveFg=mix(W,sub,.4),overviewCheckBgActive=acc,overviewCheckFgActive=on,toastBg=mix(V,'#000000',.3)+'e0' if dk else ink+'e0',toastFg='#ffffff',tooltipBg=p['window2'],tooltipFg=ink,tooltipBorderFg=line)
    return ''.join(f'{a}: {b.lower()};\n' for a,b in k.items())
def tiled(p):
    """one pixel of chat background; Telegram repeats it"""
    import struct, zlib
    c=mix(p['view'],p['accent'],.03 if p['dark'] else .10); d=lambda t,b:struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b))
    return b'\x89PNG\r\n\x1a\n'+d(b'IHDR',struct.pack('>IIBBBBB',16,16,8,2,0,0,0))+d(b'IDAT',zlib.compress((b'\0'+bytes(rgb(c))*16)*16,9))+d(b'IEND',b'')
def pack(path,files):
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(files.items(),key=lambda x:(not x[0].startswith('['),x[0])):
            i=zipfile.ZipInfo(n,(2026,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,b)
def write(out,own=False):
    e,t=f'{out}/yaprak/editor',f'{out}/yaprak/telegram'; os.makedirs(e,exist_ok=True); os.makedirs(t,exist_ok=True)
    for p in ALL.values(): pack(f"{t}/{slug(p).replace('ozelb','ozel')}.tdesktop-theme",{'colors.tdesktop-theme':telegram(p),'tiled.png':tiled(p)})
    J=lambda o:json.dumps(o,ensure_ascii=False,indent=1)
    if own:
        for p in ALL.values(): open(f'{e}/{slug(p).replace('ozelb','ozel')}.json','w').write(J(code(p)))
        return
    here=os.path.dirname(os.path.abspath(__file__)); src=f'{here}/../editor'; ver=open(f'{here}/../VERSION').read().strip(); ver+='.0'*(2-ver.count('.'))
    P=list(ALL.values()); mine=[dict(ALL[('grafit',d)],id='ozel',en='Your Color') for d in (False,True)]     # filled in by `yaprak` once you have an own color
    pkg={'name':'yaprak','displayName':'Yaprak','description':'Leaves that turn: ten colors, day and night. Follows the Yaprak theme of your KDE Plasma desktop.','version':ver,'publisher':'muse','license':'MIT','engines':{'vscode':'^1.75.0'},'categories':['Themes'],'keywords':['kde','plasma','yaprak','light','dark'],'icon':'icon.png','extensionKind':['ui','workspace'],
         'main':'./extension.js','activationEvents':['onStartupFinished'],'contributes':{'themes':[{'label':label(p),'uiTheme':'vs-dark' if p['dark'] else 'vs','path':f'./themes/{slug(p)}.json'} for p in P+mine],
         'configuration':{'title':'Yaprak','properties':{'yaprak.followDesktop':{'type':'boolean','default':True,'scope':'application','description':'Use the same color and day/night mode as the Yaprak desktop theme.'}}}}}
    f={'extension/package.json':J(pkg),'extension/extension.js':open(f'{src}/extension.js').read(),'extension/names.json':J({slug(p).replace('-','.').replace('ozel',i):label(p) for p in P+mine for i in ('ozel','ozelb')}),'extension/README.md':open(f'{src}/README.md').read(),'extension/LICENSE.txt':open(f'{here}/../LICENSES/MIT.txt').read(),'extension/icon.png':open(f'{src}/icon.png','rb').read()}
    for p in P+mine: f[f'extension/themes/{slug(p)}.json']=J(code(p))
    f['[Content_Types].xml']='<?xml version="1.0" encoding="utf-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension=".json" ContentType="application/json"/><Default Extension=".js" ContentType="application/javascript"/><Default Extension=".md" ContentType="text/markdown"/><Default Extension=".txt" ContentType="text/plain"/><Default Extension=".png" ContentType="image/png"/><Default Extension=".vsixmanifest" ContentType="text/xml"/></Types>\n'
    f['extension.vsixmanifest']=f'''<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011" xmlns:d="http://schemas.microsoft.com/developer/vsx-schema-design/2011">
  <Metadata>
    <Identity Language="en-US" Id="yaprak" Version="{ver}" Publisher="muse"/>
    <DisplayName>Yaprak</DisplayName>
    <Description xml:space="preserve">{pkg['description']}</Description>
    <Tags>theme,color-theme,kde,plasma</Tags>
    <Categories>Themes</Categories>
    <GalleryFlags>Public</GalleryFlags>
    <Properties>
      <Property Id="Microsoft.VisualStudio.Code.Engine" Value="^1.75.0"/>
      <Property Id="Microsoft.VisualStudio.Code.ExtensionKind" Value="ui,workspace"/>
    </Properties>
    <License>extension/LICENSE.txt</License>
    <Icon>extension/icon.png</Icon>
  </Metadata>
  <Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation>
  <Dependencies/>
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Content.Details" Path="extension/README.md" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Content.License" Path="extension/LICENSE.txt" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Icons.Default" Path="extension/icon.png" Addressable="true"/>
  </Assets>
</PackageManifest>
'''
    pack(f'{e}/yaprak.vsix',f)
if __name__=='__main__': write(os.path.abspath('../dist/share'))
