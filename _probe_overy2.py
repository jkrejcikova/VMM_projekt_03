# -*- coding: utf-8 -*-
"""Ověření prostorových / vyhlazovacích / robustnostních tvrzení návrhářů."""
import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial import ConvexHull, Delaunay
from scipy.spatial.distance import cdist

DF = pd.read_csv('data/clean_shots.csv')
D = DF[DF.is_penalty == 0].copy()

print('=== KDO KOPER PENALTY (analytik uvadi tabulka hracu bez/penalt?) ===')
print(DF[DF.is_penalty == 1][['player', 'goal', 'xG', 'shotType']].to_string(index=False))
w = DF[DF.player == 'Ollie Watkins']
print('Watkins full: n=%d goly=%d prum_xG=%.4f ; bez penalt: n=%d goly=%d prum_xG=%.4f' % (
    len(w), w.goal.sum(), w.xG.mean(), (w.is_penalty == 0).sum(), w[w.is_penalty == 0].goal.sum(),
    w[w.is_penalty == 0].xG.mean()))

print('\n=== analytikova mřížka pd.cut(x,[69,77,84,90,95,100,105]) x pd.cut(y,[0,13.6,...]) ===')
gx = pd.cut(D.x_m, [69, 77, 84, 90, 95, 100, 105])
gy = pd.cut(D.y_m, [0, 13.6, 23.8, 34, 44.2, 54.4, 68])
cells = D.groupby([gx, gy], observed=True).size()
print('obsazenych bunek', len(cells), 'max', cells.max(), 'median', cells.median(),
      '| n>=15:', (cells >= 15).sum(), '| n>=25:', (cells >= 25).sum())

print('\n=== mplsoccer VerticalPitch: osy a prohoz souradnic ===')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mplsoccer import VerticalPitch
vp = VerticalPitch(pitch_type='custom', pitch_color='grass', line_color='white',
                   stripe=True, pitch_length=105, pitch_width=68, half=True)
fig, ax = plt.subplots(figsize=(8, 8))
vp.draw(ax=ax)
print('xlim', ax.get_xlim(), 'ylim', ax.get_ylim())
print('penalty spot marker (mplsoccer):', vp.penalty_spot if hasattr(vp, 'penalty_spot') else 'n/a')
try:
    print('center_circle:', vp.center_circle.params if hasattr(vp, 'center_circle') else 'n/a')
except Exception as e:
    print('center circle err', e)
print('circle_diameter v Markers pro custom:', getattr(vp.markers, 'pitch', None) and vp.pitch.dimensions)
sc = ax.scatter(D.x_m, D.y_m, s=1)
fig.canvas.draw()
tr = sc.get_transform().transform(np.column_stack([D.x_m.values[:5], D.y_m.values[:5]]))
print('scatter(x_m,y_m) display body prvnich 5 bodu (mel by byt MIMO):', np.round(tr, 1))
sc2 = ax.scatter(D.y_m, D.x_m, s=1)
tr2 = sc2.get_transform().transform(np.column_stack([D.y_m.values[:5], D.x_m.values[:5]]))
inv = ax.transData.inverted().transform(tr2)
print('scatter(y_m,x_m) -> data coords prvnich 3:', np.round(inv[:3], 2))
print('sourodnice prvnich 3 actual (y_m,x_m):', np.round(np.column_stack([D.y_m.values[:3], D.x_m.values[:3]]), 2))
plt.close(fig)

print('\n=== NW povrch (surowe xG, h=3, mřížka 0,5, orez 61,5-105) ===')
Wc = np.arange(-0.5, 68.501, 0.5)
Lc = np.arange(61.5, 105.001, 0.5)
Xw, Yl = np.meshgrid(Wc, Lc)
h = 3.0


