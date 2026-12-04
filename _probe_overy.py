# -*- coding: utf-8 -*-
"""Dočasný ověřovací skript (pro soudce návrhů) — mažu, až ověřím čísla.

Ověřuje konkrétní číselná tvrzení čtyř návrhů nad data/clean_shots.csv.
Spustit:  python3 -I _probe_overy.py
"""
import numpy as np
import pandas as pd
from scipy import stats

pd.set_option('display.width', 220)
pd.set_option('display.max_columns', 40)

DF = pd.read_csv('data/clean_shots.csv')

print('=== ZAKLAD ===')
print('rows', len(DF), '| goals', DF.goal.sum(), '| conv %', round(100 * DF.goal.mean(), 2),
      '| xG sum', round(DF.xG.sum(), 2), '| mean xG', round(DF.xG.mean(), 4),
      '| median xG', DF.xG.median(), '| max xG', DF.xG.max())
print('players', DF.player.nunique(), '| >=8 shots:', int((DF.player.value_counts() >= 8).sum()))
print('teams (h|a sjednocene)', len(set(DF.h_team) | set(DF.a_team)), '| seasons',
      sorted(DF.year.unique()))
print('\nshotType:\n', DF.shotType.value_counts())
print('\ntop h_team:\n', DF.h_team.value_counts().head(6))
print('\ntop a_team:\n', DF.a_team.value_counts().head(6))
print('\nplayer counts:\n', DF.player.value_counts())

print('\n=== PENALTY ===')
pen = DF[DF.is_penalty == 1]
print('n', len(pen), '| goly', pen.goal.sum(), '| xG unik', sorted(pen.xG.unique()),
      '| souradnice', sorted(set(zip(pen.x_m.round(4), pen.y_m.round(4)))),
      '| dist unik', sorted(pen.dist_m.round(4).unique()))

print('\n=== SITUACE ===')
print(DF.groupby('situation').agg(n=('goal', 'size'), goly=('goal', 'sum'), xg=('xG', 'sum'),
                                  prum_vzd=('dist_m', 'mean')))

dnp = DF[DF.is_penalty == 0]
print('\nbez penalt: n', len(dnp), 'goly', dnp.goal.sum(), 'conv %', round(100 * dnp.goal.mean(), 2),
      'xG', round(dnp.xG.sum(), 2))

print('\n=== ZONY VZDALENOSTI (analytik: 0-5,5 / 5,5-11 / 11-16,5 / 16,5-22 / 22-28 / 28+) ===')
bins = [0, 5.5, 11, 16.5, 22, 28, 45]
z = dnp.assign(zona=pd.cut(dnp.dist_m, bins))
t = z.groupby('zona', observed=True).agg(n=('goal', 'size'), goly=('goal', 'sum'), xg=('xG', 'sum'))
t['konv_%'] = (100 * t.goly / t.n).round(1)
t['g/xG'] = (t.goly / t.xg).round(2)
for i, r in t.iterrows():
    lo, hi = stats.beta.ppf([0.025, 0.975], r.goly + 0.5, r.n - r.goly + 0.5)
    print(f'{str(i):14s} n={int(r.n):4d} goly={int(r.goly):3d} konv={r["konv_%"]:5.1f}% '
          f'JeffreysIS={100*lo:.1f}-{100*hi:.1f}%  xG={r.xg:.2f} g/xG={r["g/xG"]:.2f}')
print('podil strelnych >16,5 m: %.1f %%' % (100 * (dnp.dist_m > 16.5).mean()))
print('podil strelnych >22 m:   %.1f %%' % (100 * (dnp.dist_m > 22).mean()))

print('\n=== ROHY (analytik D2: 10/67, xG 4,466, binom p=0,013) ===')
ro = dnp[dnp.situation == 'FromCorner']
print('n', len(ro), 'goly', ro.goal.sum(), 'xG', round(ro.xG.sum(), 3),
      'g/xG', round(ro.goal.sum() / ro.xG.sum(), 3))
# binomial s p = prumernym xG
p_mean = ro.xG.mean()
print('binom (p=prum xG) p-hodnota P(X>=g):',
      stats.binomtest(int(ro.goal.sum()), len(ro), p_mean, alternative='greater').pvalue)
