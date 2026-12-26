# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""Icon themes `yaprak` (day) and `yaprak-gece` (night). Folders and settings follow the color scheme; apps carry their own tile."""
import os,re,shutil
from svg import rr,ring,leaf,n
from glyphs import G
from palette import ok,FAMILY,ALL,mix
STY='<style id="current-color-scheme" type="text/css">.ColorScheme-Text{color:%s;}.ColorScheme-Accent{color:%s;}.ColorScheme-Highlight{color:%s;}.ColorScheme-HighlightedText{color:%s;}.ColorScheme-Background{color:%s;}</style>'
def style(p): return STY%(p['ink'],p['accent'],p['accent'],p['onaccent'],p['window'])
def doc(w,body,p=None): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{w}" viewBox="0 0 {w} {w}">{style(p) if p else ""}{body}</svg>'
def cl(c): return f'class="ColorScheme-{c}" ' if not c.startswith('#') else ''
def col(c): return 'currentColor' if not c.startswith('#') else c
def glyph(g,x,y,k,c,w=2.0,o=1,solid=None):
    """draw glyph g scaled by k with its top-left at x,y"""
    b=''; q=f'opacity="{o}" ' if o!=1 else ''
    for t,d in G[g]:
        if t=='s': b+=f'<path {cl(c)}d="{d}" fill="none" stroke="{col(c)}" stroke-width="{n(w)}" stroke-linecap="round" stroke-linejoin="round"/>'
        elif t in 'fF': b+=f'<path {cl(c)}d="{d}" fill="{col(c)}"/>'
        elif t=='c': b+=f'<circle {cl(c)}cx="{d[0]}" cy="{d[1]}" r="{d[2]}" fill="{col(c)}"/>'
        elif t=='o': b+=f'<circle {cl(c)}cx="{d[0]}" cy="{d[1]}" r="{d[2]}" fill="none" stroke="{col(c)}" stroke-width="{n(w)}"/>'
    return f'<g {q}transform="translate({n(x)},{n(y)}) scale({n(k)})">{b}</g>'
def P(d,c,o=1): return f'<path {cl(c)}d="{d}" fill="{col(c)}"'+(f' fill-opacity="{o}"' if o!=1 else '')+' fill-rule="evenodd"/>'
# ---- folders ---------------------------------------------------------------
# Body is `Highlight`, not `Accent`: KDE swaps Highlight and HighlightedText on selected rows, so the folder inverts
# instead of melting into the selection. The rim takes the window color and shows only on tinted ground.
def rim(*ds): return ''.join(f'<path {cl("Background")}d="{d}" fill="{col("Background")}" stroke="{col("Background")}" stroke-width="4.4" stroke-linejoin="round"/>' for d in ds)
def folder(g,p,tint=None,opened=False):
    a=tint or 'Highlight'; back=rr(6,9,26,20,(9,2,0,0)); body='M12,27H61L52,56H12A8,8 0 0 1 4,48V30A3,3 0 0 1 7,27Z' if opened else rr(4,22,56,34,(3,16,3,16))
    s=rim(back,rr(6,15,52,34,(0,3,3,3)),body)+P(back,a)+P(rr(6,15,52,34,(0,3,3,3)),a)
    s+=P(back,'#000000',.30)+P(rr(32,15,26,10,(0,3,0,0)),'#000000',.30)+P(rr(6,24,26,1,(0,)*4),'#000000',.0)
    s+=P(rr(12,17,40,16,(2,2,0,0)),'#FFFFFF',.88 if not p['dark'] else .80)
    if opened: s+=P('M12,27H61L52,56H12A8,8 0 0 1 4,48V30A3,3 0 0 1 7,27Z',a)
    else: s+=P(rr(4,22,56,34,(3,16,3,16)),a)+P(rr(4,22,56,1.2,(3,16,0,0)),'#FFFFFF',.0)
    if g: s+=glyph(g,20,27,1.0,'HighlightedText' if not tint else '#FFFFFF',2.3,.92)
    return doc(64,s,p)
FOLD={'documents':'doc','download':'download','downloads':'download','music':'music','sound':'music','podcast':'mic','picture':'image','pictures':'image','image':'image','images':'image','image-people':'people','video':'play','videos':'play','publicshare':'people','public':'people','templates':'template','remote':'globe','network':'nodes','root':'shield','favorites':'star','bookmark':'bookmark','cloud':'cloud','gdrive':'cloud','dropbox':'cloud','onedrive':'cloud','owncloud':'cloud','development':'code','script':'term','git':'branch','games':'pad','temp':'clock','recent':'clock','locked':'lock','encrypted':'lock','decrypted':'unlock','unlocked':'unlock','activities':'leaf2','html':'globe','text':'lines','txt':'lines','notes':'note','log':'tasks','mail':'mail','print':'printer','tar':'archive','important':'warn','trash':'trash','table':'table','presentation':'slides','chart':'chart','calculate':'calc','book':'book','library':'book','comic':'chat','database':'db','desktop':'display','design':'brush','paint':'brush','drawing':'pencil','sign':'pencil','extension':'puzzle','language':'flag','build':'box','deb':'box','rpm':'box','flatpak':'box','snap':'box','appimage':'box','docker':'box','crash':'bug','java':'code','godot':'pad','blender':'layers','android':'phone','mac':'laptop','windows':'window','share-windows':'nodes'}
HUES={'red':(.60,.19,25),'orange':(.66,.16,52),'yellow':(.72,.13,80),'green':(.60,.14,148),'cyan':(.62,.10,200),'blue':(.55,.18,258),'violet':(.55,.18,300),'magenta':(.58,.19,345),'brown':(.52,.07,55),'grey':(.60,.01,260),'black':(.34,.01,260)}
# ---- app tiles -----------------------------------------------------------------
TILES=(22,32,48,64,96,128,256)
TILE={'teal':(.55,.10,195),'coral':(.62,.18,30),'cherry':(.50,.18,8),'moss':(.55,.13,148),'cobalt':(.52,.19,262),'violet':(.53,.18,300),'brick':(.56,.13,42),'ice':(.62,.11,232),'rose':(.62,.15,352),'ink':(.36,.02,260),'mint':(.60,.11,170),'plum':(.45,.11,325)}
def tile(g,c,gw=2.05):
    b=ok(*TILE[c]); s=P(rr(3,3,58,58,(25,5,25,5)),b)+P(rr(3,3,58,58,(25,5,25,5))+' '+rr(4.2,4.2,55.6,55.6,(23.8,3.8,23.8,3.8)),'#000000',.18)
    return doc(64,s+glyph(g,14.6,14.6,1.45,'#FFFFFF',gw))
