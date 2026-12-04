# -*- coding: utf-8 -*-
"""Sonda 03: na jaké vzdálenosti klesá šance na gól pod užitečné meze (prahy pro trenéra)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
import statsmodels.api as sm
from pomucky import logit_p, nacti, tisk

op = nacti()
radek = []
for jmeno, prom in [('vzdálenost', ['dist_m']), ('vzdálenost + úhel', ['dist_m', 'angle_deg'])]:
    mod = sm.Logit(op['goal'], sm.add_constant(op[prom])).fit(disp=False)
    b0, b1 = float(mod.params['const']), float(mod.params['dist_m'])
    d = np.linspace(2, 40, 381)
    p = logit_p(b0, b1, d)
    r = {'model': jmeno, 'OR_za_1_m': round(float(np.exp(b1)), 4),
         'p_vzdalenost': round(float(mod.pvalues['dist_m']), 4)}
    if len(prom) > 1:
        r['OR_za_1_stupen'] = round(float(np.exp(mod.params['angle_deg'])), 4)
        r['p_uhel'] = round(float(mod.pvalues['angle_deg']), 4)
    for hl in [0.30, 0.20, 0.15, 0.10, 0.05]:
        r['vzd_P_' + str(int(100 * hl)) + 'pct'] = round(float(np.interp(-hl, -p, d)), 1) if p.max() >= hl else np.nan
    radek.append(r)
tisk(pd.DataFrame(radek).set_index('model'), '03 prahy pravděpodobnosti gólu (bez penalt)')

mod = sm.Logit(op['goal'], sm.add_constant(op[['dist_m']])).fit(disp=False)
profil = pd.DataFrame({'vzdalenost_m': [4, 6, 8, 10, 12, 14, 16.5, 20, 25, 30]})
profil['P_gol_pct'] = (100 * logit_p(float(mod.params['const']), float(mod.params['dist_m']),
                                     profil['vzdalenost_m'])).round(1)
tisk(profil.set_index('vzdalenost_m').T, '03b profil šance na gól podle vzdálenosti')
