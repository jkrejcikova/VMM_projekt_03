# -*- coding: utf-8 -*-
"""Sonda 12: aritmetika přesunu střel z dálky dovnitř (za 100 střel) — POUZE ilustrativně.

Počítá se se stávajícími konverzemi zón; nezohledňuje reakci obrany ani to, že si tým nemůže
„objednat" stejné množství lepších pozic. Slouží jako odhad velikosti páky, ne jako předpověď.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
from pomucky import NAZVY_ZON, nacti, pridej_zony, tisk

op = pridej_zony(nacti())
t = op.groupby('zona', observed=False).agg(pocet=('goal', 'size'), goly=('goal', 'sum'))
t['konverze'] = t.goly / t.pocet
t['vaha'] = t.pocet / len(op)
stav = float((t.konverze * t.vaha).sum())

radek = [{'scénář': 'aktuální stav', 'góly za 100 střel': round(100 * stav, 2), 'změna': 0.0,
          'relativní změna %': 0.0}]
dalka = list(NAZVY_ZON[3:])
vnitr = list(NAZVY_ZON[:3])
for presun in [0.10, 0.20, 0.30, 0.50]:
    nova = t.vaha.copy()
    uvolnene = float(nova[dalka].sum()) * presun
    nova[dalka] = nova[dalka] * (1 - presun)
    pom = t.vaha[vnitr] / t.vaha[vnitr].sum()
    nova[vnitr] = nova[vnitr] + uvolnene * pom
    novy = float((t.konverze * nova).sum())
    radek.append({'scénář': 'přesun %.0f %% střel z dálky dovnitř' % (100 * presun),
                  'góly za 100 střel': round(100 * novy, 2),
                  'změna': round(100 * (novy - stav), 2),
                  'relativní změna %': round(100 * (novy / stav - 1), 1)})
tisk(pd.DataFrame(radek).set_index('scénář'), '12 ilustrace: posun výběru pozic (ne předpověď!)',
     'aktuálně %.2f gólu ze 100 střel; konverze zón: %s'
     % (100 * stav, {str(i): round(100 * v, 1) for i, v in t.konverze.items()}))
