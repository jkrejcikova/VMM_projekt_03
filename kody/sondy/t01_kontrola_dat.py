# -*- coding: utf-8 -*-
"""Sonda 01: z čeho data vlastně jsou (týmy, roky, domácí/venkov, nejčastější střelci)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
from pomucky import nacti, tisk

df = nacti(vrat_penality=True)
op = nacti()

tisk(pd.DataFrame({'hodnota': [len(df), len(op), int(df.goal.sum()), round(100 * df.goal.mean(), 2),
                               round(df.xG.sum(), 2), df.player.nunique(), df.h_team.nunique(),
                               '%s–%s' % (df.year.min(), df.year.max())]},
                  index=['střel celkem', 'střel bez penalt', 'gólů', 'konverze %', 'součet xG',
                         'počet střelců', 'počet domácích týmů', 'roky']),
     '01a rozsah dat')

tisk(pd.DataFrame({'počet týmů': [df.h_team.nunique(), df.a_team.nunique()],
                   'nejčastější': [df.h_team.value_counts().index[0], df.a_team.value_counts().index[0]]},
                  index=['domácí', 'hosté']), '01b týmy')

radek = []
for hrac in df.player.value_counts().head(6).index:
    s = df[df.player == hrac]
    radek.append({'střel': len(s), 'góly': int(s.goal.sum()),
                  'distincni_h_team': s.h_team.nunique(), 'roky': ','.join(map(str, sorted(s.year.unique())))})
tisk(pd.DataFrame(radek).set_index(pd.Index(df.player.value_counts().head(6).index, name='hráč')),
     '01c nejčastější střelci',
     'h_team je domácí tým zápasu, takže velké číslo je normální (hráč hraje i venku); '
     'pole player jsme proti externímu seznamu neověřovali')

tisk(pd.DataFrame({'střel': [len(op[op.h_a == 'h']), len(op[op.h_a == 'a'])],
                   'góly': [int(op[op.h_a == 'h'].goal.sum()), int(op[op.h_a == 'a'].goal.sum())],
                   'konverze %': [round(100 * op[op.h_a == 'h'].goal.mean(), 2),
                                  round(100 * op[op.h_a == 'a'].goal.mean(), 2)]},
                  index=['doma', 'venku']), '01d doma vs. venku')

tisk(pd.DataFrame({'hodnota': [int(op.goal.sum()), round(op.xG.sum(), 2), round(op.goal.sum() / op.xG.sum(), 3),
                               round(100 * (op.xG >= 0.10).mean(), 1),
                               round(100 * op[op.xG >= 0.10].goal.sum() / op.goal.sum(), 1)]},
                  index=['gólů bez penalt', 'součet xG', 'gólů na 1 xG (tým)',
                         'podíl střel s xG ≥ 0,10 (%)', 'podíl gólů z nich (%)']),
     '01e efektivita týmu')
