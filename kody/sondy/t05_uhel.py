# -*- coding: utf-8 -*-
"""Sonda 05: střelecký úhel při STEJNÉ vzdálenosti (aby se nepletl s efektem vzdálenosti)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
import statsmodels.api as sm
from pomucky import agregat, nacti, tisk

op = nacti()
casti = []
for lbl, mask in [('do 8 m', op.dist_m < 8), ('8-16,5 m', (op.dist_m >= 8) & (op.dist_m < 16.5)),
                  ('16,5-25 m', (op.dist_m >= 16.5) & (op.dist_m < 25)), ('25+ m', op.dist_m >= 25)]:
    p = op[mask].copy()
    if len(p) < 40:
        continue
    p['uhel'] = pd.cut(p.angle_deg, [0, 15, 25, 400], labels=['do 15', '15-25', 'nad 25'])
    t = agregat(p, 'uhel')
    t['pasmo'] = lbl
    casti.append(t.reset_index())
tisk(pd.concat(casti).set_index(['pasmo', 'uhel']), '05 úhel branky při stejné vzdálenosti (bez penalt)')

mod = sm.Logit(op['goal'], sm.add_constant(op[['dist_m', 'angle_deg']])).fit(disp=False)
OR_uhel = float(np.exp(mod.params['angle_deg']))
p_uhel = float(mod.pvalues['angle_deg'])
print('při fixní vzdálenosti: OR za 1° = %.4f (p = %.4f), tedy za 10° %.2f×' % (OR_uhel, p_uhel, OR_uhel ** 10))

dummy = pd.get_dummies(op['shotType'], prefix='st', drop_first=True, dtype=float)
X = pd.concat([op[['dist_m', 'angle_deg']], dummy], axis=1)
mod2 = sm.Logit(op['goal'], sm.add_constant(X)).fit(disp=False)
tisk(mod2.summary2().tables[1], '05b logit: vzdálenost + úhel + typ zakončení')