def povrch(g, h=3.0, Xw=Xw, Yl=Yl, col='xG'):
    K = np.exp(-((Xw[..., None] - g.y_m.values) ** 2 + (Yl[..., None] - g.x_m.values) ** 2) / (2 * h * h))
    sou = K.sum(-1)
    neff = sou ** 2 / np.where((K ** 2).sum(-1) == 0, 1e-12, (K ** 2).sum(-1))
    return neff, (K * g[col].values).sum(-1) / (sou + 1e-12)


for kod in ['RightFoot', 'LeftFoot', 'Head', 'Unknown']:
    g = D[D.shotType == kod]
    neff, s = povrch(g)
    i = np.unravel_index(np.nanargmax(s), s.shape)
    celk = s.size
    print('%-9s n=%3d max_plochy=%.3f v (x=%.1f y=%.1f) N_eff_v_max=%4.1f | plocha N_eff<3: %5.1f%%  3-8: %5.1f%%  >=8: %5.1f%%' % (
        kod, len(g), s[i], Yl[i], Xw[i], neff[i], 100 * (neff < 3).mean(),
        100 * ((neff >= 3) & (neff < 8)).mean(), 100 * (neff >= 8).mean()))

print('\n=== Statistik: mřížka 52,5-105 krok 0,75, logit(xG), h=3, Kish ESS ===')
gx2 = np.arange(52.5, 105.0 + 1e-9, 0.75)
gy2 = np.arange(0.375, 68.0, 0.75)
GX, GY = np.meshgrid(gx2, gy2)
Q = np.column_stack([GX.ravel(), GY.ravel()])
inv_logit = lambda z: 1 / (1 + np.exp(-z))


def nw(X, y, Q, hx, hy):
    W = np.exp(-0.5 * (((Q[:, None, 0] - X[None, :, 0]) / hx) ** 2 +
                       ((Q[:, None, 1] - X[None, :, 1]) / hy) ** 2))
    s1, s2 = W.sum(1), (W ** 2).sum(1)
    return (W * y[None, :]).sum(1) / np.maximum(s1, 1e-12), s1 ** 2 / np.maximum(s2, 1e-12)


c = D.xG.clip(0.002, 0.95)
D['lg'] = np.log(c / (1 - c))
V, Ylg = D[['x_m', 'y_m']].values, D.lg.values
mu, ess = nw(V, Ylg, Q, 3.0, 3.0)
print('SEM VSE: ESS>=15 pokryti %.1f %% (Statistik: 36,9 %%)' % (100 * (ess >= 15).mean()))
for kod in ['RightFoot', 'LeftFoot', 'Head']:
    own = (D.shotType == kod).values
    m2, e2 = nw(V[own], Ylg[own], Q, 3.0, 6.0 if kod == 'Head' else 3.0)
    print('%-9s ESS>=15 pokryti %5.1f %% | v masice max %.3f P5-P95 %.3f-%.3f' % (
        kod, 100 * (e2 >= 15).mean(), inv_logit(np.nanmax(np.where(e2 >= 15, m2, np.nan))),
        *np.percentile(inv_logit(m2[e2 >= 15]), [5, 95])))
# kontrola: je NW mimo data numericky nestabilni? (tvrdi Statistik: max 0,50 v [53;0])
surova = D.copy()
mu_p, ess_p = nw(DF[DF.is_penalty == 1].x_m.values.reshape(-1, 2) if False else V,
                 np.log(DF.xG.clip(.002, .95) / (1 - DF.xG.clip(.002, .95).values.clip(1e-9, None))).values
                 if False else nw(V, Ylg, Q, 3.0, 3.0)[0], Q, 3.0, 3.0)
mfull, efull = nw(np.column_stack([DF.x_m, DF.y_m]).values,
                  np.log(DF.xG.clip(.002, .95) / (1 - DF.xG.clip(.002, .95))).values, Q, 4.0, 4.0)
i = np.unravel_index(np.argmax(mfull), mfull.shape)
print('S PENALTAMI h=4: maximum plochy %.3f v (x=%.1f y=%.1f) ESS=%.1f  | global max xG=%.3f' % (
    inv_logit(mfull[i]), GX[i], GY[i], efull[i], DF.xG.max()))