# Poisson-binom aproximace: soucet xG jako stred
print('Poisson (lam=sum xG) P(X>=g):', stats.poisson.sf(ro.goal.sum() - 1, ro.xG.sum()))
best = ro.player.value_counts()
ro2 = ro[ro.player != best.index[0]]
print('bez nejobjemnejsiho strielce (%s): n=%d goly=%d xG=%.2f g/xG=%.2f  p=%s' % (
    best.index[0], len(ro2), ro2.goal.sum(), ro2.xG.sum(), ro2.goal.sum() / ro2.xG.sum(),
    stats.binomtest(int(ro2.goal.sum()), len(ro2), ro2.xG.mean(), alternative='greater').pvalue))
print('rozdeleni rohovych golu mezi hrace:\n', ro[ro.goal == 1].player.value_counts())
print('rohy: lastAction golu\n', ro[ro.goal == 1].lastAction.value_counts())

print('\n=== ZAKONCENI ===')
st = dnp.groupby('shotType').agg(n=('goal', 'size'), goly=('goal', 'sum'), xg=('xG', 'sum'),
                                 prum_vzd=('dist_m', 'mean'), med_vzd=('dist_m', 'median'),
                                 prum_xG=('xG', 'mean'), prum_uhel=('angle_deg', 'mean'))
st['konv_%'] = (100 * st.goly / st.n).round(2)
st['g/xG'] = (st.goly / st.xg).round(2)
print(st)
for s in ['Head', 'RightFoot', 'LeftFoot', 'Unknown']:
    g = dnp[dnp.shotType == s]
    if len(g):
        lo, hi = stats.beta.ppf([0.025, 0.975], g.goal.sum() + 0.5, len(g) - g.goal.sum() + 0.5)
        print(f'{s}: {g.goal.sum()}/{len(g)} konv {100*g.goal.mean():.2f}% Jeffreys {100*lo:.1f}-{100*hi:.1f}%')
print('chi2 shotType x goal:', stats.chi2_contingency(pd.crosstab(dnp.shotType, dnp.goal))[1])

print('\n=== HLAVA vs NOHY pri STEJNE vzdalenosti (analytik D3) ===')
for lo_, hi_ in [(0, 11), (11, 16.5), (16.5, 45)]:
    sub = dnp[(dnp.dist_m > lo_) & (dnp.dist_m <= hi_)]
    print(f'{lo_}-{hi_} m:')
    print(sub.groupby('shotType').agg(n=('goal', 'size'), goly=('goal', 'sum'),
                                      konv=('goal', 'mean')).round(3))
hl = dnp[dnp.shotType == 'Head']
print('hlavy dist range %.1f-%.1f, |y-34| max %.1f, x_m range %.1f-%.1f, SD x_m %.2f' % (
    hl.dist_m.min(), hl.dist_m.max(), (hl.y_m - 34).abs().max(), hl.x_m.min(), hl.x_m.max(),
    hl.x_m.std()))
print('SD x_m nohy: %.2f  RF %.2f  LF %.2f' % (
    dnp[dnp.shotType != 'Head'].x_m.std(),
    dnp[dnp.shotType == 'RightFoot'].x_m.std(), dnp[dnp.shotType == 'LeftFoot'].x_m.std()))
print('hlavy: 16,7%% do 8 m? realita %.1f %% ; podil do 11 m %.1f %%' % (
    100 * (hl.dist_m <= 8).mean(), 100 * (hl.dist_m <= 11).mean()))
print('nohy podil do 8 m: %.1f %%' % (100 * (dnp[dnp.shotType != 'Head'].dist_m <= 8).mean()))
print('hlavy ze standardnich situaci:', len(dnp[(dnp.shotType == 'Head') &
      (dnp.situation.isin(['FromCorner', 'SetPiece', 'DirectFreekick']))]),
      'goly', dnp[(dnp.shotType == 'Head') &
      (dnp.situation.isin(['FromCorner', 'SetPiece', 'DirectFreekick']))].goal.sum())
print('hlavy wg lastAction:\n', hl.lastAction.value_counts())

print('\n=== LOGIT (analytik: OR dist5 0,627 p 0,011; hlava 0,187 p 0,039; uhel10 1,410 p 0,025) ===')
import statsmodels.api as sm
m = dnp.copy()
m['dist5'] = m.dist_m / 5.0
m['uhel10'] = m.angle_deg / 10.0
m['head'] = (m.shotType == 'Head').astype(float)
m['lf'] = (m.shotType == 'LeftFoot').astype(float)
m['unk'] = (m.shotType == 'Unknown').astype(float)
X = sm.add_constant(m[['dist5', 'uhel10', 'head', 'lf', 'unk']])
res = sm.Logit(m.goal, X).fit(disp=False)
print(res.summary().tables[1])
print('EPV = goly/prediktor = %.1f' % (m.goal.sum() / (X.shape[1] - 1)))
ci = res.conf_int()
for k in ['dist5', 'uhel10', 'head', 'lf']:
    print('%-7s OR %.3f  IS %.3f-%.3f  p %.4f' % (
        k, np.exp(res.params[k]), np.exp(ci.loc[k, 0]), np.exp(ci.loc[k, 1]), res.pvalues[k]))
