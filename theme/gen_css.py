# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
# writes yaprak.css; a tiny generator keeps the two leaf orientations consistent
def leaf(a,b,flip=False):
    tl,tr=(b,a) if flip else (a,b)
    return f"border-top-left-radius: {tl}; border-top-right-radius: {tr}; border-bottom-right-radius: {tl}; border-bottom-left-radius: {tr};"
B,T='var(--leaf)','var(--tip)'
L=leaf(B,T); F=leaf(B,T,True)
css=f'''/*
 * SPDX-License-Identifier: BSD-2-Clause
 * Yaprak: things you act on are leaves (two round corners on one diagonal);
 * when they are pressed, checked or selected the leaf turns to the other diagonal.
 * Places you write or read in stay plain sheets with crisp corners.
 */
:root {{
    --leaf: 10px;
    --tip: 2px;
    --leaf-small: 6px;
    --tip-small: 1px;
    --sheet: 3px;
    --corner-radius: 3px;

    --soft: modify-color(var(--window-text-color) set-alpha 0.09);
    --soft-strong: modify-color(var(--window-text-color) set-alpha 0.17);
    --tint: modify-color(var(--highlight-color) set-alpha 0.20);
    --tint-strong: modify-color(var(--highlight-color) set-alpha 0.32);

    --file-selection: custom-color("kcolorscheme", "active", "selection", "background", "alternate");
    --rest-color: mix(var(--window-background-color), var(--highlight-color), 0.26);
    --focus-outline-alpha: 0.55;
    --button-shadow: none;
    --menu-item-width: 170px;
    --popup-shadow-size: 24px;
}}

/* ---- buttons -------------------------------------------------------- */
button, toolbutton, combobox, delaybutton, roundbutton, toolbutton.raised {{
    {L}
    box-shadow: none;
    &:hovered {{ {L} }}
    &:visual-focus {{ {L} }}
    &:pressed {{ {F} }}
    &:checked {{ {F} }}
}}
button, delaybutton, roundbutton, combobox, toolbutton.raised {{
    padding-left: 12px;
    padding-right: 12px;
    &:checked {{
        color: var(--view-background-color);
        background-color: var(--window-text-color);
        border-color: var(--window-text-color);
    }}
    &:pressed {{
        background-color: var(--button-active-highlight-color);
        border-color: var(--highlight-color);
    }}
}}
button[display="icon-only"], toolbutton.raised[display="icon-only"], roundbutton[display="icon-only"] {{
    padding-left: var(--button-padding);
    padding-right: var(--button-padding);
}}
toolbutton, button.flat, combobox.flat, roundbutton.flat {{
    padding: var(--medium-spacing) var(--medium-spacing);
    &:hovered {{ border: none; background-color: var(--soft); {L} }}
    &:visual-focus {{ border: 1px solid var(--highlight-color); {L} }}
    &:pressed {{ border: none; background-color: var(--soft-strong); {F} }}
    &:checked {{ border: none; background-color: var(--soft-strong); {F} }}
    toolbar.header &:checked, applicationheader &:checked {{ border: none; background-color: var(--soft-strong); {F} }}
    toolbar.header &:pressed, applicationheader &:pressed {{ background-color: var(--soft-strong); }}
    &.menu-open {{ border: none; background-color: var(--soft-strong); {F} }}
    &:disabled {{ border: none; background: none; }}
}}
button.menu-open, combobox.menu-open {{ {F} }}
combobox.editable, combobox.flat.editable {{ border-radius: var(--sheet); }}
popup.combobox {{ {leaf('12px','2px')} }}
delaybutton > fill {{ {L} }}

/* ---- tabs: each tab is a leaf; the open one turns ---------------------- */
tabbar, tabbar.immutable {{
    spacing: 2px;
    background-color: transparent;
    &[direction="top"], &[direction="bottom"], &[direction="left"], &[direction="right"] {{ border: none; }}
}}
tabbutton {{
    height: 22px;
    padding: 7px;
    spacing: 6px;
    color: var(--window-text-color);
    background-color: transparent;
    {L}
    &[direction="top"], &[direction="bottom"], &[direction="left"], &[direction="right"] {{
        border: none; {L}
        &.first {{ {L} }}
        &.last {{ {L} }}
    }}
    &:hovered {{ color: var(--window-text-color); background-color: var(--soft); }}
    &:pressed {{ color: var(--window-text-color); background-color: var(--soft-strong); }}
    &:checked, &:highlighted {{
        color: var(--highlight-text-color);
        background-color: var(--highlight-color);
        &[direction="top"], &[direction="bottom"], &[direction="left"], &[direction="right"] {{
            border: none; {F}
            &.first {{ {F} }}
            &.last {{ {F} }}
        }}
    }}
    &:disabled {{ background-color: transparent; color: var(--button-disabled-text-color); }}
    & > closebutton {{
        &:hovered, &:pressed {{ {leaf('5px','1px')} }}
    }}
    &:checked > closebutton, &:highlighted > closebutton {{ color: var(--highlight-text-color); icon-color: var(--highlight-text-color); }}
}}
tabbutton.immutable {{
    border: none;
    background-color: transparent;
    {L}
    &[direction="top"], &[direction="bottom"], &[direction="left"], &[direction="right"] {{ border: none; {L}
        &:checked {{ border: none; {F} }} }}
    &:checked, &:highlighted {{ color: var(--highlight-text-color); background-color: var(--highlight-color); {F} }}
}}
tabwidget {{ border-radius: var(--sheet); }}

/* ---- list and grid items ------------------------------------------------ */
itemdelegate, checkdelegate, radiodelegate, switchdelegate, swipedelegate, itemviewitem {{
    {L}
    &:hovered {{ border: none; background-color: var(--soft); {L} }}
    &:active-focus {{ border: 1px solid var(--highlight-color); background-color: transparent; outline: none; {L} }}
    &:pressed, &:highlighted, &:highlighted:active-focus, &:highlighted:hovered {{ border: none; outline: none; background-color: var(--highlight-color); color: var(--highlight-text-color); {F} }}
    &.inside-list.hover-enabled {{
        &:hovered, &:active-focus {{ {L} }}
        &:pressed, &:highlighted, &:highlighted:active-focus, &:highlighted:hovered {{ {F} }}
    }}
    &.inside-table, &.inside-list {{
        &:pressed, &:highlighted {{ {F} }}
    }}
    &:disabled {{ background-color: transparent; }}
}}
itemviewitem {{
    &[position="invalid"] {{ border-radius: 0px; }}
    &[position="beginning"] {{ {L} border-top-right-radius: 0px; border-bottom-right-radius: 0px;
        &:pressed, &:highlighted {{ {F} border-top-right-radius: 0px; border-bottom-right-radius: 0px; }} }}
    &[position="middle"] {{ border-radius: 0px;
        &:pressed, &:highlighted, &:hovered {{ border-radius: 0px; }} }}
    &[position="end"] {{ {L} border-top-left-radius: 0px; border-bottom-left-radius: 0px;
        &:pressed, &:highlighted {{ {F} border-top-left-radius: 0px; border-bottom-left-radius: 0px; }} }}
}}
/* Qt Widgets lists: Union paints the palette's highlight over the background, so a scheme-colored mask is laid on top.
 * Without focus a selection is a quiet tint, because KDE's delegates (Places, for one) then write in normal text. */
itemviewitem.inside-list:highlighted {{
    width: 2400px; height: 80px;
    color: var(--window-text-color);
    background-image: url("../images/fill.svg") mask var(--rest-color);
}}
itemviewitem.inside-list:highlighted:active-focus {{
    width: 2400px; height: 80px;
    color: var(--highlight-text-color);
    background-image: url("../images/fill.svg") mask var(--highlight-color);
}}
popup.combobox itemviewitem.inside-list:highlighted, itemviewitem.combobox:highlighted {{ color: var(--highlight-text-color); background-image: url("../images/fill.svg") mask var(--highlight-color); }}
graphicsview itemviewitem {{
    {leaf('12px','2px')}
    &:hovered {{ background-color: var(--soft); {leaf('12px','2px')} }}
    &:highlighted {{ background-color: var(--file-selection); border: none; {leaf('12px','2px',True)} }}
}}
graphicsview focusframe {{ {leaf('12px','2px')} &:highlighted {{ {leaf('12px','2px',True)} }} }}
treeviewdelegate, tableviewdelegate {{
    &:hovered, &:active-focus {{ border: none; background-color: var(--soft); }}
    &:highlighted, &.selected {{ border: none; }}
}}
rubberband {{ {leaf('8px','1px')} }}

/* ---- places to write ------------------------------------------------------ */
textfield, textarea, spinbox, searchfield {{ border-radius: var(--sheet); }}
spinbox > indicator {{
    border: none;
    &.decrease, &.increase {{ border: none; {leaf('6px','1px')} }}
    &:hovered {{ border: none; background-color: var(--soft); height: var(--small-element-size); margin-top: 6px; margin-bottom: 6px; }}
    &:pressed {{ border: none; background-color: var(--tint-strong); height: var(--small-element-size); margin-top: 6px; margin-bottom: 6px;
        &.decrease, &.increase {{ border: none; {leaf('6px','1px',True)} }} }}
}}

/* ---- check, radio, switch ---------------------------------------------------- */
checkbox, checkdelegate, menuitem {{
    & > indicator {{ {leaf('var(--leaf-small)','var(--tip-small)')} background-color: var(--view-background-color); }}
    &:checked > indicator {{
        {leaf('var(--leaf-small)','var(--tip-small)',True)}
        background-color: var(--highlight-color); border-color: var(--highlight-text-color);
        background-image: url("../images/checkmark.svg") mask var(--highlight-text-color);
    }}
    &.indeterminate > indicator {{
        background-color: var(--highlight-color); border-color: var(--highlight-text-color);
        background-image: url("../images/indeterminate.svg") mask var(--highlight-text-color);
    }}
    &:checked:disabled > indicator, &.indeterminate:disabled > indicator {{ background-color: var(--highlight-disabled-color); border-color: var(--window-disabled-border-color); }}
}}
radiobutton, radiodelegate, menuitem.exclusive {{
    & > indicator {{ border-radius: 8px; background-color: var(--view-background-color); }}
    &:checked > indicator {{
        border-radius: 8px;
        background-color: var(--highlight-color); border-color: var(--highlight-text-color);
        background-image: url("../images/radio.svg") mask var(--highlight-text-color);
    }}
    &:checked:disabled > indicator {{ background-color: var(--highlight-disabled-color); border-color: var(--window-disabled-border-color); }}
}}
switch, switchdelegate {{
    & > indicator {{
        width: 38px; height: 20px; {leaf('10px','3px')}
        background-color: modify-color(var(--window-text-color) set-alpha 0.16);
        border: 1px solid modify-color(var(--window-text-color) set-alpha 0.45);
        & > handle {{ width: 14px; height: 14px; margin: 3px; {leaf('7px','2px')} background-color: modify-color(var(--window-text-color) set-alpha 0.75); border: none; }}
    }}
    &:checked > indicator {{
        {leaf('10px','3px',True)} background-color: var(--highlight-color); border-color: var(--highlight-text-color);
        & > handle {{ {leaf('7px','2px',True)} background-color: var(--highlight-text-color); border: none; }}
    }}
    &:disabled > indicator {{ background-color: transparent; border-color: var(--window-disabled-border-color);
        & > handle {{ background-color: var(--window-disabled-border-color); border: none; }} }}
}}

/* ---- controls sitting on a selected (accent) row ------------------------------------
 * Everything that is drawn in accent or in faint window text would melt into the row. */
itemdelegate:highlighted, checkdelegate:highlighted, radiodelegate:highlighted, switchdelegate:highlighted, swipedelegate:highlighted, menuitem:hovered {{
    & toolbutton, & checkbox, & radiobutton, & switch, & label {{ color: var(--highlight-text-color); icon-color: var(--highlight-text-color); }}
    & progressbar {{ background-color: modify-color(var(--highlight-text-color) set-alpha 0.28); & > track, & > chunk {{ background-color: var(--highlight-text-color); }} }}
    & slider {{ background-color: modify-color(var(--highlight-text-color) set-alpha 0.28); & > fill {{ background-color: var(--highlight-text-color); }} & > handle {{ border-color: var(--highlight-text-color); }} }}
    /* off is an empty outline, on is a filled track: the two must differ even though the row is accent itself */
    & switch > indicator {{ background-color: transparent; border: 1.5px solid var(--highlight-text-color); & > handle {{ width: 13px; height: 13px; background-color: var(--highlight-text-color); }} }}
    & switch:checked > indicator {{ background-color: var(--highlight-text-color); & > handle {{ background-color: var(--highlight-color); }} }}
    & switch:disabled > indicator {{ background-color: transparent; border-color: modify-color(var(--highlight-text-color) set-alpha 0.4); & > handle {{ background-color: modify-color(var(--highlight-text-color) set-alpha 0.4); }} }}
}}
/* System Settings puts a switch flush against the end of a sidebar row, over the row's round corner */
itemdelegate switch {{ padding-left: 8px; padding-right: 10px; }}
checkdelegate:highlighted > indicator, itemdelegate:highlighted checkbox > indicator {{ background-color: modify-color(var(--highlight-text-color) set-alpha 0.14); border-color: var(--highlight-text-color); }}
radiodelegate:highlighted > indicator, itemdelegate:highlighted radiobutton > indicator {{ background-color: modify-color(var(--highlight-text-color) set-alpha 0.14); border-color: var(--highlight-text-color); }}
switchdelegate:highlighted > indicator {{ background-color: transparent; border: 1.5px solid var(--highlight-text-color); & > handle {{ background-color: var(--highlight-text-color); }} }}
switchdelegate:highlighted:checked > indicator {{ background-color: var(--highlight-text-color); border-color: var(--highlight-text-color); & > handle {{ background-color: var(--highlight-color); }} }}

/* ---- menus, tooltips, dialogs -------------------------------------------------- */
menu, popup {{ {leaf('14px','3px')} box-shadow: 0px 6px var(--popup-shadow-size) 0px rgba(0, 0, 0, 0.26); }}
menu {{ padding: 6px; }}
menuitem {{
    {L}
    padding-left: 8px; padding-right: 8px;
    &:hovered, &.with-submenu:highlighted {{ border: none; color: var(--highlight-text-color); background-color: var(--highlight-color); {F}
        shortcuttext {{ color: var(--highlight-text-color); }} }}
    &:pressed, &.with-submenu:pressed {{ border: none; {F} }}
    &:disabled {{ border: none; background: none; }}
}}
menubaritem {{ {leaf('7px','1px')}
    &:hovered {{ border: none; background-color: var(--soft); color: var(--window-text-color); {leaf('7px','1px')} }}
    &:pressed, &:highlighted, &.menu-open {{ border: none; {leaf('7px','1px',True)} }} }}
tooltip {{ {leaf('10px','2px')} }}
dialog {{ {leaf('18px','3px')} }}

/* ---- bars ------------------------------------------------------------------------- */
progressbar {{
    border: none; background-color: modify-color(var(--window-text-color) set-alpha 0.16); {leaf('4px','1px')}
    & > track, & > chunk {{ border: none; background-color: var(--highlight-color); {leaf('4px','1px')} }}
    &:disabled {{ & > track, & > chunk {{ background-color: var(--highlight-disabled-color); }} }}
}}
slider, rangeslider {{
    border: none; background-color: modify-color(var(--window-text-color) set-alpha 0.20); {leaf('3px','1px')}
    & > fill {{ border: none; background-color: var(--highlight-color); {leaf('3px','1px')} }}
    & > handle {{ width: 18px; height: 18px; {leaf('8px','2px')} background-color: var(--view-background-color); border: 2px solid var(--highlight-color);
        &:hovered {{ {leaf('8px','2px')} }}
        &:pressed {{ background-color: var(--highlight-color); {leaf('8px','2px',True)} }} }}
    &:disabled {{ border: none; & > fill {{ background-color: var(--highlight-disabled-color); }} & > handle {{ border: 2px solid var(--window-disabled-border-color); }} }}
}}
slider:pressed > handle, rangeslider > handle:pressed {{ background-color: var(--highlight-color); {leaf('8px','2px',True)} }}
scrollbar {{
    &.horizontal, &.vertical {{ border: none; }}
    & > handle {{ border: none; {leaf('4px','1px')} background-color: modify-color(var(--window-text-color) set-alpha 0.32);
        &:hovered {{ border: none; background-color: modify-color(var(--window-text-color) set-alpha 0.55); }}
        &:pressed {{ border: none; background-color: var(--highlight-color); {leaf('4px','1px',True)} }}
        &:disabled {{ border: none; background-color: transparent; }} }}
    &.noninteractive > handle {{ border: none; background-color: modify-color(var(--window-text-color) set-alpha 0.32); }}
}}

/* ---- Kirigami --------------------------------------------------------------------- */
card {{ {leaf('16px','3px')} box-shadow: none; &:pressed {{ {leaf('16px','3px',True)} }} }}
chip {{ {leaf('9px','2px')} &:checked {{ {leaf('9px','2px',True)} color: var(--window-text-color); background-color: var(--tint-strong); border-color: var(--highlight-color); }} }}
scrollview:visual-focus {{ border: none; }}
inlinemessage {{ {leaf('12px','2px')} &[position="header"], &[position="footer"] {{ border-radius: 0px; }} }}
navigationtabbutton {{ {L} &:hovered {{ background-color: var(--soft); }} &:checked {{ border: none; color: var(--highlight-text-color); background-color: var(--highlight-color); {F} }} }}
frame, groupbox, framemenu, framewindow {{ border-radius: var(--sheet); }}
groupbox {{ {leaf('12px','2px')} }}
'''
open('union-yaprak/css/yaprak.css','w').write(css)
