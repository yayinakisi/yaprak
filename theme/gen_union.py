# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""Application style for Union (KDE's CSS style engine, Qt Quick + Qt Widgets)."""
import os,re,shutil,json
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'union-base')   # Breeze (Union) 6.8, BSD-2-Clause
def write(out):
    r=f'{out}/union/css/styles/yaprak'; r=f'{out}/{DEST}'; shutil.rmtree(r,ignore_errors=True); shutil.copytree(SRC,r)
    here=os.path.dirname(os.path.abspath(__file__))
    for f in os.listdir(f'{here}/union-yaprak/css'): shutil.copy(f'{here}/union-yaprak/css/{f}',f'{r}/contents/css/{f}')
    for f in os.listdir(f'{here}/union-yaprak/images'): shutil.copy(f'{here}/union-yaprak/images/{f}',f'{r}/contents/images/{f}')
    json.dump({'input-type':'css','input-version':1,'name':'Yaprak','description':'Leaf-shaped controls that turn when they are on.','version':'1.2','license':'BSD-2-Clause','authors':['Muse','Arjen Hiemstra (Breeze base)','Akseli Lahtinen (Breeze base)']},open(f'{r}/metadata.json','w'),indent=1,ensure_ascii=False)
DEST='union/styles/yaprak'
