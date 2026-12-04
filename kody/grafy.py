# -*- coding: utf-8 -*-
"""
Grafy pro prezentaci a souhrnná čísla (vystupy/vysledky.json). Volá je kody/02_analyza.py.

Každý graf odpovídá jednomu slidu prezentace a jednomu doporučení. Barvy: jedna paleta pro všechny
grafy (modrá = góly / naše data, oranžová = model understatu xG, akvamarínová = třetí řada),
velikost/ intenzita = sekvenční modrá; text je vždy v šedé/černé, ne v barvě řady.
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from mplsoccer import Pitch

CZ_OSA = FuncFormatter(lambda x, _: ('%g' % round(x, 3)).replace('.', ','))
from statsmodels.stats.proportion import proportion_confint

MODRA, ORANZOVA, AKVA, SEDA = '#257de0', '#f47230', '#00b894', '#8c8c8c'
TEXT, TEXT2, MRIZKA = '#191919', '#666666', '#e6e6e6'
SEKVENCE = ['#0d4a78', '#257de0', '#84b0d3', '#c3daeb']  # tmavá = nejvyšší konverze

plt.rcParams.update({
    'font.size': 13, 'axes.titlesize': 15, 'axes.labelsize': 13, 'xtick.labelsize': 12,
    'ytick.labelsize': 12, 'legend.fontsize': 12, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': TEXT,
    'xtick.color': TEXT2, 'ytick.color': TEXT2, 'axes.spines.top': False, 'axes.spines.right': False,
    'savefig.dpi': 200, 'figure.facecolor': 'white', 'axes.facecolor': 'white',
})


def _cz(x, m=1):
    return ('{:.%df}' % m).format(x).replace('.', ',')


def _uloz(fig, cesta):
    fig.savefig(cesta, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return cesta


def _mrizka(ax, osa='y'):
    ax.grid(axis=osa, color=MRIZKA, linewidth=0.8)
    ax.set_axisbelow(True)


# ---------------------------------------------------------------------------------------------
def graf_vzdalenost(op, v, cesta):
    """Konverze podle vzdálenosti: skutečné góly (body s 95% IS) + logit křivka + průměrné xG."""
    hrany = [0, 8, 11, 14, 17, 20, 23, 26, 30, 40]
    pasma = pd.cut(op.dist_m, hrany)
    t = op.groupby(pasma, observed=True).agg(n=('goal', 'size'), g=('goal', 'sum'), xg=('xG', 'mean'),
                                             d=('dist_m', 'mean'))
    lo, hi = proportion_confint(t.g, t.n, method='wilson')
    b0, b1 = v['shluky']['logit_b']
    d = np.linspace(3, 38, 200)
    p = 1 / (1 + np.exp(-(b0 + b1 * d)))

    fig, ax = plt.subplots(figsize=(11, 5.6))
    _mrizka(ax)
    ax.plot(d, 100 * p, color=MODRA, linewidth=2.2, label='logistická regrese: góly ~ vzdálenost')
    ax.errorbar(t.d, 100 * t.g / t.n, yerr=[100 * (t.g / t.n - lo), 100 * (hi - t.g / t.n)], fmt='o',
                color=MODRA, markersize=8, markeredgecolor='white', markeredgewidth=1.5, capsize=0,
                elinewidth=1.4, label='skutečná konverze v pásmu (95% IS)')
    ax.plot(t.d, 100 * t.xg, color=ORANZOVA, linewidth=2, linestyle='--', marker='s', markersize=7,
            markeredgecolor='white', label='průměrné xG understatu v pásmu')
    for prah, vyska in ((0.10, 47), (0.05, 42)):
        x = v['shluky']['prahy'][prah]
        ax.axvline(x, color=SEDA, linewidth=1, linestyle=':')
        ax.text(x + 0.3, vyska, 'model: %d %% při %s m' % (int(prah * 100), _cz(x)), color=TEXT2, fontsize=11)
    ax.text(2.4, 56, 'střel:', color=TEXT2, fontsize=9.5, va='center')
    for _, r in t.iterrows():
        ax.text(r.d, 56, '%d' % r.n, ha='center', va='center', color=TEXT2, fontsize=9.5)
    ax.set_xlabel('Vzdálenost od středu branky (m)')
    ax.set_ylabel('Pravděpodobnost gólu (%)')
    ax.set_ylim(0, 58)
    ax.set_yticks(range(0, 51, 10))
    ax.set_xlim(2, 39)
    ax.legend(frameon=False, loc='center right', bbox_to_anchor=(1, 0.5))
    ax.set_title('Každý metr navíc snižuje šanci na gól – data i model understatu se shodují',
                 loc='left', color=TEXT, fontweight='bold')
    return _uloz(fig, cesta)


def graf_typy_pozic(op, v, cesta):
    """Mapa útočné poloviny: střely obarvené typem pozice (Ward), barva = konverze; vpravo tabulka."""
    sh = v['shluky']
    t = sh['tabulka']
    poradi = list(t.sort_values('konverze_pct', ascending=False).index)
    barvy = dict(zip(poradi, SEKVENCE))
    stitky = sh['stitky']

    fig = plt.figure(figsize=(13, 6.2))
    ax = fig.add_axes([0.0, 0.0, 0.55, 1.0])
    pitch = Pitch(pitch_type='custom', pitch_length=105, pitch_width=68, half=True, line_color='#9a9a9a',
                  linewidth=1.2, pitch_color='white', goal_type='line')
    pitch.draw(ax=ax)
    for jm in reversed(poradi):
        s = op[stitky == jm]
        ax.scatter(s.x_m, s.y_m, s=26, color=barvy[jm], edgecolors='white', linewidths=0.6, zorder=3)
        g = s[s.goal == 1]
        ax.scatter(g.x_m, g.y_m, s=60, facecolors='none', edgecolors=TEXT, linewidths=1.1, zorder=4)
    for jm in poradi:
        s = op[stitky == jm]
        ax.text(s.x_m.median(), s.y_m.median(), jm, ha='center', va='center', fontsize=11, fontweight='bold',
                color=TEXT, zorder=5, bbox=dict(facecolor='white', alpha=0.85, edgecolor='none', pad=2))
    ax.set_title('Střely podle typu pozice (kroužek = gól)', loc='left', color=TEXT, fontweight='bold')

    ax2 = fig.add_axes([0.60, 0.12, 0.38, 0.72])
    _mrizka(ax2, 'x')
    y = np.arange(len(poradi))[::-1]
    for yi, jm in zip(y, poradi):
        r = t.loc[jm]
        ax2.barh(yi, r.konverze_pct, color=barvy[jm], height=0.6)
        ax2.plot([r.konverze_IS_low, r.konverze_IS_high], [yi, yi], color=TEXT, linewidth=1.4)
        ax2.text(r.konverze_IS_high + 0.8, yi, '%s %%  (%d z %d)' % (_cz(r.konverze_pct), r.goly, r.pocet),
                 va='center', fontsize=11, color=TEXT)
    ax2.axvline(sh['prumer_pct'], color=SEDA, linestyle='--', linewidth=1)
    ax2.text(sh['prumer_pct'] + 0.4, -0.62, 'průměr %s %%' % _cz(sh['prumer_pct']), color=TEXT2, fontsize=10.5)
    ax2.set_ylim(-0.75, len(poradi) - 0.4)
    ax2.set_yticks(y)
    ax2.set_yticklabels(['%s\n%s m' % (jm, _cz(t.loc[jm, 'prum_vzdalenost_m'])) for jm in poradi])
    ax2.set_xlabel('Konverze (% střel, které skončily gólem), 95% IS')
    ax2.set_xlim(0, 36)
    ax2.set_title('Konverze podle typu pozice', loc='left', color=TEXT, fontweight='bold')
    return _uloz(fig, cesta)


def graf_hloubka_sirka(op, v, cesta):
    """Faktorová analýza: zátěže (co je hloubka a co šířka) + poměr šancí gólu na 1 SD faktoru."""
    st = v['struktura']
    z = st['zateze']
    f = st['faktory']
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 4.8), gridspec_kw={'width_ratios': [1.15, 1]})
    nazvy = {'dist_m': 'vzdálenost', 'angle_deg': 'úhel', 'y_dev': 'odchylka od osy'}
    y = np.arange(len(z))[::-1]
    a1.barh(y + 0.18, z['hloubka'], height=0.34, color=MODRA, label='faktor „hloubka“')
    a1.barh(y - 0.18, z['šířka'], height=0.34, color=AKVA, label='faktor „šířka“')
    a1.axvline(0, color='#999999', linewidth=0.8)
    a1.set_yticks(y)
    a1.set_yticklabels([nazvy[i] for i in z.index])
    a1.set_xlim(-1, 1)
    a1.set_xlabel('Zátěž po rotaci Varimax')
    _mrizka(a1, 'x')
    a1.legend(frameon=False, loc='lower left', fontsize=11)
    a1.set_title('Dvě osy polohy', loc='left', color=TEXT, fontweight='bold')

    y2 = np.array([1, 0])
    for yi, (k, barva, popis) in zip(y2, [('hloubka', MODRA, 'hloubka\n(+1 SD = blíž)'),
                                          ('sirka', AKVA, 'šířka\n(+1 SD = víc z boku)')]):
        r = f.loc[k]
        a2.plot([r.IS_low, r.IS_high], [yi, yi], color=TEXT, linewidth=1.6)
        a2.plot(r.OR_na_1SD, yi, 'o', color=barva, markersize=12, markeredgecolor='white', markeredgewidth=1.5)
        a2.text(r.IS_high * 1.06, yi, '%s×   p %s' % (_cz(r.OR_na_1SD, 2),
                                                   '< 0,001' if r.p < 0.001 else '= ' + _cz(r.p, 3)),
                va='center', fontsize=11.5, color=TEXT)
    a2.axvline(1, color=SEDA, linestyle='--', linewidth=1)
    a2.set_xlim(0.4, 4.2)
    a2.xaxis.set_major_formatter(CZ_OSA)
    a2.set_yticks(y2)
    a2.set_yticklabels(['hloubka\n(+1 SD = blíž)', 'šířka\n(+1 SD = víc z boku)'])
    a2.set_ylim(-0.6, 1.6)
    a2.set_xlabel('Poměr šancí gólu na 1 SD faktoru (95% IS)')
    a1.xaxis.set_major_formatter(CZ_OSA)
    _mrizka(a2, 'x')
    a2.set_title('Co z toho rozhoduje o gólu', loc='left', color=TEXT, fontweight='bold')
    fig.tight_layout()
    return _uloz(fig, cesta)


def graf_zakonceni(op, v, cesta):
    """Hlava vs. noha: odkud se střílí (boxplot vzdálenosti) a hrubá konverze vs. efekt ze stejného místa."""
    zk = v['zakonceni']
    typy = ['RightFoot', 'LeftFoot', 'Head']
    nazvy = {'RightFoot': 'pravá noha', 'LeftFoot': 'levá noha', 'Head': 'hlava'}
    barvy = {'RightFoot': MODRA, 'LeftFoot': AKVA, 'Head': ORANZOVA}
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 5))
    data = [op.loc[op.shotType == t, 'dist_m'] for t in typy]
    bp = a1.boxplot(data, vert=False, widths=0.5, patch_artist=True, showfliers=False,
                    medianprops=dict(color=TEXT, linewidth=1.6))
    for patch, t in zip(bp['boxes'], typy):
        patch.set_facecolor(barvy[t])
        patch.set_alpha(0.85)
        patch.set_edgecolor('white')
    a1.set_yticks([1, 2, 3])
    a1.set_yticklabels(['%s\n(n = %d)' % (nazvy[t], len(d)) for t, d in zip(typy, data)])
    a1.set_xlabel('Vzdálenost střely (m)')
    _mrizka(a1, 'x')
    a1.set_title('Odkud se střílí (MANOVA Pillai p < 0,001)', loc='left', color=TEXT, fontweight='bold')

    t = zk['tabulka']
    y = np.array([2, 1, 0])
    for yi, typ in zip(y, typy):
        r = t.loc[typ]
        a2.barh(yi, r.konverze_pct, color=barvy[typ], height=0.55)
        a2.plot([r.konverze_IS_low, r.konverze_IS_high], [yi, yi], color=TEXT, linewidth=1.4)
        a2.text(r.konverze_IS_high + 0.6, yi, '%s %% (%d z %d)' % (_cz(r.konverze_pct), r.goly, r.pocet),
                va='center', fontsize=11, color=TEXT)
    a2.set_yticks(y)
    a2.set_yticklabels([nazvy[x] for x in typy])
    a2.set_xlim(0, 30)
    a2.set_xlabel('Hrubá konverze (%), 95% IS')
    _mrizka(a2, 'x')
    g = v['modely']['gol'].loc['hlava (vs. pravá noha)']
    a2.text(29.5, 0.5, 'Ze stejného místa: hlava %s× šance nohy\n[%s–%s], p = %s'
            % (_cz(g.pomer, 2), _cz(g.IS_low, 2), _cz(g.IS_high, 2), _cz(g.p, 3)),
            ha='right', va='center', fontsize=11, color=TEXT,
            bbox=dict(facecolor='#f4f4f4', edgecolor='none', pad=5))
    a2.set_title('Jak často to skončí gólem', loc='left', color=TEXT, fontweight='bold')
    fig.tight_layout()
    return _uloz(fig, cesta)


def graf_akce_situace(op, v, cesta):
    """Ze stejného místa: co říkají skutečné góly (modře, konzervativní IS) a co model understatu (oranžově)."""
    gol, xg = v['modely']['gol'], v['modely']['xg']
    radky = ['centr (vs. přihrávka)', 'klička (vs. přihrávka)', 'dorážka (vs. přihrávka)',
             'souboj ve vzduchu (vs. přihrávka)', 'přihrávka lobem (vs. přihrávka)',
             'po rohu (vs. otevřená hra)', 'přímý kop (vs. otevřená hra)', 'standardka (vs. otevřená hra)']
    fig, ax = plt.subplots(figsize=(12, 6.4))
    y = np.arange(len(radky))[::-1]
    for yi, r in zip(y, radky):
        g, x = gol.loc[r], xg.loc[r]
        ax.plot([g.IS_low, g.IS_high], [yi + 0.15, yi + 0.15], color=MODRA, linewidth=1.8)
        ax.plot(g.pomer, yi + 0.15, 'o', color=MODRA, markersize=9, markeredgecolor='white', markeredgewidth=1.4)
        ax.plot([x.IS_low, x.IS_high], [yi - 0.15, yi - 0.15], color=ORANZOVA, linewidth=1.8)
        ax.plot(x.pomer, yi - 0.15, 's', color=ORANZOVA, markersize=8, markeredgecolor='white',
                markeredgewidth=1.4)
        ax.text(19, yi + 0.15, 'p = %s' % _cz(g.p, 2), va='center', fontsize=10, color=TEXT2)
    ax.axvline(1, color=SEDA, linestyle='--', linewidth=1)
    ax.set_xscale('log')
    ax.set_xticks([0.1, 0.25, 0.5, 1, 2, 4, 8])
    ax.set_xticklabels(['0,1', '0,25', '0,5', '1', '2', '4', '8'])
    ax.set_xlim(0.03, 32)
    ax.set_yticks(y)
    ax.set_yticklabels([r.replace(' (vs. ', '\n(vs. ') for r in radky], fontsize=11)
    ax.plot([], [], 'o-', color=MODRA, label='skutečné góly (logit, konzervativní 95% IS)')
    ax.plot([], [], 's-', color=ORANZOVA, label='model understatu (xG)')
    ax.legend(frameon=False, loc='upper left', bbox_to_anchor=(0, 1.1), ncol=2)
    ax.set_xlabel('Poměr šancí při stejné poloze a typu zakončení (log. osa; 1 = žádný rozdíl)')
    _mrizka(ax, 'x')
    return _uloz(fig, cesta)


def graf_strelci(op, v, cesta):
    """Hráči (jen otevřená hra): podíl střel zpoza vápna × průměrné xG, barva = role."""
    t = v['strelci']['tabulka']
    barvy = {'střední záložník': MODRA, 'křídlo': AKVA, 'obránce': ORANZOVA, 'útočník': SEDA}
    fig, ax = plt.subplots(figsize=(11.5, 6))
    _mrizka(ax, 'both')
    for role, s in t.groupby('role'):
        ax.scatter(s.podil_z_daleka_pct, s.prum_xG, s=40 + 3 * s.pocet, color=barvy[role],
                   edgecolors='white', linewidths=1.5, label=role, zorder=3)
    posun = {'Jack Grealish': (10, -16), 'Matt Targett': (-10, -16), 'Bertrand Traoré': (-12, 10)}
    for jm, r in t.iterrows():
        dx, dy = posun.get(jm, (8, 6))
        ax.annotate('%s (%d)' % (jm, r.pocet), (r.podil_z_daleka_pct, r.prum_xG), xytext=(dx, dy),
                    textcoords='offset points', fontsize=10.5, color=TEXT, ha='right' if dx < 0 else 'left')
    ax.yaxis.set_major_formatter(CZ_OSA)
    ax.set_xlabel('Podíl střel zpoza vápna (> 16,5 m), %')
    ax.set_ylabel('Průměrné xG na střelu')
    ax.set_xlim(10, 100)
    ax.legend(frameon=False, title='role (velikost = počet střel)', loc='upper right')
    ax.set_title('Střelci ve hře (bez standardních situací)', loc='left', color=TEXT, fontweight='bold')
    return _uloz(fig, cesta)


def graf_robustnost(op, v, cesta):
    """Tři klíčové efekty ve čtyřech variantách analýzy."""
    var = v['robustnost']['varianty']
    efekty = ['vzdálenost (+1 m)', 'úhel (+10°)', 'hlava (vs. pravá noha)']
    varianty = list(dict.fromkeys(var.varianta))
    barvy = [SEDA, MODRA, AKVA, ORANZOVA]
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.6), sharey=True)
    for ax, ef in zip(axes, efekty):
        s = var[var.efekt == ef].set_index('varianta').loc[varianty]
        y = np.arange(len(varianty))[::-1]
        for yi, (vr, r), b in zip(y, s.iterrows(), barvy):
            ax.plot([r.IS_low, r.IS_high], [yi, yi], color=b, linewidth=2)
            ax.plot(r.pomer, yi, 'o', color=b, markersize=10, markeredgecolor='white', markeredgewidth=1.4)
            ax.text(r.pomer, yi + 0.22, '%s× (p = %s)' % (_cz(r.pomer, 2), _cz(r.p, 3)), ha='center',
                    fontsize=9.5, color=TEXT)
        ax.axvline(1, color=SEDA, linestyle='--', linewidth=1)
        ax.set_xscale('log')
        _mrizka(ax, 'x')
        ax.set_title(ef, loc='left', color=TEXT, fontweight='bold')
        ax.set_ylim(-0.6, len(varianty) - 0.3)
        if ef.startswith('hlava'):
            ax.set_xticks([0.03, 0.1, 0.3, 1, 2])
            ax.set_xticklabels(['0,03', '0,1', '0,3', '1', '2'])
        elif ef.startswith('vzd'):
            ax.set_xticks([0.8, 0.9, 1.0])
            ax.set_xticklabels(['0,8', '0,9', '1'])
        else:
            ax.set_xticks([0.8, 1, 1.5, 2])
            ax.set_xticklabels(['0,8', '1', '1,5', '2'])
    axes[0].set_yticks(np.arange(len(varianty))[::-1])
    axes[0].set_yticklabels([vr.replace(', ', ',\n') for vr in varianty], fontsize=10.5)
    fig.supxlabel('Poměr šancí gólu (95% IS, log. osa; 1 = žádný efekt)', fontsize=12)
    fig.tight_layout()
    return _uloz(fig, cesta)


def vsechny(op, v, slozka):
    print('\n[G] Grafy pro prezentaci')
    soubory = []
    for funkce, jmeno in [(graf_vzdalenost, 'graf_vzdalenost.png'), (graf_typy_pozic, 'graf_typy_pozic.png'),
                          (graf_hloubka_sirka, 'graf_hloubka_sirka.png'), (graf_zakonceni, 'graf_zakonceni.png'),
                          (graf_akce_situace, 'graf_akce_situace.png'), (graf_strelci, 'graf_strelci.png'),
                          (graf_robustnost, 'graf_robustnost.png')]:
        soubory.append(funkce(op, v, slozka / jmeno))
        print('    uloženo: %s' % jmeno)
    return soubory


# ---------------------------------------------------------------------------------------------
def _f(x):
    """JSON-bezpečné číslo."""
    try:
        x = float(x)
        return None if not np.isfinite(x) else x
    except (TypeError, ValueError):
        return x


def _tab(df):
    return {str(i): {str(k): _f(val) if not isinstance(val, str) else val for k, val in r.items()}
            for i, r in df.iterrows()}


def souhrn(vse, op, v):
    """Všechna čísla, která cituje prezentace (kody/vytvor_prezentaci.py)."""
    sh, zk, md, st, hr, rb = v['shluky'], v['zakonceni'], v['modely'], v['struktura'], v['strelci'], v['robustnost']
    tym = pd.Series(np.where(vse.h_a == 'h', vse.h_team, vse.a_team)).value_counts()
    lo, hi = proportion_confint(int(op.goal.sum()), len(op), method='wilson')
    return {
        'vzorek': {'n_raw': 1000, 'vlastni_goly': 2, 'n_vse': len(vse) + v['chybi']['n'],
                   'n_xy': len(vse), 'n_op': len(op), 'goly_op': int(op.goal.sum()),
                   'konverze_op': 100 * float(op.goal.mean()), 'IS': [100 * lo, 100 * hi],
                   'xg_op': float(op.xG.sum()), 'hraci': int(vse.player.nunique()),
                   'roky': [int(vse.year.min()), int(vse.year.max())],
                   'barkley_pct': 100 * float((op.player == 'Ross Barkley').mean()), 'penalty': int(vse.is_penalty.sum()),
                   'tymy': {k: int(n) for k, n in tym.head(4).items()}},
        'chybi': {k: _f(val) if not isinstance(val, (dict, tuple, list)) else val
                  for k, val in v['chybi'].items()},
        'diag': {'hz': v['diag']['hz'], 'hz_p': v['diag']['hz_p'], 'levene_p': v['diag']['levene_p'],
                 'odlehle_pct': v['diag']['odlehle_pct']},
        'struktura': {'kmo': st['kmo'], 'var': [float(x) for x in st['var']],
                      'rho_dist_uhel': float(st['kor'].loc['dist_m', 'angle_deg']),
                      'faktory': _tab(st['faktory']), 'zateze': _tab(st['zateze']),
                      'parc_gol': list(st['parc']['goal'])},
        'shluky': {'tabulka': _tab(sh['tabulka'].drop(columns=['rozhodnuti'])),
                   'rozhodnuti': sh['tabulka'].rozhodnuti.to_dict(), 'silueta': sh['silueta'],
                   'ari': sh['ari'], 'chi2': sh['chi2'], 'p_chi2': sh['p_chi2'], 'prumer': sh['prumer_pct'],
                   'OR_m': sh['OR_m'], 'prahy': {str(k): x for k, x in sh['prahy'].items()},
                   'presun20': sh['presun'][0.20], 'podil_slabe': sh['podil_slabe_pct']},
        'zakonceni': {'tabulka': _tab(zk['tabulka']), 'pillai': list(zk['pillai']), 'box_p': zk['box_p'],
                      'p_chi2': zk['p_chi2'], 'welch': {k: list(x) for k, x in zk['welch'].items()}},
        'modely': {'gol': _tab(md['gol']), 'xg': _tab(md['xg']), 'auc': {k: x[0] for k, x in md['auc'].items()},
                   'pseudo_r2': md['pseudo_r2'], 'r2_xg': md['r2_xg'], 'akce': _tab(md['akce']),
                   'situace': _tab(md['situace'])},
        'strelci': {'tabulka': _tab(hr['tabulka']), 'H': hr['H'], 'p': hr['p'], 'uvnitr': hr['uvnitr'],
                    'p_role': hr['p_role']},
        'robustnost': {'varianty': rb['varianty'].to_dict(orient='records'),
                       'konverze_pozic_mi': _tab(rb['konverze_pozic_mi']), 'kalibrace': _tab(rb['kalibrace']),
                       'n_vse': rb['n_vse'], 'goly_vse': rb['goly_vse'], 'xg_vse': rb['xg_vse']},
        'citlivost_h': {'%s_%g' % k: x[0.10] for k, x in v['citlivost_h'].items()},
    }
