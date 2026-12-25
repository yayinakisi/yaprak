# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""Palette data for the drawings on the System Settings page (kcm/ui/Renkler.js)."""
import json, os
from palette import ALL, FAMILY
KEYS = dict(vurgu='accent', ustu='onaccent', zemin='view', pencere='window', baslik='header', yazi='ink', cizgi='line')
def write(path):
    pick = lambda p: {k: p[v] for k, v in KEYS.items()}
    data = [dict(id=f, ad=ALL[(f, False)]['en'], gunduz=pick(ALL[(f, False)]), gece=pick(ALL[(f, True)])) for f in FAMILY]
    open(path, 'w').write('// Generated from theme/palette.py by theme/gen_kcm.py\n.pragma library\nvar liste = ' + json.dumps(data, ensure_ascii=False, indent=1) + ';\n')
if __name__ == '__main__': write(os.path.abspath('../kcm/ui/Renkler.js'))