i53 = np.argmin((Q[:, 0] - 53) ** 2 + (Q[:, 1] - 0) ** 2)
print('bod [53;0]: hodnota %.3f, ESS %.4f  (mimo konvexni obal? %s)' % (
    inv_logit(mfull[i53]), efull[i53],
    'ano' if not ConvexHull(np.column_stack([DF.x_m, DF.y_m])).find_simplex(Q[i53]).all() else 'ne'))
print('max possible NW hodnota = max(xG) = %.3f -> NW nemuze pretecit, je to konkavni prumer' % DF.xG.max())

print('\n=== pokryti konvexnim obalem / Delaunayem (Statistik: 36,7 % utocne poloviny) ===')
pts = np.column_stack([DF.x_m, DF.y_m])
hull = ConvexHull(pts)
inside = hull.find_simplex(Q) >= 0
print('pokryti mřížky konvexnim obalem: %.1f %%' % (100 * inside.mean()))
nHead = (DF.shotType == 'Head').values
hh = ConvexHull(pts[nHead])
print('za hlavu: %.1f %%' % (100 * (hh.find_simplex(Q) >= 0).mean()))
nn = ConvexHull(pts[DF.shotType.isin(['RightFoot', 'LeftFoot']).values])
print('za nohy: %.1f %%' % (100 * (nn.find_simplex(Q) >= 0).mean()))

print('\n=== LOOCV pro NW: surowe xG (vizualizace: min pri h=3,0) vs logit (Statistik: h=1,5) ===')
d_loo_raw, d_loo_log = {}, {}
for hv in [1.5, 2.0, 2.5, 3.0, 4.0, 6.0]:
    K = np.exp(-cdist(V, V, 'sqeuclid') ** 2 / (2 * hv * hv) ** 0.5 * 2 / 2)  # predepsano nize
    pass
Dm = cdist(V, V, 'sqeuclid')
n = len(V)
for hv in [1.5, 2.0, 2.5, 3.0, 4.0, 6.0]:
    K = np.exp(-Dm / (2 * hv * hv))
    np.fill_diagonal(K, 0.0)
    pred = (K * Ylg).sum(1) / K.sum(1)
    d_loo_log[hv] = float(np.mean((pred - Ylg) ** 2))
    pred_r = (K * D.xG.values).sum(1) / K.sum(1)
    d_loo_raw[hv] = float(np.mean((pred_r - D.xG.values) ** 2))
print('LOOCV MSE logit:', {k: round(v, 3) for k, v in d_loo_log.items()})
print('LOOCV MSE surove xG:', {k: round(v, 5) for k, v in d_loo_raw.items()})

print('\n=== blokovana KV (kachlicky 12 m) na logit(xG) — Statistik: null 1,332 / h3 0,666 ===')
rng = np.random.default_rng(42)
blk = np.floor(V[:, 0] / 12) * 100 + np.floor(V[:, 1] / 12)
ub = np.unique(blk)
folds = np.array_split(np.arange(len(ub)), 5)
null = float(np.mean((Ylg - Ylg.mean()) ** 2))
for hv in [2.0, 3.0, 4.0, 5.0, 8.0]:
    se = 0.0
    for f in folds:
        te = np.isin(blk, ub[f])
        trn = ~te
        K = np.exp(-cdist(V[te], V[trn], 'sqeuclid') / (2 * hv * hv))
        pred = (K * Ylg[trn]).sum(1) / np.maximum(K.sum(1), 1e-12)
        se += float(((pred - Ylg[te]) ** 2).sum())
    print('  h=%.1f  MSE=%.3f' % (hv, se / n))
print('  null model MSE=%.3f' % null)