# bez Unknown kategorie? a s penaltami pro srovnani
X2 = sm.add_constant(m[['dist5', 'uhel10', 'head']])
r2 = sm.Logit(m.goal, X2).fit(disp=False)
print('jen dist+uhel+hlava: OR head %.3f p %.4f' % (np.exp(r2.params['head']), r2.pvalues['head']))
# analytikova bohatsi specifikace: + situace + minute (9 parametru, EPV ~7,5)
md = pd.get_dummies(m.situation, drop_first=True, dtype=float)
mn = pd.get_dummies(pd.cut(m.minute, [0, 15, 30, 45, 60, 75, 91]), drop_first=True, dtype=float)
Xb = sm.add_constant(pd.concat([m[['dist5', 'uhel10', 'head', 'lf']], md], axis=1))
rb = sm.Logit(m.goal, Xb).fit(disp=False)
cib = rb.conf_int()
print('bohska spec (dist+uhel+head+lf+situace): parametru=%d EPV=%.1f  head OR %.3f IS %.3f-%.3f p %.4f | dist5 OR %.3f IS %.3f-%.3f p %.4f' % (
    Xb.shape[1], m.goal.sum() / (Xb.shape[1] - 1), np.exp(rb.params['head']),
    np.exp(cib.loc['head', 0]), np.exp(cib.loc['head', 1]), rb.pvalues['head'],
    np.exp(rb.params['dist5']), np.exp(cib.loc['dist5', 0]), np.exp(cib.loc['dist5', 1]), rb.pvalues['dist5']))

print('\n=== lastAction (analytik D4/D5) ===')
la = dnp.groupby('lastAction').agg(n=('goal', 'size'), goly=('goal', 'sum'), xg=('xG', 'sum'),
                                   prum_vzd=('dist_m', 'mean'), prum_xG=('xG', 'mean'))
la['konv_%'] = (100 * la.goly / la.n).round(1)
la['g/xG'] = (la.goly / la.xg).round(2)
print(la.sort_values('n', ascending=False))
takeon = dnp[dnp.lastAction == 'TakeOn']
print('TakeOn: %d/%d konv %.1f%% IS Jeffreys %s' % (takeon.goal.sum(), len(takeon),
      100 * takeon.goal.mean(), np.round(100 * stats.beta.ppf(
          [0.025, 0.975], takeon.goal.sum() + 0.5, len(takeon) - takeon.goal.sum() + 0.5), 1)))
sub = dnp[(dnp.dist_m > 11) & (dnp.dist_m <= 22)]
print('uzel 11-22 m wg lastAction:\n', sub.groupby('lastAction').agg(
    n=('goal', 'size'), goly=('goal', 'sum'), konv=('goal', 'mean'), prum_xG=('xG', 'mean')).round(3))
print('TakeOn bez nejobjemnejsiho strielce: g/xG %.2f' % (
    takeon[takeon.player != takeon.player.value_counts().index[0]].goal.sum() /
    takeon[takeon.player != takeon.player.value_counts().index[0]].xG.sum()))
reb = dnp[dnp.lastAction == 'Rebound']
print('Rebound %d/%d, odrazy do 11 m: %d/%d' % (reb.goal.sum(), len(reb),
      reb[reb.dist_m <= 11].goal.sum(), (reb.dist_m <= 11).sum()))
br = dnp[dnp.lastAction == 'BallRecovery']
print('BallRecovery n=%d goly=%d prum_vzd %.1f xG sum %.2f' % (len(br), br.goal.sum(),
      br.dist_m.mean(), br.xG.sum()))

print('\n=== UHEL (analytik D7) ===')
q = pd.qcut(dnp.angle_deg, 4, labels=['Q1', 'Q2', 'Q3', 'Q4'])
print(dnp.assign(q=q).groupby('q', observed=True).agg(
    n=('goal', 'size'), goly=('goal', 'sum'), konv=('goal', 'mean'),
    prum_uhel=('angle_deg', 'mean'), prum_vzd=('dist_m', 'mean')).round(3))
