# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""Leaf shapes for GTK 3 and GTK 4 applications (GIMP, Inkscape, GNOME apps…).
The colors come from KDE itself (colors.css); this file only adds Yaprak's shapes and states on top of whatever
theme an application uses, so nothing breaks when an application brings its own."""
import os
A='@theme_selected_bg_color_breeze'; AT='@theme_selected_fg_color_breeze'; TEXT='@theme_fg_color_breeze'
def leaf(R,r,flip=False): return f'{r}px {R}px {r}px {R}px' if flip else f'{R}px {r}px {R}px {r}px'
B,F=leaf(9,2),leaf(9,2,True); S,SF=leaf(5,1),leaf(5,1,True)
def css(v):
    g4=v==4; C=' > ' if g4 else ' '
    active='button:active, button:checked'
    t=f'''/*
 * SPDX-FileCopyrightText: 2026 Muse
 * SPDX-License-Identifier: GPL-2.0-or-later
 * Yaprak shapes for GTK {v}. Written by `yaprak`; switch it off with `yaprak gtk off`.
 */

/* ---- buttons: a leaf that turns to the other diagonal when pressed or on ---- */
button {{ border-radius: {B}; }}
{active} {{ border-radius: {F}; }}
button.circular, button.round {{ border-radius: 9999px; }}
button:checked {{ background-image: none; background-color: alpha({A}, 0.34); }}
button.suggested-action:not(:disabled) {{ background-image: none; background-color: {A}; color: {AT}; }}
spinbutton button, spinbutton button:active, treeview.view header button, columnview header button {{ border-radius: 0; }}

/* joined buttons share one leaf */
.linked:not(.vertical) > button:not(:first-child):not(:last-child), .linked:not(.vertical) > combobox:not(:first-child):not(:last-child) button {{ border-radius: 0; }}
.linked:not(.vertical) > button:first-child:not(:last-child), .linked:not(.vertical) > combobox:first-child:not(:last-child) button {{ border-radius: 9px 0 0 2px; }}
.linked:not(.vertical) > button:last-child:not(:first-child), .linked:not(.vertical) > combobox:last-child:not(:first-child) button {{ border-radius: 0 2px 9px 0; }}
.linked.vertical > button:not(:first-child):not(:last-child) {{ border-radius: 0; }}
.linked.vertical > button:first-child:not(:last-child) {{ border-radius: 9px 2px 0 0; }}
.linked.vertical > button:last-child:not(:first-child) {{ border-radius: 0 0 9px 2px; }}

/* ---- places to write stay plain sheets ---- */
entry, textview border {{ border-radius: 3px; }}
.linked:not(.vertical) > entry:first-child:not(:last-child) {{ border-radius: 3px 0 0 3px; }}
.linked:not(.vertical) > entry:last-child:not(:first-child) {{ border-radius: 0 3px 3px 0; }}
.linked:not(.vertical) > entry:not(:first-child):not(:last-child) {{ border-radius: 0; }}

/* ---- check boxes and switches ---- */
check {{ border-radius: {S}; }}
check:checked, check:indeterminate {{ border-radius: {SF}; }}
check:checked:not(:disabled), check:indeterminate:not(:disabled), radio:checked:not(:disabled), radio:indeterminate:not(:disabled) {{
    background-image: none; background-color: {A}; border-color: {A}; color: {AT}; box-shadow: none; }}
switch {{ border-radius: {leaf(10,3)}; }}
switch:not(:disabled) {{ background-image: none; background-color: alpha({TEXT}, 0.16); border: 1px solid alpha({TEXT}, 0.45); box-shadow: none; }}
switch{C}slider {{ border-radius: {leaf(7,2)}; }}
switch:not(:disabled){C}slider {{ min-width: 14px; min-height: 14px; margin: 2px; background-image: none; background-color: alpha({TEXT}, 0.75); border: none; box-shadow: none; }}
switch:checked {{ border-radius: {leaf(10,3,True)}; }}
switch:checked:not(:disabled) {{ background-color: {A}; border-color: {A}; color: {AT}; }}
switch:checked{C}slider {{ border-radius: {leaf(7,2,True)}; }}
switch:checked:not(:disabled){C}slider {{ background-color: {AT}; }}

/* ---- sliders and progress ---- */
scale slider {{ border-radius: {leaf(8,2)}; }}
scale slider:active {{ border-radius: {leaf(8,2,True)}; }}
scale trough, scale highlight, scale fill, progressbar trough, progressbar progress, levelbar trough, levelbar block {{ border-radius: {leaf(3,1)}; }}

/* ---- tabs ---- */
notebook > header tab {{ border-radius: {B}; border-color: transparent; background-image: none; background-color: transparent; box-shadow: none; margin: 1px; }}
notebook > header tab:hover {{ background-color: alpha({TEXT}, 0.09); }}
notebook > header tab:checked {{ border-radius: {F}; background-color: alpha({A}, 0.34); }}

/* ---- menus, bubbles, lists ---- */
{'popover > contents, popover.background > contents' if g4 else 'popover, popover.background, menu, .menu, .context-menu'} {{ border-radius: {leaf(12,3)}; }}
{'modelbutton' if g4 else 'menuitem, modelbutton.flat, modelbutton'} {{ border-radius: {leaf(7,2)}; }}
{'modelbutton:hover, modelbutton:selected' if g4 else 'menuitem:hover, modelbutton.flat:hover, modelbutton:hover'} {{ border-radius: {leaf(7,2,True)}; }}
tooltip, tooltip.background {{ border-radius: {leaf(8,2)}; }}
placessidebar row:selected, .navigation-sidebar{' >' if g4 else ''} row:selected {{ border-radius: {leaf(8,2,True)}; }}

/* ---- windows that draw their own title bar ---- */
'''
    if g4: t+='''window.csd:not(.maximized):not(.fullscreen):not(.tiled), window.csd:not(.maximized):not(.fullscreen):not(.tiled) > headerbar.titlebar { border-top-left-radius: 16px; border-top-right-radius: 3px; }
'''
    else: t+='''decoration { border-radius: 16px 3px 0 0; }
window.csd:not(.maximized):not(.fullscreen):not(.tiled) > .titlebar, window.csd:not(.maximized):not(.fullscreen):not(.tiled) > .titlebar headerbar:first-child { border-radius: 16px 3px 0 0; }
.maximized decoration, .fullscreen decoration, .tiled decoration, decoration:backdrop.maximized { border-radius: 0; }
'''
    return t
if __name__=='__main__':
    o=os.path.abspath('../dist/share/yaprak'); os.makedirs(o,exist_ok=True)
    for v in (3,4): open(f'{o}/gtk-{v}.0.css','w').write(css(v))
