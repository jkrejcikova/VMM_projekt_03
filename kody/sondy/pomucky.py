# -*- coding: utf-8 -*-
"""
Společní pomocníci pro sondy t01–t12.

Každá sonda = jedna tabulka, spustitelná samostatně:
    python kody/sondy/t04_zakonceni.py
Sondy jsou dokladový materiál k doporučením, která generuje kody/02_analyza.py.
"""
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / 'data' / 'clean_shots.csv'

TYPY_ZAKONCENI = ['RightFoot', 'LeftFoot', 'Head']
PRAHY_ZON = [0.0, 5.5, 11.0, 16.5, 25.0, 1e9]
# Pásma jsou radiální vzdálenost od středu branky; jména polí jsou proto jen přibližná.
# Česká terminologie: malé vápno = brankové území (5,5 m), velké vápno = pokutové území (16,5 m).
NAZVY_ZON = ['0-5,5 m (male vapno)', '5,5-11 m (po penaltu)', '11-16,5 m (zbytek velkeho vapna)', '16,5-25 m', '25+ m']


def nacti(vrat_penality=False):
    """Načte vyčištěná data. Defaultně bez penalt = hra z otevřené hry."""
    df = pd.read_csv(DATA)
    if vrat_penality:
        return df
    return df[df['situation'] != 'Penalty'].copy()


def pridej_zony(df):
    out = df.copy()
    out['zona'] = pd.cut(out['dist_m'], bins=PRAHY_ZON, labels=NAZVY_ZON)
    return out


def tisk(tabulka, titulek, poznamka=''):
    print('=== %s ===' % titulek)
    with pd.option_context('display.width', 240):
        print(tabulka.round(3).to_string())
    if poznamka:
        print('  %s' % poznamka)
    print()


def agregat(df, klic, serad_podle=None):
    """Shodná agregace pro všechny tabulky: počet, góly, xG, konverze, góly/xG."""
    t = df.groupby(klic, observed=False).agg(
        pocet=('goal', 'size'),
        goly=('goal', 'sum'),
        xG_sum=('xG', 'sum'),
        prum_xG=('xG', 'mean'),
        prum_vzdalenost_m=('dist_m', 'mean'),
        prum_uhel_deg=('angle_deg', 'mean'),
    )
    t['konverze_pct'] = 100 * t.goly / t.pocet
    t['goly_na_xG'] = t.goly / t.xG_sum
    if serad_podle:
        t = t.sort_values(serad_podle, ascending=False)
    return t


def wilson(goly, pocet):
    import statsmodels.api as sm
    lo, hi = sm.stats.proportion_confint(int(goly), int(pocet), method='wilson')
    return 100 * lo, 100 * hi


def logit_p(b0, b1, vzdalelost):
    """Pravděpodobnost gólu z modelu s jedním parametrem vzdálenost (slovně, bez predict)."""
    return 1.0 / (1.0 + np.exp(-(b0 + b1 * np.asarray(vzdalelost, dtype=float))))


def mrizka(x0=52.0, x1=105.0, y0=0.0, y1=68.0, krok=1.0):
    gx = np.arange(x0, x1 + 0.5 * krok, krok)
    gy = np.arange(y0, y1 + 0.5 * krok, krok)
    return np.meshgrid(gx, gy)


def nw_plocha(x, y, v, xx, yy, h):
    """Nadaraya-Watsonovo vyhlazení hodnoty v podél pozice (x, y).

    Vrací (průměr, směrodatná chyba průměru, Kishův efektivní rozsah vzorku) na mřížci.
    """
    gx, gy = xx.ravel(), yy.ravel()
    X, Y, V = np.asarray(x, float), np.asarray(y, float), np.asarray(v, float)
    d2 = (gx[:, None] - X[None, :]) ** 2 + (gy[:, None] - Y[None, :]) ** 2
    W = np.exp(-d2 / (2.0 * h * h))
    sw = W.sum(axis=1)
    with np.errstate(invalid='ignore', divide='ignore'):
        WV = W @ V
        WV2 = W @ (V ** 2)
        prumer = WV / sw
        # Vážený rozptyl hodnot v okolí mřížkového bodu, počtený vektorově přes všechna střeliště.
        vazeny_rozptyl = np.maximum((WV2 - 2.0 * prumer * WV + prumer ** 2 * sw) / sw, 0.0)
        n_eff = sw ** 2 / (W ** 2).sum(axis=1)
        se = np.sqrt(vazeny_rozptyl / n_eff)
    prumer[sw <= 0] = np.nan
    return prumer.reshape(xx.shape), se.reshape(xx.shape), n_eff.reshape(xx.shape)


def jadrova_masa(x, y, xx, yy, h):
    """Součet nenormovaných Gaussových vah = kolik střel „vidí" mřížkový bod v okolí ~h.

    Na rozdíl od Kishova n_eff (které je vůči měřítku vah invariantní, a proto vysoké i
    30 m od nejbližší střely) klesá k nule, když v okolí nejsou data. Proto se používá
    jako kritérium opory v datech pro maskování map.
    """
    gx, gy = xx.ravel(), yy.ravel()
    X, Y = np.asarray(x, float), np.asarray(y, float)
    d2 = (gx[:, None] - X[None, :]) ** 2 + (gy[:, None] - Y[None, :]) ** 2
    return np.exp(-d2 / (2.0 * h * h)).sum(axis=1).reshape(xx.shape)