print('\n=== poly(dist,angle) na logit(xG): R2 a residual SD (Statistik: R2=0,55, SD 0,75) ===')
for deg in [2, 3, 4, 5]:
    Xp = np.column_stack([D.dist_m.values ** i * D.angle_deg.values ** j
                          for i in range(deg + 1) for j in range(deg + 1 - i)])
    Xp = (Xp - Xp.mean(0)) / (Xp.std(0) + 1e-12)
    b, *_ = np.linalg.lstsq(np.column_stack([np.ones(len(Xp)), Xp]), Ylg, rcond=None)
    res = Ylg - np.column_stack([np.ones(len(Xp)), Xp]) @ b
    print('  deg=%d R2=%.3f residualSD=%.3f' % (deg, 1 - res.var() / Ylg.var(), res.std()))

print('\n=== LOTO lift hlavy (Statistik: median -0,058 / pool-se-vsemi -0,044) ===')
own = (D.shotType == 'Head').values
mu_h, ess_h = nw(V[own], Ylg[own], Q, 3.0, 6.0)
mu_loto, _ = nw(V[~own], Ylg[~own], Q, 3.0, 3.0)
mu_pool, _ = nw(V, Ylg, Q, 3.0, 3.0)
mask = ess_h >= 15
lift_loto = (inv_logit(mu_h) - inv_logit(mu_loto))[mask]
lift_pool = (inv_logit(mu_h) - inv_logit(mu_pool))[mask]
print('LOTO baseline: median %.3f P5 %.3f P95 %.3f  pozitivni %.0f %%' % (
    np.median(lift_loto), *np.percentile(lift_loto, [5, 95]), 100 * (lift_loto > 0).mean()))
print('pool(including type): median %.3f' % np.median(lift_pool))
w_ = ess_h / (ess_h + 15)
print('prumerova vaha vlastnich dat hlavy: cela plocha %.3f, v masice %.3f' % (
    np.mean(w_[mask]), np.mean(w_[mask])))

print('\n=== analytikova hlava: ostrovve x 88-101 y 24-41 = kolik % utocne poloviny ===')
print('13*17/(52,5*68) = %.1f %%' % (100 * 13 * 17 / (52.5 * 68)))

print('\n=== robustnost: crashe testy na ridkych skupinach? (architekt) ===')
import pingouin as pg
import statsmodels.api as sm
from statsmodels.multivariate.manova import MANOVA
from statsmodels.stats.multicomp import pairwise_tukeyhsd
tiny = pd.concat([DF[DF.player == 'Marvelous Nakamba'], DF[DF.player == 'Tyrone Mings'],
                  DF[DF.player == 'Ollie Watkins']]).copy()
for nazev, fn in [
    ('welch_anova (skupiny 3/12/15)', lambda: pg.welch_anova(data=tiny, dv='xG', between='player')),
    ('kruskal (stejne)', lambda: pg.kruskal(data=tiny, dv='xG', between='player')),
    ('welch se singletonem', lambda: pg.welch_anova(
        data=pd.concat([tiny, DF[DF.player == 'Bertrand Traoré'].head(1)]), dv='xG', between='player')),
    ('tukey 1 skupina', lambda: pairwise_tukeyhsd(DF[DF.player == 'Mings'].dist_m if False else
                                                  DF[DF.player == 'Tyrone Mings'].dist_m,
                                                  DF[DF.player == 'Tyrone Mings'].player)),
    ('MANOVA 2 skupiny / 2 DV', lambda: MANOVA.from_formula('dist_m + angle_deg ~ player', data=tiny)),
    ('box_m 3 skupiny', lambda: pg.box_m(tiny, dvs=['dist_m', 'angle_deg', 'xG'], group='player')),
]:
    try:
        fn()
        print('  OK      ', nazev)
    except Exception as e:
        print('  CHYBA   ', nazev, '->', type(e).__name__, str(e)[:110])
try:
    sub = DF[DF.lastAction == 'BallRecovery']
    Xb = sm.add_constant(pd.DataFrame({'x': sub.dist_m}))
    sm.Logit(sub.goal, Xb).fit(disp=False)
    print('  OK       Logit s kategori 0/16 (separace)')
except Exception as e:
    print('  CHYBA    Logit 0/16 ->', type(e).__name__, str(e)[:120])