APPS='''system-file-manager org.kde.dolphin folder-manager:archive2:teal|utilities-terminal org.kde.konsole konsole yakuake org.kde.yakuake:term:ink|kate org.kde.kate:code:cobalt|kwrite org.kde.kwrite accessories-text-editor knotes org.kde.knotes:pencil:ice|systemsettings preferences-system org.kde.systemsettings systemsettings5 breeze-settings:sliders:ink|plasmadiscover muondiscover muon apper org.kde.discover system-software-install:bag:coral|system-software-update:refresh:coral
spectacle org.kde.spectacle ksnapshot accessories-screenshot-tool org.xfce.screenshooter:crop:violet|gwenview org.kde.gwenview showfoto:image:moss|okular org.kde.okular graphics-viewer-document alligator org.kde.alligator:book:moss|ark org.kde.ark utilities-file-archiver:archive:brick|kcalc org.kde.kcalc accessories-calculator org.gnome.Calculator:calc:ink|utilities-system-monitor org.kde.plasma-systemmonitor ksysguardd utilities-energy-monitor:pulse:mint
elisa org.kde.elisa juk org.kde.juk amarok org.kde.amarok vvave org.kde.vvave:music:rose|dragonplayer org.kde.dragonplayer kaffeine kmplayer plasma-media-center org.kde.haruna haruna:playtri:cherry|kdenlive org.kde.kdenlive subtitlecomposer:play:plum|digikam org.kde.digikam kphotoalbum org.kde.kphotoalbum kamoso org.kde.kamoso photolayoutseditor:camera:ice|kolourpaint org.kde.kolourpaint karbon calligrakarbon:brush:rose
kmail org.kde.kmail internet-mail mail-client kube-mail org.kde.kmail2:mail:cobalt|korganizer org.kde.korganizer office-calendar calindori org.kde.merkuro.calendar org.kde.merkuro:calendar:coral|kaddressbook org.kde.kaddressbook office-address-book org.kde.merkuro.contact:person:moss|kontact org.kde.kontact:leaves:teal|akregator org.kde.akregator:wifi:coral|kwalletmanager kwalletmanager2 org.kde.kwalletmanager5 org.kde.kwalletmanager org.kde.keysmith:key:brick
kdeconnect org.kde.kdeconnect.app org.kde.kdeconnect:phone:ice|help-browser system-help khelpcenter org.kde.khelpcenter:help:violet|hwinfo org.kde.kinfocenter kinfocenter:info:ice|filelight org.kde.filelight:pie:violet|partitionmanager org.kde.partitionmanager:drive:brick|kfind org.kde.kfind:search:teal|krunner plasma-search:search:violet|klipper org.kde.klipper:clip:ink|krdc org.kde.krdc krfb org.kde.krfb:display:cobalt|konqueror internet-web-browser falkon org.kde.falkon rekonq org.kde.angelfish:globe:cobalt|ktorrent org.kde.ktorrent kget org.kde.kget:download:mint
k3b org.kde.k3b:disc:cherry|kdevelop org.kde.kdevelop kapptemplate:layers:cobalt|kompare org.kde.kompare kdiff3 org.kde.kdiff3:cards:moss|cervisia kdesvn:branch:brick|kcharselect accessories-character-map org.kde.kcharselect:math:plum|kfontview preferences-desktop-font-installer:font:ink|kcolorchooser org.kde.kcolorchooser org.kde.kontrast:drop:coral|kruler org.kde.kruler kmag:search:ice|skanlite org.kde.skanlite skanpage org.kde.skanpage scanner:scanner:ink|ktimer ktimetracker org.kde.ktimetracker org.kde.kclock kronometer org.kde.kronometer kteatime org.kde.kteatime kalarm:clock:cherry|korg-todo zanshin org.kde.zanshin:tasks:moss
konversation org.kde.konversation kopete org.kde.kopete neochat org.kde.neochat telepathy-kde choqok:chat:mint|kmix multimedia-volume-control:speaker:violet|knetattach smb4k:nodes:teal|kleopatra org.kde.kleopatra:shieldcheck:moss|plasmavault:lock:ink|kmymoney skrooge org.kde.skrooge:pie:moss|kmenuedit:lines:ice|kuser system-users:people:ice|utilities-log-viewer org.kde.kjournaldbrowser:tasks:ink|firewall-config:shield:cherry|system-run:rocket:ink|calligrawords words kword:doc:cobalt|calligrasheets sheets kspread:table:moss|calligrastage stage kpresenter:slides:coral|labplot labplot2 org.kde.labplot2 kmplot org.kde.kmplot kchart:chart:cobalt|cantor org.kde.cantor kalgebra org.kde.kalgebra kbruch org.kde.kbruch:math:violet|kalzium org.kde.kalzium step kstars org.kde.kstars:atom:ink
kmines org.kde.kmines:target:cherry|kpat org.kde.kpat:cards:moss|kmahjongg org.kde.kmahjongg kajongg kshisen:puzzletile:teal|ksudoku org.kde.ksudoku:puzzletile:cobalt|kblocks org.kde.kblocks kdiamond org.kde.kdiamond katomic org.kde.katomic kbounce kapman org.kde.kapman granatier org.kde.granatier bomber org.kde.bomber bovo org.kde.bovo:pad:rose|marble org.kde.marble puremaps ktrip org.kde.ktrip org.kde.itinerary:pin:teal|kfloppy usb-creator-kde org.fedoraproject.MediaWriter:usb:ink|plasma-browser-integration:link:cobalt|plasma-welcome org.kde.plasma-welcome kde:leaf2:teal|network-manager:nodes:cobalt|umbrello org.kde.umbrello:wired:ink|lokalize org.kde.lokalize:flag:ice|ktouch org.kde.ktouch:keyboard:moss|internet-telephony:headphones:mint|kwin wayland:windows:ink|sweeper:trash:brick|cuttlefish org.kde.iconexplorer:leaves:violet|kirigami-gallery org.kde.kirigami2.gallery:leaves:cobalt|kup org.kde.kup:upload:moss|tokodon org.kde.tokodon:chat:violet|kmousetool:mouse:ink|kmouth:chat:ink|krename org.kde.krename:pencil:brick|okteta org.kde.okteta:code:ink|org.kde.kwalletmanager.desktop:key:brick|org.kde.drkonqi.coredump.gui:bug:cherry|org.kde.qrca qrca:puzzletile:ink|org.kde.isoimagewriter isoimagewriter:disc:ink|org.kde.kweather kweather:sun:ice'''
# ---- settings: ink glyph over a tinted leaf -----------------------------------------
def pref(g,p): return doc(48,P(rr(14,14,31,31,(3,15,3,15)),'Accent',.30)+glyph(g,3,3,1.5,'Text',1.9),p)
PREF=[('accessib','access'),('activit','leaf2'),('animation|motion','motion'),('baloo|search|filter','search'),('display-color|desktop-color','drop'),('cryptography|user-password|kerberos|ssl','key'),('cursor','cursor'),('default-applications','star'),('randr|desktop-display|driver','display'),('effects|splash','spark'),('emoticon|face','face'),('feedback|remote-assist','chat'),('filetype|document','doc'),('desktop-font|yast-fonts','font'),('gaming','pad'),('screenedges','edges'),('gestures|touchscreen','tap'),('desktop-icons','leaves'),('keyboard-shortcut','keyboard'),('keyboard','keyboard'),('launch-feedback','rocket'),('locale|language','flag'),('menu-edit','lines'),('mouse|scroll','mouse'),('multimedia|sound|text-to-speech','speaker'),('navigation','winmove'),('notification','bell'),('plasma-theme|theme-global|desktop-theme$|desktop-plasma','leaf2'),('screensaver|lock-screen|apparmor','lock'),('tablet','pen'),('theme-applications|gtk','sliders'),('windowdecorations','window'),('thunderbolt|power|performance','bolt'),('touchpad','touchpad'),('sudo','shieldcheck'),('desktop-user$|online-accounts','person'),('users','people'),('desktop-virtual|virtualization','windows'),('wallpaper','image'),('cpu|devices-tree|hwinfo|kernel','chip'),('optical|disc|media','disc'),('printer','printer'),('scanner','scanner'),('git','branch'),('kde-connect|kdeconnect|smartphone','phone'),('log|releasenotes|journal|messages','tasks'),('plugin|addon','puzzle'),('firewall|security|adblock','shield'),('smart-status','pulse'),('backup|snapper','upload'),('bluetooth','bt'),('disks|drive|device-notifier|removable','drive'),('login','login'),('proxy|vpn|ssl','shieldcheck'),('server|dhcp|dns|ldap|nis|slp|nfs|samba|instserver','server'),('share|sharing','share'),('network|ethernet|dsl|iscsi|lan|wakeonlan|wol|remote','nodes'),('services','layers'),('startup|bootloader','rocket'),('time|ntp|schedule','clock'),('windows-actions|windows-behavior','window'),('windows-move','winmove'),('system-windows|tabbox','windows'),('tabs','window'),('cookies|cache','db'),('identification','person'),('web|browser|stylesheets','globe'),('krunner','search'),('linux|ksmserver|kded','term'),('update|sw_source|software','refresh'),('certificate','shieldcheck'),('mail','mail')]
CAT=[('accessor|utilit','sliders'),('all|other','leaves'),('develop','code'),('language','flag'),('mathem','math'),('science|engineer','atom'),('educat','book'),('games','pad'),('graphic','brush'),('internet|network','globe'),('multimedia','play'),('office','doc'),('system','chip')]
DEV=[('microphone','mic'),('headphone|headset','headphones'),('audio-card|speaker','speaker'),('radio','wifi'),('sim|sd-mmc|memory-stick|flash','sd'),('^battery','bolt'),('camera-video|video-camera','play'),('camera','camera'),('laptop','laptop'),('^computer|monitor|video-display','display'),('cpu|memory|network-card','chip'),('printer|cups','printer'),('scanner','scanner'),('encrypted','lock'),('usb|removable|pendrive','usb'),('optical|write-cd|write-dvd','disc'),('drive','drive'),('gam','pad'),('keyboard','keyboard'),('mouse','mouse'),('touchpad','touchpad'),('touchscreen','tap'),('tablet','pen'),('tv','tv'),('player','music'),('rj|network-wired','wired'),('phone','phone')]
# ---- file types --------------------------------------------------------------------------
MIME=[('font','font','ink'),('pdf|postscript|dvi|djvu','doc','cherry'),('epub|mobi|fictionbook|chm|fb2|comic|cbz','book','brick'),('x-python|javascript|json|x-c|x-h|csharp|java|ruby|perl|php|x-go|rust|typescript|sql|script|xml|qml|yaml|toml|lua|kotlin|swift|cmake|makefile|patch|diff|tcl|haskell|pascal|fortran|x-r|awk|sass|scss|css|gdscript|designer|relaxng|mathml|m4|assembler|erlang|scala|objc|vala|dart|elixir|groovy|latex|x-tex|bibtex|troff|yacc|x-sh','code','cobalt'),('html|xhtml|mhtml|uri|mswinurl|rss|atom|kml','globe','cobalt'),('markdown|readme|log|changelog|plain|rtf|copying|authors|install|credits|^text-|x-generic-text|abiword','lines','ink'),('spreadsheet|excel|calc|csv|sheet|xls|gnumeric|quattro','table','moss'),('presentation|powerpoint|impress|ppt|slide','slides','coral'),('msword|wordprocess|writer|opendocument.text|word|x-office-document|doc|kword|applix-word|onenote|lyx','doc','cobalt'),('database|sqlite|access|kexi|\\.base','db','plum'),('drawing|graphics|visio|svg|illustrator|dia|krita|xcf|psd|draw|image|photo|wmf|dicom|blender','image','violet'),('^audio|midi|cda|audacity|playlist|mp3|ogg','music','rose'),('^video|matroska|kdenlive|mplayer|realmedia|flash|subrip|srt|sami','play','plum'),('iso|cd-image|cue|disk|diskimage|qemu|vdi|wim|squashfs|k3b','disc','ink'),('zip|tar|rar|7z|archive|compress|ace|arc|arj|bzip|lha|lzma|lzop|xz|zoo|cpio|tzo|gzip|xz-pkg|tarz','archive','brick'),('deb|rpm|flatpak|snap|appimage|package|bundle|jar|xpinstall|extension','box','coral'),('pgp|key|cert|pkc|signature|crl|cerl|pem|vpn|encrypted','key','moss'),('exec|sharedlib|object|desktop|core|msdownload|octet|shortcut','rocket','ink'),('rom|godot','pad','rose'),('calendar|vcalendar','calendar','coral'),('vcard|contact','person','moss'),('rfc822|outlook|mbox|mail','mail','cobalt'),('formula|math','math','violet'),('chart|plot','chart','moss'),('trash|zerosize|unknown','help','ink'),('bittorrent|download|nzb|kget|metalink','download','mint'),('message|chat','chat','mint'),('theme|icc','drop','rose')]
def mime(g,c,dark):
    k=ok(*TILE[c]); sh=(3,17,3,3); s=P(rr(11,4,42,56,sh),'#FBFCFD')+P(rr(11,4,42,56,sh)+' '+rr(12.2,5.2,39.6,53.6,(1.8,15.8,1.8,1.8)),'#10181C',.34 if not dark else .15)
    s+=P(rr(19,22,34,30,(14,0,0,3)),k)+glyph(g,25.6,26.4,.88,'#FFFFFF',2.4); return doc(64,s)
