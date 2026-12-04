# -*- coding: utf-8 -*-
"""Sonda 08: standardní situace vs. otevřená hra (roh, přímý kop, standardka, penalta)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
from scipy import stats
from pomucky import agregat, nacti, tisk, wilson

vse = nacti(vrat_penality=True)
t = agregat(vse, 'situation', serad_podle='konverze_pct')
IS = []
for s in t.index:
    p = vse[vse.situation == s]
    lo, hi = wilson(p.goal.sum(), len(p))
    IS.append({'konverze_IS95_low': lo, 'konverze_IS95_high': hi})
tisk(t.join(pd.DataFrame(IS, index=t.index)), '08 situace (VČETNĚ penalt, kvůli srovnání)')

op = nacti()
for situ in ['FromCorner', 'SetPiece', 'DirectFreekick']:
    priz = (op.situation == situ)
    if priz.sum() >= 20:
        chi2, p, dof, _ = stats.chi2_contingency(pd.crosstab(priz, op.goal))
        print('  %-15s konverze %.1f %% vs zbytek %.1f %% | chi2 p = %.4f'
              % (situ, 100 * op[priz].goal.mean(), 100 * op[~priz].goal.mean(), p))
pen = vse[vse.situation == 'Penalty']
lo, hi = wilson(pen.goal.sum(), len(pen))
print('  Penalty: n = %d, gólů %d, konverze %.0f %% [%.0f; %.0f]'
      % (len(pen), pen.goal.sum(), 100 * pen.goal.mean(), lo, hi))
