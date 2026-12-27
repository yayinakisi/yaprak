# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
import os,sys,shutil
import schemes,gen_plasma,gen_deco,gen_union,svg
out=os.path.abspath('../dist/share'); 
if __name__=='__main__':
    parts=sys.argv[1:] or ["schemes","plasma","deco","union"]
    os.makedirs(out,exist_ok=True)
    if 'schemes' in parts: schemes.write(out)
    if 'plasma' in parts: gen_plasma.themes(out)
    if "deco" in parts:
        svg._ready.clear(); gen_deco.write(out); os.makedirs(f'{out}/yaprak/uret',exist_ok=True); svg.save_shadows(f'{out}/yaprak/uret/shadows.json')
    if "union" in parts: gen_union.write(out)
    print('ok',parts)
