# -*- coding: utf-8 -*-
"""Sonda 04: srovnání typů zakončení (pravá / levá / hlava), včetně intervalů spolehlivosti."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
from scipy import stats
from pomucky import TYPY_ZAKONCENI, agregat, nacti, tisk, wilson

op = nacti()
ty = op[op.shotType.isin(TYPY_ZAKONCENI)]
t = agregat(ty, 'shotType', serad_podle='konverze_pct')
IS = []
for typ in t.index:
    s = ty[ty.shotType == typ]
    lo, hi = wilson(s.goal.sum(), len(s))
    IS.append({'konverze_IS95_low': lo, 'konverze_IS95_high': hi})
tisk(t.join(pd.DataFrame(IS, index=t.index)), '04 zakončení (bez penalt, bez Unknown)')

chi2, p, dof, _ = stats.chi2_contingency(pd.crosstab(ty.shotType, ty.goal))
print('konverze x zakončení: chi2 = %.3f (df = %d), p = %.4f' % (chi2, dof, p))
for sloupec in ['xG', 'dist_m', 'angle_deg']:
    sk = [s[sloupec].values for _, s in ty.groupby('shotType')]
    F, pF = stats.f_oneway(*sk)
    H, pH = stats.kruskal(*sk)
    print('  %-10s ANOVA F=%.2f p=%.4f | Kruskal-Wallis H=%.2f p=%.4f' % (sloupec, F, pF, H, pH))
print()
for typ in TYPY_ZAKONCENI:
    a, b = ty[ty.shotType == typ].xG, ty[ty.shotType != typ].xG
    tstat, pt = stats.ttest_ind(a, b, equal_var=False)
    print('  one-vs-rest xG: %-10s %.4f vs %.4f, rozdil %+.4f, Welch p = %.4f'
          % (typ, a.mean(), b.mean(), a.mean() - b.mean(), pt))
ne, nohy = op[op.shotType == 'Unknown'], ty
tstat, pt = stats.ttest_ind(ne.xG, nohy.xG, equal_var=False)
print('  Unknown (n=%d) vs. nohy: rozdil xG %+.4f, Welch p = %.4f' % (len(ne), ne.xG.mean() - nohy.xG.mean(), pt))