sub = dnp[(dnp.dist_m > 11) & (dnp.dist_m <= 22)]
med = sub.angle_deg.median()
print('11-22 m: uzsi polovina %d/%d = %.2f%% ; sirsi %d/%d = %.2f%%' % (
    sub[sub.angle_deg <= med].goal.sum(), (sub.angle_deg <= med).sum(),
    100 * sub[sub.angle_deg <= med].goal.mean(),
    sub[sub.angle_deg > med].goal.sum(), (sub.angle_deg > med).sum(),
    100 * sub[sub.angle_deg > med].goal.mean()))
print('Spearman xG~uhel', stats.spearmanr(dnp.xG, dnp.angle_deg))

print('\n=== HRACI (analytik D6) ===')
pl = dnp.groupby('player').agg(n=('goal', 'size'), goly=('goal', 'sum'), xg=('xG', 'sum'),
                               prum_xG=('xG', 'mean'), prum_vzd=('dist_m', 'mean'))
pl['konv_%'] = (100 * pl.goly / pl.n).round(1)
pl['g/xG'] = (pl.goly / pl.xg).round(2)
pl['podil_>16,5_%'] = [round(100 * (dnp[dnp.player == p].dist_m > 16.5).mean(), 1) for p in pl.index]
pl['podil_hlav_%'] = [round(100 * (dnp[dnp.player == p].shotType == 'Head').mean(), 1) for p in pl.index]
pl['binom_p'] = [stats.binomtest(int(r.goly), int(r.n), dnp[dnp.player == p].xG.mean()
                                 if False else dnp[dnp.player == p].xG.mean()).pvalue
                 for p, r in pl.iterrows()]
print(pl.sort_values('n', ascending=False))
base = dnp.xG.mean()
print('nejmensi binom.p (vs prum xG daneho hrace):', pl.binom_p.min())
print('vysoka konverze Mings: ', pl.loc['Mings'] if 'Mings' in pl.index else 'neni')
print('kolik hracu ma >= 8 strelnych:', (pl.n >= 8).sum(), '| max n =', pl.n.max())

print('\n=== KALIBRACE xG (analytik D8) ===')
qq = pd.qcut(dnp.xG, 5, labels=False)
kal = dnp.assign(k=qq).groupby('k').agg(n=('goal', 'size'), goly=('goal', 'sum'), prum_xG=('xG', 'mean'),
                                        prum_konv=('goal', 'mean'))
kal['ocek'] = dnp.assign(k=qq).groupby('k').xG.sum()
kal['g/ocek'] = (kal.goly / kal.ocek).round(2)
print(kal.round(3))
for prah in [0.15, 0.30]:
    s = dnp[dnp.xG >= prah]
    print('xG>=%.2f: %d strely, konv %.1f %%, g/xG %.2f' % (prah, len(s), 100 * s.goal.mean(),
          s.goal.sum() / s.xG.sum()))

from sklearn.metrics import roc_curve, auc
for v in ['xG', 'dist_m', 'angle_deg']:
    f, t, _ = roc_curve(dnp.goal, dnp[v] if v != 'dist_m' else -dnp[v])
    print('AUC %s = %.3f' % (v, auc(f, t)))

print('\n=== WILSON / souhrn konverzi ===')
def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)
for s in ['RightFoot', 'LeftFoot', 'Head', 'Unknown']:
    g = dnp[dnp.shotType == s]
    print(s, '%d/%d' % (g.goal.sum(), len(g)), np.round(wilson(int(g.goal.sum()), len(g)), 2))
print('celek', np.round(wilson(int(dnp.goal.sum()), len(dnp)), 2))

print('\n=== POWER (analytik: ~424 strely na hrace na 5% vs 10%) ===')
za, zb = stats.norm.ppf(0.975), stats.norm.ppf(0.8)
for p0, p1 in [(0.0857, 0.05), (0.0857, 0.10), (0.05, 0.10)]:
    n = (za * np.sqrt(p0 * (1 - p0)) + zb * np.sqrt(p1 * (1 - p1))) ** 2 / (p1 - p0) ** 2
    print('jednovyberovy test p0=%.4f vs p1=%.4f -> n=%.0f' % (p0, p1, n))
h = 2 * np.arcsin(np.sqrt(0.10)) - 2 * np.arcsin(np.sqrt(0.05))
print('arcsine (dvouvyberovy, na skupinu): %.0f' % ((za + zb) ** 2 / h ** 2))