def mime16(c):
    k=ok(*TILE[c]); return doc(16,P(rr(2,1,12,14,(1,5,1,1)),'#FBFCFD')+P(rr(2,1,12,14,(1,5,1,1))+' '+rr(3,2,10,12,(0,4,0,0)),'#10181C',.45)+P(rr(5,6.5,9,6,(3,0,0,1)),k))
def match(rules,nm):
    for r in rules:
        if re.search(r[0],nm): return r[1:]
    return None
# ---- panel: thicker, leaf-shaped status icons ----------------------------------------------
def tray(g,p,extra='',w=2.0,c='Text',o=1): return doc(22,glyph(g,1,1,20/24,c,w,o)+extra,p)
def slash(p): return f'<path class="ColorScheme-Text" d="M3.4,3.4L18.6,18.6" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" fill="none"/>'
def dot(c): return P(rr(13.6,13.6,7,7,(3.2,.8,3.2,.8)),c)
def battery(v,ch,p,prof=None):
    """leaf-shaped cell that fills from the bottom"""
    b=ring(5,3.6,12,16.4,leaf(5.4,1.4),1.6); h=13.2*v/100; c='NegativeText' if v<=10 and not ch else ('PositiveText' if ch else 'Text')
    s=P(b,'Text')+P(rr(9,1.4,5,1.4,(.7,.2,0,0)),'Text'); r=(3.4,.4,3.4,.4)
    if v>0:
        t=18.4-h-.0; top=[min(r[0],h/2) if v>78 else 0,min(r[1],h/2) if v>78 else 0]; s+=P(rr(6.6,t,8.8,h,(top[0],top[1],min(3.4,h),.4)),c,.95)
    if ch: s+='<path d="M11.8,6.6L8,12H10.8L10.2,16.2L14,10.6H11.2Z" fill="%s" stroke="%s" stroke-width=".9" stroke-linejoin="round" class="ColorScheme-Background"/>'%('currentColor','currentColor') if v>45 else '<path d="M11.8,6.6L8,12H10.8L10.2,16.2L14,10.6H11.2Z" fill="currentColor" class="ColorScheme-Text"/>'
    if prof=='performance': s+=P('M19.4,2L16.6,6.4H18.4L18,9.6L21,5H19.2Z','Accent')
    if prof=='powersave': s+=P(rr(17,3,4.4,4.4,(2.2,.4,2.2,.4)),'PositiveText')
    return doc(22,s,p)
