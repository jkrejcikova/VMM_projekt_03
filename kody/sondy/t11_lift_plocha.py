# -*- coding: utf-8 -*-
"""Sonda 11: mapa „xG za dané zakončení minus xG ostatních zakončení" (one-vs-rest lift).

Zajímá nás, KDE je daný typ zakončení v výhodě či nevýhodě — ne opakovaný gradient vzdálenosti.
Maskuje se místa bez dat (Kishův efektivní rozsah) a místa, kde není rozdíl prokazatelný
(|lift| > 1,96·SE). Výsledkem je i odpověď, jestli má mapa hlavových rozdílů vůbec co říct.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
from pomucky import TYPY_ZAKONCENI, jadrova_masa, mrizka, nacti, nw_plocha, tisk

H = 6.0
# opora = jádrová masa, stejně jako v 02_analyza.py
MIN_MASA_SKUPINA = 2.0
MIN_MASA_OSTATNI = 4.0
op = nacti()
ty = op[op.shotType.isin(TYPY_ZAKONCENI)]
xx, yy = mrizka(krok=1.0)
t0 = time.time()

radek = []
mapy = {}
for typ in TYPY_ZAKONCENI:
    a, b = ty[ty.shotType == typ], ty[ty.shotType != typ]
    ma, sa, _ = nw_plocha(a.x_m, a.y_m, a.xG, xx, yy, H)
    mb, sb, _ = nw_plocha(b.x_m, b.y_m, b.xG, xx, yy, H)
    na = jadrova_masa(a.x_m, a.y_m, xx, yy, H)
    nb = jadrova_masa(b.x_m, b.y_m, xx, yy, H)
    lift, se = ma - mb, (sa ** 2 + sb ** 2) ** 0.5
    podporano = (na >= MIN_MASA_SKUPINA) & (nb >= MIN_MASA_OSTATNI)
    vyznamne = podporano & (abs(lift) > 1.96 * se)
    mapy[typ] = (lift, se, podporano, vyznamne)
    radek.append({'n': len(a), 'podpořená plocha %': round(100 * podporano.mean(), 1),
                  'významná plocha %': round(100 * vyznamne.mean(), 2),
                  'významná + %': round(100 * (vyznamne & (lift > 0)).mean(), 2),
                  'významná - %': round(100 * (vyznamne & (lift < 0)).mean(), 2),
                  'max lift': round(float(pd.Series(lift[vyznamne]).max()), 3) if vyznamne.any() else float('nan'),
                  'min lift': round(float(pd.Series(lift[vyznamne]).min()), 3) if vyznamne.any() else float('nan')})
tisk(pd.DataFrame(radek, index=TYPY_ZAKONCENI),
     '11 lift plocha one-vs-rest (h = %.0f m, maskováno SE)' % H, 'čas %.1f s' % (time.time() - t0))

for typ in TYPY_ZAKONCENI:
    lift, se, podporano, vyznamne = mapy[typ]
    if not vyznamne.any():
        print('%-10s žádná významná oblast' % typ)
        continue
    body = __import__('numpy').argwhere(vyznamne)
    for j, i in body[::max(1, len(body) // 6)]:
        px, py = xx[j, i], yy[j, i]
        print('  %-10s lift %+0.3f (SE %.3f) @ %2.0f m od branky, %2.0f m od osy'
              % (typ, lift[j, i], se[j, i], ((105 - px) ** 2 + (34 - py) ** 2) ** 0.5, abs(py - 34)))
    print()
