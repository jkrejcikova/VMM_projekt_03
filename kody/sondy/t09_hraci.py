# -*- coding: utf-8 -*-
"""Sonda 09: individuální profil střelců (výběr pozic vs. kvalita zakončení)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scipy import stats
from pomucky import agregat, nacti, tisk

PRAH_N = 8
op = nacti()
t = agregat(op, 'player', serad_podle='konverze_pct')
t['podil_na_strelach_pct'] = 100 * t.pocet / len(op)
viditelni = t[t.pocet >= PRAH_N].copy()
tisk(viditelni, '09 střelci s n >= %d (bez penalt)' % PRAH_N)

sk = [s['xG'].values for _, s in op.groupby('player') if len(s) >= PRAH_N]
H, p = stats.kruskal(*sk)
prum_d = op.dist_m.mean()
viditelni['odchylka_od_prumeru_m'] = viditelni.prum_vzdalenost_m - prum_d
tisk(viditelni[['pocet', 'prum_vzdalenost_m', 'odchylka_od_prumeru_m', 'prum_xG', 'konverze_pct', 'goly_na_xG']]
     .sort_values('odchylka_od_prumeru_m', ascending=False),
     '09b kdo střílí z dálky (průměr %.1f m)' % prum_d,
     'Kruskal-Wallis xG mezi viditelnými střelci: H = %.2f, p = %.4f' % (H, p))