ACTIONS=dict(back='go-previous go-previous-view draw-arrow-back arrow-left',fwd='go-next go-next-view draw-arrow-forward arrow-right',up='go-up arrow-up',down='go-down arrow-down',first='go-first go-first-view',last='go-last go-last-view',dback='arrow-left-double',dfwd='arrow-right-double',dup='arrow-up-double go-top collapse-all',ddown='arrow-down-double go-bottom expand-all',
 menu='application-menu open-menu',more='overflow-menu view-more-horizontal',morev='view-more overflow-menu-vertical',leaves='view-list-icons view-grid',vlist='view-list-details view-list-text',vtree='view-list-tree',vcompact='view-list-compact',split='view-split-left-right view-right-new view-left-new view-dual',splith='view-split-top-bottom',side='sidebar-show view-sidetree view-left-close sidebar-expand-left sidebar-collapse-left sidebar-expand sidebar-collapse',sider='view-right-close sidebar-expand-right sidebar-collapse-right documentinfo',
 search='edit-find search system-search',docnew='document-new',openf='document-open document-open-folder folder-open-action',save='document-save',saveas='document-save-as',clock='document-open-recent view-history shallow-history',copy='edit-copy',cut='edit-cut',clip='edit-paste',trash='edit-delete user-trash-action albumfolder-user-trash edit-delete-remove',undo='edit-undo edit-reset document-revert',redo='edit-redo',clear='edit-clear edit-clear-locationbar-rtl edit-clear-locationbar-ltr edit-clear-all edit-clear-history edit-clear-list',pencil='document-edit edit-entry edit-rename-old',rename='edit-rename',cards='edit-select-all',gear='configure',sliders='settings-configure configure-toolbars adjustlevels configure-shortcuts-old',keyboard='configure-shortcuts',
 plus='list-add add',minus='list-remove remove',cross='dialog-close window-close tab-close dialog-cancel edit-none',check='dialog-ok dialog-ok-apply checkmark',refresh='view-refresh reload',help='help-contents help-about-old help-contextual help-whatsthis help-hint question',info='help-about documentinfo-old info',tabnew='tab-new tab-duplicate',window='window window-new window-duplicate',printer='document-print',eye='view-visible password-show-on view-preview document-preview',mail='mail-message mail-send mail-message-new',star='rating starred-symbolic-old',bookmark='bookmarks bookmark-new bookmark-add',lock='object-locked lock password-copy',unlock='object-unlocked unlock',link='edit-link insert-link',download='download browser-download',upload='upload cloud-upload',share='document-share emblem-shared',globe='internet-services link-globe',
 playtri='media-playback-start',pause='media-playback-pause',stop='media-playback-stop',next='media-skip-forward',prev='media-skip-backward',record='media-record',zin='zoom-in',zout='zoom-out',zfit='zoom-fit-best zoom-fit-page zoom-original zoom-fit-width',full='view-fullscreen',unfull='view-restore',pinup='window-pin pin',filter='view-filter',sort='view-sort view-sort-ascending view-sort-descending',terminalw='dialog-scripts akonadiconsole',term='run-build',code='code-context format-text-code',attach='mail-attachment',bold='format-text-bold',italic='format-text-italic',under='format-text-underline',font='format-font-size-more preferences-desktop-font-action',lines='format-justify-left',edges='select-rectangular',power='system-shutdown-action',flag='flag',warn='emblem-warning',pin='mark-location',chat='dialog-messages',people='system-users-action',person='user-identity im-user',puzzle='extension',brush='draw-brush',drop='color-management color-picker',layers='layer-visible-on',tasks='view-task view-calendar-tasks',calendar='view-calendar view-calendar-day view-calendar-month view-calendar-week',table='view-table-of-contents-ltr',chart='office-chart-line office-chart-bar',camera='camera-photo-action',winmove='transform-move',archive='archive-extract archive-insert archive-remove',spark='get-hot-new-stuff',bug='tools-report-bug',nodes='network-connect',image='insert-image',music='view-media-track')
