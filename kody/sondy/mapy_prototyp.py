# -*- coding: utf-8 -*-
"""
Prototyp izoliniových map xG (osamostatněný, pro ladění vzhledu).

Finální verze map je součástí kody/02_analyza.py — ten je generuje jako přílohu
doporučení. Tento skript slouží jen k tomu, aby šlo rychle zkusit šířku jádra,
úrovně izolinií, maskování a rozložení panelů.

Spuštění:
    python kody/sondy/mapy_prototyp.py
Výstup:
    vystupy/sondy/mapy_xg_prototyp.png
"""
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from mplsoccer import Pitch
from pomucky import TYPY_ZAKONCENI, jadrova_masa, mrizka, nacti, nw_plocha

VYSTUPY = ROOT / 'vystupy' / 'sondy'
VYSTUPY.mkdir(parents=True, exist_ok=True)

H = 8.0
KROK = 0.75
MIN_MASA = 2.0  # stejně jako v 02_analyza.py (Kishovo n_eff jako opora nefunguje)
NAZEV = {'Vse': 'Všechna zakončení', 'RightFoot': 'Pravá noha', 'LeftFoot': 'Levá noha', 'Head': 'Hlava'}
BARVY = ['#F2F7FB', '#C3DAEB', '#84B0D3', '#4A87BC', '#1F6BA4', '#0D4A78', '#062F50']

plt.rcParams.update({'font.size': 12, 'axes.titlesize': 13, 'figure.titlesize': 15,
                     'figure.facecolor': 'white', 'axes.facecolor': 'white', 'savefig.dpi': 220})

op = nacti()
xx, yy = mrizka(krok=KROK)
t0 = time.time()

# --- Volba šířky jádra: leave-one-out křížová validace (pro informaci, na mapách je H pevně) ---
x = op.x_m.to_numpy(float)
y = op.y_m.to_numpy(float)
v = op.xG.to_numpy(float)
d2 = (x[:, None] - x[None, :]) ** 2 + (y[:, None] - y[None, :]) ** 2
print('Leave-one-out MSE podle šířky jádra:')
for h in [3, 4, 5, 6, 8, 10, 12, 14, 16, 18]:
    W = np.exp(-d2 / (2.0 * h * h))
    np.fill_diagonal(W, 0.0)
    sw = W.sum(axis=1)
    with np.errstate(invalid='ignore', divide='ignore'):
        pred = np.where(sw > 0, (W @ v) / sw, np.nan)
    ok = np.isfinite(pred)
    print('  h=%2d m  MSE=%.6f' % (h, float(np.mean((v[ok] - pred[ok]) ** 2))))
print('Na mapách je H = %.0f m (čitelnost pro trenéra); CV preferuje jemnější plochu.' % H)
print()

typy = ['Vse'] + TYPY_ZAKONCENI
plochy = {}
for typ in typy:
    vzorek = op if typ == 'Vse' else op[op.shotType == typ]
    z, _se, _n_eff = nw_plocha(vzorek.x_m, vzorek.y_m, vzorek.xG, xx, yy, H)
    n_eff = jadrova_masa(vzorek.x_m, vzorek.y_m, xx, yy, H)
    prah = MIN_MASA
    zamaskovano = z.copy()
    zamaskovano[n_eff < prah] = np.nan
    plochy[typ] = (zamaskovano, n_eff, prah, len(vzorek))
    print('%-10s n=%3d  práh masy=%4.1f  plocha s oporou %5.1f %%'
          % (typ, len(vzorek), prah, 100 * np.isfinite(zamaskovano).mean()))

hodnoty = np.concatenate([plochy[t][0].ravel() for t in typy[1:]])
urovne = np.unique(np.round(np.nanpercentile(hodnoty, [5, 20, 40, 60, 80, 95]), 3))
print('úrovně izolinií:', urovne)
cmap = LinearSegmentedColormap.from_list('xg', BARVY, N=256)


def jadro_pasma(z, xx, yy):
    """Těžiště pásma s nejvyšší hodnotou (vážené hodnotou xG) — místo křehkého argmaxu."""
    support = np.isfinite(z)
    if not support.any():
        return None
    prah_hodnoty = float(np.nanpercentile(z, 95))
    jadro = support & (z >= prah_hodnoty)
    vahy = z[jadro]
    cx = float((xx[jadro] * vahy).sum() / vahy.sum())
    cy = float((yy[jadro] * vahy).sum() / vahy.sum())
    return cx, cy, prah_hodnoty, float(jadro.sum() * KROK ** 2)


fig, axes = plt.subplots(2, 2, figsize=(13.6, 15.0))
for ax, typ in zip(axes.ravel(), typy):
    z, n_eff, prah, n = plochy[typ]
    pitch = Pitch(pitch_type='custom', pitch_color='grass', line_color='white', stripe_color='#c2d59d',
                  stripe=True, pitch_length=105, pitch_width=68, linewidth=1.5, goal_type='line',
                  line_zorder=3.2, half=True)
    pitch.draw(ax=ax)
    ax.set_xlim(50.5, 107.5)
    ax.set_ylim(-2.0, 70.0)
    ax.set_axis_on()
    ax.set_xticks(np.arange(60, 106, 15))
    ax.set_yticks(np.arange(0, 69, 15))
    ax.tick_params(labelsize=8, colors='#555555', length=3)
    for bok in ax.spines.values():
        bok.set_visible(False)
    ax.contourf(xx, yy, n_eff, levels=[-np.inf, prah], colors='#BFC5CB', alpha=0.55,
                hatches=['///'], zorder=1.3)
    ax.contourf(xx, yy, z, levels=urovne, cmap=cmap, alpha=0.80, zorder=1.7, extend='max')
    cs = ax.contour(xx, yy, z, levels=urovne, colors='#0A2A45', linewidths=1.2, zorder=3.4)
    ax.clabel(cs, fmt='%.2f', fontsize=8.5, colors='#0A2A45', inline=True)
    vzorek = op if typ == 'Vse' else op[op.shotType == typ]
    ax.scatter(vzorek.x_m, vzorek.y_m, s=7, c='#222222', alpha=0.22, zorder=2.8)
    jadro = jadro_pasma(z, xx, yy)
    if jadro:
        cx, cy, prah_h, plocha_m2 = jadro
        ax.plot(cx, cy, marker='*', markersize=17, color='#FFC400', markeredgecolor='#0A2A45',
                markeredgewidth=1.0, zorder=4.2)
        ax.set_title('%s (n = %d)\njádro pásma: %.0f m od branky, %.0f m od osy, %.0f m²'
                     % (NAZEV[typ], n, ((105 - cx) ** 2 + (34 - cy) ** 2) ** 0.5, abs(cy - 34), plocha_m2),
                     fontsize=12, fontweight='bold')
    ax.set_aspect('equal')

fig.colorbar(plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(urovne.min(), urovne.max())),
             ax=axes, shrink=0.62, pad=0.02).set_label('Průměrné xG', fontsize=12, labelpad=10)
fig.suptitle('Izolinie průměrného xG podle typu zakončení (prototyp, h = %.0f m)' % H,
             fontsize=15, fontweight='bold', y=0.995)
cesta = VYSTUPY / 'mapy_xg_prototyp.png'
fig.savefig(cesta, bbox_inches='tight', facecolor='white')
print('ULOŽENO: %s (%.1f s)' % (cesta, time.time() - t0))
