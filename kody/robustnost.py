# -*- coding: utf-8 -*-
"""
Kontroly robustnosti k doporučením (volá je kody/02_analyza.py, samo se nespouští).

  chybejici_analyza()  – jsou střely bez souřadnic náhodně vybrané? (χ² podle výsledku, hráče, situace, roku)
  validace_imputace()  – jak přesně umí imputace odhadnout vzdálenost (uměle skryté souřadnice v úplných datech)
  imputuj()            – vícenásobná imputace polohy (kNN hot-deck, Approximate Bayesian Bootstrap)
  rubin()              – sloučení odhadů z M imputací Rubinovými pravidly
  kalibrace_xg()       – góly vs. xG podle typu zakončení / akce / situace na VŠECH střelách (offset logit xG)
  konzervativni()      – logit s větší ze dvou chyb (klasická × shlukovaná podle hráče)
  srovnani_variant()   – klíčové efekty ve čtyřech variantách analýzy (klasické SE, konzervativní SE,
                         bez Barkleyho, všechny střely po vícenásobné imputaci)

Proč kNN hot-deck: chybí-li jedna souřadnice, druhou známe a xG je (podle modelu understatu) téměř
funkcí polohy. Dárce = jedna z K nejpodobnějších úplných střel podle známé souřadnice, logitu xG,
hlavičky a přímého kopu; převezme se jeho chybějící souřadnice. xG je souměrné kolem osy hřiště,
proto se u chybějícího Y přebírá jen boční odchylka a strana se losuje – na vzdálenost, úhel ani
boční odchylku to vliv nemá.
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from sklearn.neighbors import NearestNeighbors

K_DARCU = 5
M_IMPUTACI = 20
VAHA_KATEGORII = 3.0  # hlavička / přímý kop musí sedět skoro vždy


def geometrie(d):
    d = d.copy()
    d['x_m'] = d.X * 105.0
    d['y_m'] = d.Y * 68.0
    dx = 105.0 - d.x_m
    d['dist_m'] = np.hypot(dx, 34.0 - d.y_m)
    d['angle_deg'] = np.degrees(np.abs(np.arctan2(37.66 - d.y_m, dx) - np.arctan2(30.34 - d.y_m, dx)))
    d['y_dev'] = (d.y_m - 34.0).abs()
    return d


def _priznaky(d, znama):
    lxg = np.log(d.xG.clip(1e-4, 1 - 1e-4) / (1 - d.xG.clip(1e-4, 1 - 1e-4)))
    F = pd.DataFrame({'lxg': lxg}, index=d.index)
    if znama == 'X':
        F['X'] = d.X
    elif znama == 'Y':
        F['ydev'] = (d.Y - 0.5).abs()
    F['hlava'] = (d.shotType == 'Head').astype(float)
    F['primy_kop'] = (d.situation == 'DirectFreekick').astype(float)
    return F


def _matice(F, meritko):
    Z = F / meritko
    for k in ('hlava', 'primy_kop'):
        Z[k] = F[k] * VAHA_KATEGORII
    return Z.to_numpy(float)


def _dopln(cil, darci, rng):
    """Doplní cil.X / cil.Y z dárců (úplné střely). Vrací kopii."""
    cil = cil.copy()
    typy = {'X': cil.X.isna() & cil.Y.notna(), 'Y': cil.Y.isna() & cil.X.notna(),
            'obe': cil.X.isna() & cil.Y.isna()}
    for typ, maska in typy.items():
        if not maska.any():
            continue
        znama = {'X': 'Y', 'Y': 'X', 'obe': None}[typ]
        Fd = _priznaky(darci, znama)
        meritko = Fd.std().replace(0, 1)
        nn = NearestNeighbors(n_neighbors=K_DARCU).fit(_matice(Fd, meritko))
        _, idx = nn.kneighbors(_matice(_priznaky(cil[maska], znama), meritko))
        vyber = darci.iloc[[rng.choice(r) for r in idx]]
        if typ == 'X':
            cil.loc[maska, 'X'] = vyber.X.to_numpy()
        elif typ == 'Y':
            strana = rng.choice([-1.0, 1.0], size=int(maska.sum()))
            cil.loc[maska, 'Y'] = 0.5 + strana * np.abs(vyber.Y.to_numpy() - 0.5)
        else:
            cil.loc[maska, 'X'] = vyber.X.to_numpy()
            cil.loc[maska, 'Y'] = vyber.Y.to_numpy()
    return cil


def imputuj(vse, m=M_IMPUTACI, seed=42):
    """M doplněných datových sad. Každá imputace bere dárce z bootstrapového výběru úplných střel
    (Approximate Bayesian Bootstrap), takže rozptyl mezi imputacemi zachycuje i nejistotu dárců."""
    rng = np.random.default_rng(seed)
    uplne = vse[vse.xy_chybi == 0]
    sady = []
    for _ in range(m):
        darci = uplne.iloc[rng.integers(0, len(uplne), len(uplne))]
        sady.append(geometrie(_dopln(vse, darci, rng)))
    return sady


def validace_imputace(uplne, seed=0):
    """Na úplných střelách uměle skryje souřadnici a porovná imputovanou vzdálenost se skutečnou."""
    rng = np.random.default_rng(seed)
    pravda = geometrie(uplne)
    vys = {}
    for skryt in ('X', 'Y'):
        chyby, kor = [], []
        for i in range(5):  # 5 složek: dárci jsou vždy jiné střely než ta doplňovaná
            slozka = np.arange(len(uplne)) % 5 == i
            cil = uplne[slozka].copy()
            cil[skryt] = np.nan
            dopl = geometrie(_dopln(cil, uplne[~slozka], rng))
            chyby.append(np.abs(dopl.dist_m.to_numpy() - pravda[slozka].dist_m.to_numpy()))
            kor.append((dopl.dist_m.to_numpy(), pravda[slozka].dist_m.to_numpy()))
        e = np.concatenate(chyby)
        a = np.concatenate([k[0] for k in kor])
        b = np.concatenate([k[1] for k in kor])
        vys[skryt] = {'mae_m': float(e.mean()), 'r': float(np.corrcoef(a, b)[0, 1])}
    return vys


def chybejici_analyza(vse):
    """Závisí chybění souřadnic na výsledku, hráči, situaci nebo roce? (χ² nezávislosti)"""
    vys = {}
    for sloupec in ('result', 'player', 'situation', 'year', 'shotType'):
        tab = pd.crosstab(vse[sloupec], vse.xy_chybi)
        _, p, _, _ = stats.chi2_contingency(tab)
        vys[sloupec] = float(p)
    podle_hrace = vse.groupby('player').xy_chybi.mean().mul(100)
    return {'p': vys, 'hrac_min': (podle_hrace.idxmin(), float(podle_hrace.min())),
            'hrac_max': (podle_hrace.idxmax(), float(podle_hrace.max())),
            'n': int(vse.xy_chybi.sum()), 'goly': int(vse.loc[vse.xy_chybi == 1, 'goal'].sum()),
            'goly_celkem': int(vse.goal.sum()), 'n_celkem': len(vse),
            'chybi_X': int(vse.X.isna().sum()), 'chybi_Y': int(vse.Y.isna().sum()),
            'chybi_obe': int((vse.X.isna() & vse.Y.isna()).sum())}


def rubin(odhady, rozptyly):
    """Rubinova pravidla: odhady a rozptyly jsou pole tvaru (M, k). Vrací (odhad, SE, p)."""
    Q = np.asarray(odhady)
    U = np.asarray(rozptyly)
    m = Q.shape[0]
    q = Q.mean(axis=0)
    W = U.mean(axis=0)
    B = Q.var(axis=0, ddof=1)
    T = W + (1 + 1 / m) * B
    se = np.sqrt(T)
    with np.errstate(divide='ignore', invalid='ignore'):
        r = (1 + 1 / m) * B / W
        df = (m - 1) * (1 + 1 / r) ** 2
    p = 2 * stats.t.sf(np.abs(q / se), df)
    return q, se, p


def konzervativni(model, skupiny, **fit_kw):
    """Fit s klasickými i shlukovanými (podle hráče) chybami; u každého koeficientu se bere VĚTŠÍ SE.

    Proč: střely jednoho hráče nejsou nezávislé → klasické SE jsou příliš optimistické. Jenže hráčů je
    jen 12 a velmi nevyvážených (Barkley třetina vzorku); shlukové SE pak bývají samy podhodnocené
    (u některých koeficientů vyšly užší než klasické). Opatrné pravidlo = brát horší z obou.
    Vrací DataFrame s koeficientem, SE, p a oběma dílčími p.
    """
    m0 = model.fit(**fit_kw)
    m1 = model.fit(cov_type='cluster', cov_kwds={'groups': skupiny}, **fit_kw)
    se = np.maximum(m0.bse, m1.bse)
    t = pd.DataFrame({'b': m0.params, 'se': se, 'se_klasicke': m0.bse, 'se_shlukove': m1.bse,
                      'p': 2 * stats.norm.sf(np.abs(m0.params / se)),
                      'p_klasicke': m0.pvalues, 'p_shlukove': m1.pvalues})
    t.attrs['model'] = m0
    return t


def logit_kons(y, X, hraci):
    return konzervativni(sm.Logit(y, X), pd.factorize(hraci)[0], disp=False, maxiter=300)


def jako_pomery(t):
    """Koeficienty → poměry šancí s 95% IS (bez konstanty)."""
    out = pd.DataFrame({'pomer': np.exp(t.b), 'IS_low': np.exp(t.b - 1.96 * t.se),
                        'IS_high': np.exp(t.b + 1.96 * t.se), 'p': t.p,
                        'p_klasicke': t.p_klasicke, 'p_shlukove': t.p_shlukove}, index=t.index)
    return out.drop('const', errors='ignore')


def kalibrace_xg(vse_op, navrh_kategorie):
    """Góly vs. očekávání understatu na VŠECH střelách bez penalt (i bez souřadnic – xG mají všechny).

    Logit(P(gól)) = logit(xG) + β·kategorie (offset). β = 0: kategorie se proměňuje přesně podle xG;
    β > 0: dává víc gólů, než model čeká. Tím se ptáme, zda typ zakončení / akce / situace
    mění skutečnou úspěšnost nad rámec toho, co už xG zná – a nepotřebujeme k tomu polohu.
    """
    X = navrh_kategorie(vse_op)
    off = np.log(vse_op.xG / (1 - vse_op.xG))
    model = sm.GLM(vse_op.goal, sm.add_constant(X), family=sm.families.Binomial(), offset=off)
    t = jako_pomery(konzervativni(model, pd.factorize(vse_op.player)[0]))
    return t, len(vse_op), int(vse_op.goal.sum()), float(vse_op.xG.sum())


def srovnani_variant(op, sady_op, navrh, efekty_klic):
    """Klíčové efekty (vzdálenost, úhel, hlava) ve čtyřech variantách. Vrací DataFrame (varianta × efekt)."""
    radky = []

    def zapis(varianta, params, se, p, n, goly):
        for k, popis in efekty_klic.items():
            b, s = float(params[k]), float(se[k])
            radky.append({'varianta': varianta, 'efekt': popis, 'pomer': np.exp(b),
                          'IS_low': np.exp(b - 1.96 * s), 'IS_high': np.exp(b + 1.96 * s), 'p': float(p[k]),
                          'n': n, 'goly': goly})

    X = sm.add_constant(navrh(op))
    t0 = logit_kons(op.goal, X, op.player)
    zapis('úplná data, klasické SE', t0.b, t0.se_klasicke, t0.p_klasicke, len(op), int(op.goal.sum()))
    zapis('úplná data, konzervativní SE', t0.b, t0.se, t0.p, len(op), int(op.goal.sum()))
    bez = op[op.player != 'Ross Barkley']
    Xb = sm.add_constant(navrh(bez))
    Xb = Xb.loc[:, (Xb != 0).any()]  # kategorie, které bez Barkleyho nemají žádnou střelu
    t2 = logit_kons(bez.goal, Xb, bez.player)
    zapis('bez Rosse Barkleyho', t2.b, t2.se, t2.p, len(bez), int(bez.goal.sum()))

    odh, roz, sloupce = [], [], None
    for s in sady_op:
        Xs = sm.add_constant(navrh(s))
        sloupce = Xs.columns if sloupce is None else sloupce
        ts = logit_kons(s.goal, Xs[sloupce], s.player)
        odh.append(ts.b.to_numpy())
        roz.append(ts.se.to_numpy() ** 2)
    q, se, p = rubin(odh, roz)
    q, se, p = (pd.Series(v, index=sloupce) for v in (q, se, p))
    zapis('všechny střely, vícenásobná imputace polohy', q, se, p, len(sady_op[0]), int(sady_op[0].goal.sum()))
    return pd.DataFrame(radky)
