# -*- coding: utf-8 -*-
"""Sonda 10: co nejlíp pozná, jestli ze střely bude gól (xG vs. jednoduché metriky)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.metrics import roc_auc_score
from pomucky import nacti, tisk

op = nacti()
y = op['goal']
dummy_typ = pd.get_dummies(op['shotType'], prefix='typ', drop_first=True, dtype=float)
dummy_sit = pd.get_dummies(op['situation'], prefix='sit', drop_first=True, dtype=float)

sady = {
    'xG (jako samostatná metrika)': None,
    'vzdálenost': op[['dist_m']],
    'vzdálenost + úhel': op[['dist_m', 'angle_deg']],
    'vzdálenost + úhel + minuta': op[['dist_m', 'angle_deg', 'minute']],
    '+ typ zakončení': pd.concat([op[['dist_m', 'angle_deg', 'minute']], dummy_typ], axis=1),
    '+ typ zakončení i situace': pd.concat([op[['dist_m', 'angle_deg', 'minute']], dummy_typ, dummy_sit], axis=1),
}
radek = []
for jmeno, X in sady.items():
    if X is None:
        radek.append({'proměnných': 1, 'AUC': round(roc_auc_score(y, op['xG']), 4),
                      'pseudo R2': np.nan, 'LLR p': np.nan})
        continue
    Xc = sm.add_constant(X)
    mod = sm.Logit(y, Xc).fit(disp=False)
    radek.append({'proměnných': X.shape[1], 'AUC': round(roc_auc_score(y, mod.predict(Xc)), 4),
                  'pseudo R2': round(mod.prsquared, 4), 'LLR p': float(mod.llr_pvalue)})
tisk(pd.DataFrame(radek, index=list(sady.keys())), '10 diskriminace gólu (bez penalt, n = %d)' % len(op))
