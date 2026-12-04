# -*- coding: utf-8 -*-
"""Sonda 07: jaká akce bezprostředně před střelou končí nejlepší (a nejhorší) šancí."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
from scipy import stats
from pomucky import agregat, nacti, tisk, wilson

PRAH_N = 20
op = nacti()
t = agregat(op, 'lastAction', serad_podle='konverze_pct')
t['prah_n'] = t.pocet >= PRAH_N
tisk(t, '07 akce před střelou (bez penalt)')

viditelna = t[t.prah_n]
IS = []
for akce in viditelna.index:
    s = op[op.lastAction == akce]
    lo, hi = wilson(s.goal.sum(), len(s))
    IS.append({'konverze_IS95_low': lo, 'konverze_IS95_high': hi})
tisk(viditelna.join(pd.DataFrame(IS, index=viditelna.index))[['pocet', 'goly', 'konverze_pct', 'konverze_IS95_low',
                                                              'konverze_IS95_high', 'prum_xG', 'goly_na_xG']],
     '07b jen akce s n >= %d, s 95%% IS konverze' % PRAH_N)

radek = []
for akce in viditelna.index:
    priz = (op.lastAction == akce)
    chi2, p, dof, _ = stats.chi2_contingency(pd.crosstab(priz, op.goal))
    radek.append({'akce': akce, 'konverze %': round(100 * op[priz].goal.mean(), 2),
                  'zbytek %': round(100 * op[~priz].goal.mean(), 2), 'chi2 p': round(p, 4)})
tisk(pd.DataFrame(radek).set_index('akce'), '07c každá akce vs. zbytek (chi2)')
