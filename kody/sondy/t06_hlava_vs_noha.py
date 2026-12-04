# -*- coding: utf-8 -*-
"""Sonda 06: hlava vs. noha ve stejné vzdálenosti (kolik xG „stojí" zakončení hlavou)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest
from pomucky import TYPY_ZAKONCENI, nacti, tisk

op = nacti()
ty = op[op.shotType.isin(TYPY_ZAKONCENI)]
radek = []
for lbl, mask in [('do 8 m', ty.dist_m < 8), ('8-11 m', (ty.dist_m >= 8) & (ty.dist_m < 11)),
                  ('11-16,5 m', (ty.dist_m >= 11) & (ty.dist_m < 16.5)), ('nad 16,5 m', ty.dist_m >= 16.5)]:
    p = ty[mask]
    h, n = p[p.shotType == 'Head'], p[p.shotType != 'Head']
    if len(h) < 3 or len(n) < 3:
        continue
    tstat, pt = stats.ttest_ind(h.xG, n.xG, equal_var=False)
    radek.append({'pásmo': lbl, 'n hlava': len(h), 'průměr xG hlava': h.xG.mean(),
                  'n noha': len(n), 'průměr xG noha': n.xG.mean(),
                  'rozdíl': h.xG.mean() - n.xG.mean(), 'poměr': h.xG.mean() / n.xG.mean(),
                  'Welch p': pt})
tisk(pd.DataFrame(radek).set_index('pásmo'), '06 hlava vs. noha při stejné vzdálenosti')

h, n = ty[ty.shotType == 'Head'], ty[ty.shotType != 'Head']
z, pz = proportions_ztest([int(h.goal.sum()), int(n.goal.sum())], [len(h), len(n)])
tisk(pd.DataFrame({'hlava': [len(h), int(h.goal.sum()), round(100 * h.goal.mean(), 2), round(h.goal.sum() / h.xG.sum(), 3)],
                   'noha+ostatní': [len(n), int(n.goal.sum()), round(100 * n.goal.mean(), 2), round(n.goal.sum() / n.xG.sum(), 3)]},
                  index=['počet střel', 'góly', 'konverze %', 'góly na 1 xG']).T,
     '06b proměňování šancí: hlava vs. zbytek',
     'dvouvýběrový test proporcí z = %.2f, p = %.4f' % (z, pz))
