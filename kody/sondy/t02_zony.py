# -*- coding: utf-8 -*-
"""Sonda 02: konverze střel podle vzdálenosti od branky (hlavní tabulka doporučení)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import statsmodels.api as sm
from pomucky import agregat, logit_p, nacti, pridej_zony, tisk

op = pridej_zony(nacti())
t = agregat(op, 'zona', serad_podle='prum_vzdalenost_m')
t['podil_strel_pct'] = 100 * t.pocet / len(op)

mod = sm.Logit(op['goal'], sm.add_constant(op[['dist_m']])).fit(disp=False)
b0, b1 = float(mod.params['const']), float(mod.params['dist_m'])
t['P_gol_predik_pct'] = 100 * logit_p(b0, b1, t['prum_vzdalenost_m'])
tisk(t, '02 zóny podle vzdálenosti (bez penalt, n = %d)' % len(op),
     'logit P(gol) = %.3f %+.4f * vzdálenost, LLR p = %.5f' % (b0, b1, mod.llr_pvalue))
print('podíl střel > 16,5 m: %.1f %% | > 25 m: %.1f %% | <= 11 m: %.1f %%'
      % (100 * (op.dist_m > 16.5).mean(), 100 * (op.dist_m > 25).mean(), 100 * (op.dist_m <= 11).mean()))