def put(r,d,names,svg):
    if isinstance(names,str): names=[names]
    os.makedirs(f'{r}/{d}',exist_ok=True); a=names[0]; open(f'{r}/{d}/{a}.svg','w').write(svg)
    for b in names[1:]:
        q=f'{r}/{d}/{b}.svg'
        if not os.path.lexists(q): os.symlink(f'{a}.svg',q)
def nm(k): return [x.strip() for x in open(f'names/names-{k}.txt') if x.strip()]
def build(r,dark):
    shutil.rmtree(r,ignore_errors=True); p=ALL[('turkuaz',dark)]; cnt=0
    put(r,'places',['folder','stock_folder','inode-directory','folder_color'],folder(None,p)); put(r,'places','folder-open',folder(None,p,opened=True)); done={}
    for k,g in FOLD.items():
        nmz=f'folder-{k}'; 
        if g in done: put(r,'places',[done[g],nmz],folder(g,p))
        else: done[g]=nmz; put(r,'places',nmz,folder(g,p))
    for h,v in HUES.items(): put(r,'places',f'folder-{h}',folder(None,p,tint=ok(*v)))
    put(r,'places',['user-home','folder-home','go-home-color'],folder('home',p)); put(r,'places',['user-desktop','desktop','folder-desktop-2'],folder('display',p)); put(r,'places',['network-workgroup','network-server','folder-remote-smb'],folder('nodes',p)); put(r,'places','favorites',folder('star',p)); put(r,'places','library-music',folder('music',p))
    def bin_(full):
        s=rim(rr(14,20,36,38,(2,2,14,3)),rr(10,13,44,7,(5,1.5,1.5,1.5)))+P(rr(14,20,36,38,(2,2,14,3)),'Highlight')+P(rr(10,13,44,7,(5,1.5,1.5,1.5)),'Highlight')+P(rr(10,13,44,7,(5,1.5,1.5,1.5)),'#000000',.28)
        s+=''.join(P(rr(x,28,3.4,20,(1.7,.4,1.7,.4)),'HighlightedText',.85) for x in (23,30.3,37.6))
        if full: s=P('M17,14L22,3L33,6L38,2L46,14Z','#FFFFFF',.9)+P('M22,3L33,6L30,14H17Z','#000000',.14)+s
        return doc(64,s,p)
    put(r,'places','user-trash',bin_(False)); put(r,'places',['user-trash-full','trash-full'],bin_(True))
    mark=lambda c:P(ring(7,7,50,50,(26,5,26,5),9),c)
    put(r,'preferences',['yaprak-ayarlari'],pref('leaf2',p))
    put(r,'places',['start-here-kde','start-here','start-here-kde-plasma','start-here-branding','distributor-logo-yaprak','yaprak'],doc(64,mark('Accent'),p)); put(r,'places',['start-here-kde-symbolic','start-here-symbolic','start-here-kde-plasma-symbolic'],doc(64,mark('Text'),p))
    for ent in APPS.replace('\n','|').split('|'):
        a,g,c=ent.split(':'); g='archive' if g=='archive2' else g; names=a.split()
        if names[0]=='system-file-manager':
            b=ok(*TILE['teal']); s=P(rr(3,3,58,58,(25,5,25,5)),b)+P(rr(3,3,58,58,(25,5,25,5))+' '+rr(4.2,4.2,55.6,55.6,(23.8,3.8,23.8,3.8)),'#000000',.18)
            s+=P(rr(16,18,16,12,(5,1,0,0)),'#FFFFFF',.55)+P(rr(16,22,32,8,(0,1,0,0)),'#FFFFFF',.55)+P(rr(14,27,36,20,(2,9,2,9)),'#FFFFFF'); put(r,'apps',names,doc(64,s))
        else: put(r,'apps',names,tile(g,c))
    def each(kind,rules,fn,d):
        first={}; z=0
        for x in nm(kind):
            if x.endswith('-symbolic') or x.endswith('-rtl'): continue
            m=match(rules,x)
            if not m: continue
            if m in first: put(r,d,[first[m],x],fn(*m))
            else: first[m]=x; put(r,d,x,fn(*m))
            z+=1
        return z
    a=[each('preferences',PREF,lambda g:pref(g,p),'preferences'),each('categories',CAT,lambda g:pref(g,p),'categories'),each('devices',DEV,lambda g:pref(g,p),'devices'),each('mimetypes',MIME,lambda g,c:mime(g,c,dark),'mimetypes'),each('mimetypes',MIME,lambda g,c:mime16(c),'mimetypes16')]
    put(r,'preferences',['preferences-desktop','preferences','preferences-other','preferences-system-old'],pref('sliders',p))
    put(r,'preferences',['dialog-scripts-old','preferences-desktop-quick'],pref('spark',p))
    for x,g in (('dialog-information','info'),('dialog-warning','warn'),('dialog-error','error'),('dialog-question','help'),('dialog-password','key'),('dialog-positive','check')):
        c={'info':'cobalt','warn':'coral','error':'cherry','help':'violet','key':'ink','check':'moss'}[g]; put(r,'status',x,tile(g,c))
    put(r,'status',['data-information','security-high'],tile('info','cobalt'))
    # symbolic panel set
    T=lambda names,svg:put(r,'tray',[y for x in names.split() for y in (x,x+'-symbolic')],svg)
    T('audio-volume-high audio-on',tray('speaker',p)); T('audio-volume-medium',tray('speaker2',p)); T('audio-volume-low audio-ready',tray('speaker1',p)); T('audio-volume-muted audio-off',tray('mute',p)); T('audio-volume-high-warning',tray('speaker',p,c='NeutralText')); T('audio-volume-high-danger',tray('speaker',p,c='NegativeText'))
    T('microphone-sensitivity-high audio-input-microphone microphone-sensitivity-medium microphone-sensitivity-low',tray('mic',p)); T('microphone-sensitivity-muted audio-input-microphone-muted',tray('micoff',p))
    T('notifications notification-inactive notification-active preferences-desktop-notification-bell',tray('bell',p)); T('notifications-disabled notification-disabled',tray('belloff',p)); T('klipper edit-paste-tray clipboard',tray('clip',p))
    T('network-bluetooth bluetooth-active preferences-system-bluetooth-activated network-bluetooth-activated preferences-system-bluetooth',tray('bt',p)); T('bluetooth-inactive network-bluetooth-inactive bluetooth-disabled preferences-system-bluetooth-inactive network-bluetooth-disabled',tray('bt',p,slash(p),o=.55))
    T('network-wired network-wired-activated network-wired-available',tray('wired',p)); T('network-wired-disconnected network-wired-unavailable network-disconnect network-unavailable network-offline network-wired-offline',tray('wired',p,slash(p),o=.5)); T('network-wired-activated-locked network-wired-locked network-vpn',tray('wired',p,dot('Accent')))
    for x,g in (('100','wifi'),('80','wifi'),('75','wifi'),('60','wifi2'),('50','wifi2'),('40','wifi2'),('25','wifi1'),('20','wifi1')):
        full=glyph('wifi',1,1,20/24,'Text',2,.32); T(f'network-wireless-{x} network-wireless-connected-{x}',doc(22,full+glyph(g,1,1,20/24,'Text',2),p)); T(f'network-wireless-{x}-locked network-wireless-connected-{x}-locked',doc(22,full+glyph(g,1,1,20/24,'Text',2)+dot('Accent'),p))
    T('network-wireless network-wireless-signal-excellent network-wireless-signal-good network-wireless-hotspot network-wireless-on',tray('wifi',p)); T('network-wireless-disconnected network-wireless-available network-wireless-0 network-wireless-connected-00 network-wireless-signal-none',tray('wifi',p,o=.38)); T('network-wireless-off network-wireless-unavailable',tray('wifi',p,slash(p),o=.5)); T('network-flightmode-on flightmode-on airplane-mode',tray('plane',p))
    for v in range(0,101,10):
        for ch in (False,True):
            for pr in (None,'balanced','performance','powersave'):
                x=f'battery-{v:03}'+('-charging' if ch else '')+(f'-profile-{pr}' if pr else ''); T(x,battery(v,ch,p,pr))
    for x,v in (('empty',0),('caution',10),('low',20),('good',60),('full',100)): T(f'battery-{x}',battery(v,False,p)); T(f'battery-{x}-charging',battery(v,True,p))
    T('battery-missing battery-profile-balanced',battery(0,False,p)); T('battery-profile-performance',battery(0,False,p,'performance')); T('battery-profile-powersave',battery(0,False,p,'powersave'))
    T('video-display-brightness brightness-high display-brightness',tray('sun',p)); T('redshift-status-on redshift-status-day',tray('moon',p)); T('redshift-status-off',tray('moon',p,o=.5)); T('camera-on camera-ready',tray('camera',p)); T('camera-off',tray('camera',p,slash(p),o=.5)); T('device-notifier media-removable drive-removable-media-usb',tray('usb',p)); T('kdeconnect-tray kdeconnectindicatordark kdeconnect-tray-on',tray('phone',p)); T('system-lock-screen',tray('lock',p)); T('system-log-out system-session-logout',tray('logout',p)); T('system-shutdown',tray('power',p)); T('system-reboot system-restart',tray('refresh',p)); T('system-suspend',tray('moon',p)); T('system-suspend-hibernate system-hibernate',tray('drop',p)); T('system-switch-user',tray('people',p)); T('system-search',tray('search',p)); T('update-low update-medium update-high update-none',tray('refresh',p)); T('media-optical-tray',tray('disc',p)); T('printer-tray',tray('printer',p)); T('input-keyboard input-keyboard-virtual input-keyboard-virtual-on',tray('keyboard',p)); T('input-keyboard-virtual-off',tray('keyboard',p,o=.5)); T('preferences-desktop-accessibility-tray',tray('access',p)); T('weather-clear',tray('sun',p)); T('weather-clear-night',tray('moon',p)); T('weather-clouds weather-many-clouds weather-overcast',tray('cloud',p)); T('user-desktop-tray',tray('display',p))
    def spin():
        s=''
        for k,o in enumerate((1,.62,.34,.16)): s+=f'<g transform="rotate({-90*k} 11 11)">'+P(rr(11.7,3.2,7,7,(5.2,.6,5.2,.6)),'Accent',o)+'</g>'
        return doc(22,s,p)
    T('process-working process-working-tray',spin())
    # small sidebar places keep the same drawing, only thinner
    S=lambda names,g:put(r,'places16',[y for x in names.split() for y in (x,x+'-symbolic')],tray(g,p))
    base=lambda g=None:doc(22,P(ring(2,6,18,13,(1.2,5,1.2,5),1.7),'Text')+P('M2,7V5.4A2.4,2.4 0 0 1 4.4,3H10V7Z','Text',.9)+(glyph(g,6.4,8.2,.40,'Text',2.8) if g else ''),p)
    put(r,'places16',['folder','folder-symbolic','folder-open','folder-open-symbolic','inode-directory'],base())
    S('user-home go-home','home'); S('user-desktop desktop folder-desktop','display'); S('user-trash user-trash-full','trash'); S('folder-documents','doc'); S('folder-download folder-downloads','download'); S('folder-music folder-sound','music'); S('folder-pictures folder-picture folder-images folder-image','image'); S('folder-videos folder-video','play'); S('folder-publicshare folder-public','people'); S('folder-templates','template'); S('folder-remote','globe'); S('folder-network network-workgroup','nodes'); S('network-server','server'); S('folder-root','shield'); S('folder-favorites favorites','star'); S('folder-bookmark','bookmark'); S('folder-cloud folder-gdrive folder-onedrive folder-dropbox folder-owncloud','cloud'); S('folder-development folder-script','code'); S('folder-git','branch'); S('folder-games','pad'); S('folder-recent folder-temp','clock'); S('folder-locked folder-encrypted','lock')
    S2=lambda names,g:put(r,'devices16',[y for x in names.split() for y in (x,x+'-symbolic')],tray(g,p))
    S2('drive-harddisk drive-harddisk-root drive-partition drive-multidisk drive drive-multipartition','drive'); S2('drive-removable-media drive-removable-media-usb drive-removable-media-usb-pendrive media-removable','usb'); S2('drive-harddisk-encrypted','lock'); S2('drive-optical media-optical media-optical-data media-optical-audio media-optical-video media-optical-recordable','disc'); S2('media-flash media-flash-sd-mmc media-flash-memory-stick','sd'); S2('computer monitor video-display','display'); S2('computer-laptop','laptop'); S2('smartphone phone','phone'); S2('camera-photo camera-web','camera'); S2('audio-headphones audio-headset','headphones'); S2('audio-card audio-speakers','speaker'); S2('input-mouse','mouse'); S2('input-gaming input-gamepad','pad'); S2('input-tablet','pen'); S2('input-touchpad','touchpad'); S2('printer','printer'); S2('network-wired','wired'); S2('network-wireless','wifi')
    for k,v in ACTIONS.items():
        if v: put(r,'actions',[y for x in v.split() for y in (x,x+'-symbolic')],doc(22,glyph(k,1.4,1.4,19.2/24,'Text',1.95),p))
    sec=[('actions','Actions',22,12,48,'Scalable'),('places','Places',64,28,512,'Scalable'),('apps','Applications',64,16,512,'Scalable'),('preferences','Applications',48,16,512,'Scalable'),('categories','Categories',48,16,512,'Scalable'),('devices','Devices',48,28,512,'Scalable'),('mimetypes','MimeTypes',64,20,512,'Scalable'),('mimetypes16','MimeTypes',16,8,19,'Scalable'),('status','Status',64,20,512,'Scalable'),('tray','Status',22,12,64,'Scalable'),('places16','Places',22,8,27,'Scalable'),('devices16','Devices',22,8,27,'Scalable')]
    t=f'''[Icon Theme]
Name={'Yaprak Night' if dark else 'Yaprak Day'}
Name[tr]={'Yaprak Gece' if dark else 'Yaprak Gündüz'}
Comment=Leaf-shaped icons; folders follow the accent color
Comment[tr]=Yaprak biçimli simgeler; klasörler vurgu rengini izler
Inherits={'breeze-dark,breeze' if dark else 'breeze'},hicolor
Example=folder
FollowsColorScheme=true
DisplayDepth=32
DesktopDefault=48
DesktopSizes=16,22,32,48,64,128,256
ToolbarDefault=22
ToolbarSizes=16,22,32,48
MainToolbarDefault=22
MainToolbarSizes=16,22,32,48
SmallDefault=16
SmallSizes=16,22,32,48
PanelDefault=48
PanelSizes=16,22,32,48,64,128,256
DialogDefault=32
DialogSizes=16,22,32,48,64,128,256
KDE-Extensions=.svg,.png
Directories={','.join([x[0] for x in sec]+[f'tiles/{z}' for z in TILES])}
ScaledDirectories={','.join(f'{x[0]}@{k}x' for x in sec for k in (2,3))}

'''
    for d,ctx,z,lo,hi,ty in sec:
        t+=f'[{d}]\nSize={z}\nContext={ctx}\nMinSize={lo}\nMaxSize={hi}\nType={ty}\n\n'
        for k in (2,3):
            t+=f'[{d}@{k}x]\nSize={z}\nScale={k}\nContext={ctx}\nMinSize={lo}\nMaxSize={hi}\nType={ty}\n\n'; os.symlink(d,f'{r}/{d}@{k}x')
    # filled on the user's computer by yaprak-tiles: icons of other applications, seated on a leaf
    for i,z in enumerate(TILES):
        lo=8 if i==0 else (TILES[i-1]+1); hi=512 if i==len(TILES)-1 else z
        t+=f'[tiles/{z}]\nSize={z}\nContext=Applications\nMinSize={lo}\nMaxSize={hi}\nType=Scalable\n\n'
    if dark: os.symlink('../yaprak/tiles',f'{r}/tiles')
    else:
        for z in TILES: os.makedirs(f'{r}/tiles/{z}',exist_ok=True)
    open(f'{r}/index.theme','w').write(t); tot=sum(len(q) for _,_,q in os.walk(r)); return a,tot
def write(out):
    for d,k in ((f'{out}/icons/yaprak',False),(f'{out}/icons/yaprak-gece',True)): print(os.path.basename(d),*build(d,k))
if __name__=='__main__': write(os.path.abspath('../dist/share'))
