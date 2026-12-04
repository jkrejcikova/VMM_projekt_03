# Podklad k obhajobě: katalog metod, výsledků a rozhodnutí

*Čísla odpovídají aktuálnímu běhu `kody/02_analyza.py`. Úplné tabulky jsou v `vystupy/doporuceni_pro_trenery.md` (přílohy E–G), surová čísla ve `vystupy/vysledky.json`. Pokud se data nebo kód změní, platí čísla z těchto souborů, ne z tohoto přehledu. Odpovědi na pravděpodobné otázky komise jsou na konci `prezentace/scenar_prezentace.md`.*

## 1. Data a předzpracování

| Krok | Rozhodnutí | Proč |
| :-- | :-- | :-- |
| Vlastní góly (2) | vyřazeny | nejsou střelou útočícího hráče |
| Penalty (6) | vyřazeny ze všech modelů | jiný typ zakončení, xG 0,76 |
| `NA` / `None` v `player_assisted` / `lastAction` | načítáno s `keep_default_na=False` | jde o hodnoty „bez asistence“ / „samostatná akce“, ne o chybějící data |
| `h_goals`, `a_goals`, identifikátory | odstraněny | konečné skóre by znamenalo únik informace z budoucnosti |
| Chybějící X nebo Y (263 střel, 27 gólů) | **nevyřazeny**: `data/all_shots.csv` s příznakem `xy_chybi` | viz níže |
| Souřadnice | X·105, Y·68 m; branka [105; 34], šířka 7,32 m | vzdálenost, úhel výhledu na branku, boční odchylka |

**Vzorek:** kariérní střely 12 hráčů kádru Aston Villy 2020/21 (2014–2020; Aston Villa 309, Everton 181, Lyon 131, Chelsea 79 střel se souřadnicemi). Nejde o „více lig“ ani o jeden tým v jedné sezóně.

**Chybějící souřadnice.** Chybí X: 98, Y: 177, obě: 12. Chybění nezávisí na výsledku (χ² p = 0,92), situaci (0,52) ani roku (0,69), mírně ale na hráči (p = 0,025). Postup:
1. Prostorové metody (shlukování, MANOVA, mapy) pracují s 729 úplnými střelami bez penalt.
2. Analýzy bez polohy (góly vs. xG podle kategorií) běží na všech 992 střelách bez penalt.
3. Vícenásobná imputace polohy (kNN hot-deck, M = 20, Approximate Bayesian Bootstrap) jako kontrola robustnosti. Dárce je jedna z 5 nejpodobnějších úplných střel podle známé souřadnice, logitu xG, hlavičky a přímého kopu. Validace se skrytou souřadnicí: chyba vzdálenosti 3,3 m (chybí X, r = 0,78) a 1,6 m (chybí Y, r = 0,94). Odhady jsou sloučené Rubinovými pravidly.

**Role xG.** Jde o výstup cizího modelu (understat), spočítaný z polohy. Nevstupuje do PCA ani do shlukování a v modelu gólu není prediktorem. Slouží jen ke srovnání (regrese logitu xG) a jako offset v kalibračním modelu.

## 2. Katalog metod a výsledků (729 střel bez penalt, 60 gólů)

| # | Metoda | Otázka | Výsledek | Důsledek |
| :-- | :-- | :-- | :-- | :-- |
| 1 | Shapiro-Wilk (vzdálenost, úhel, odchylka, xG) | jednorozměrná normalita? | zamítnuta u všech (p < 0,001) | robustní metody |
| 2 | Henze-Zirkler, Mahalanobis D² vs. χ²(3) | vícerozměrná normalita? | HZ = 25,9, p < 0,001; 4,0 % odlehlých (97,5% kvantil) | Pillaiova stopa, ne diskriminační analýza |
| 3 | Levene (medián) | shodné rozptyly vzdálenosti podle zakončení? | p < 0,001 | Welchova ANOVA, Games-Howell |
| 4 | Spearman, parciální Spearman | jak spolu souvisí poloha a gól? | vzdálenost–úhel ρ = −0,78; úhel–gól při stejné vzdálenosti r = 0,055, p = 0,14 | úhel je podřízený vzdálenosti |
| 5 | KMO, Bartlett, PCA | kolik os má poloha? | KMO = 0,54; Bartlett χ² = 906,5; PC1 70 %, PC2 24 % | 2 osy (dané konstrukcí: tři funkce dvou souřadnic) |
| 6 | Faktorová analýza (Varimax) + logit na skórech | rozhoduje hloubka, nebo šířka? | hloubka 2,07× na 1 SD [1,55–2,76]; šířka 0,87×, p = 0,38 | doporučení 2 |
| 7 | Ward (k = 4), K-means, silueta, χ² | jaké typy pozic existují? | konverze 19,8 / 6,9 / 5,4 / 2,8 %, χ² = 39,1, p < 0,001; silueta 0,36, ARI 0,40 | doporučení 1, tabulka D; shluky = typologie |
| 8 | Logit gól ~ vzdálenost | kde je hranice? | OR 0,877/m; pod 10 % v 15,6 m, pod 5 % v 21,3 m | „střílet do 16 m“ |
| 9 | Boxův M, MANOVA | liší se zakončení polohou? | Box χ² = 90,5, p < 0,001; Pillai = 0,193, p < 0,001 | doporučení 4 |
| 10 | Welchova ANOVA, Games-Howell | které dvojice se liší? | vzdálenost F = 181,0; hlava vs. obě nohy p < 0,001; pravá vs. levá p = 0,088 | hlava jde z ~11 m, nohy z ~20 m |
| 11 | Logit gólu (vzdálenost, úhel, zakončení, akce, situace), konzervativní SE, Holm | co rozhoduje ze stejného místa? | vzdálenost 0,90×/m (p = 0,006), úhel 1,44×/10° (p = 0,025), hlava 0,17× (p = 0,040); akce a situace po Holmovi nic | doporučení 2–5 |
| 12 | Regrese logitu xG (HC3) | jak to vidí understat? | R² = 0,79; centr 0,59×, klička 1,17× | jen srovnání, ne důkaz |
| 13 | Logit gólu s offsetem logit(xG), 992 střel | proměňuje se kategorie jinak, než čeká xG? | po Holmovi nic průkazné (rohy 3,1×, p = 0,044 → 0,53) | rohy = pravděpodobně série |
| 14 | Křížově validované AUC (5 × 20) | stačí vzdálenost? | xG 0,739; vzdálenost 0,730; plný model 0,709 | s 60 góly nelze přínos dalších proměnných prokázat |
| 15 | Kruskal-Wallis (jen otevřená hra) | liší se hráči výběrem pozic i uvnitř role? | celkem p < 0,001; mezi rolemi p < 0,001; křídla p = 0,38; střední záložníci p = 0,003 | doporučení 6 |
| 16 | Nadaraya-Watson, bodový z-test | kde na hřišti? | mapy v sekci C; h = 8 m pro čitelnost, citlivost při h = 3 m | pořadí zakončení se nemění |

## 3. Robustnost klíčových efektů

| varianta | vzdálenost (+1 m) | úhel (+10°) | hlava | střel / gólů |
| :-- | :-- | :-- | :-- | :-- |
| úplná data, konzervativní SE | 0,90×, p = 0,006 | 1,44×, p = 0,025 | 0,17×, p = 0,040 | 729 / 60 |
| bez Rosse Barkleyho | 0,87×, p = 0,004 | 1,26×, p = 0,20 | 0,19×, p = 0,062 | 470 / 45 |
| všechny střely, vícenásobná imputace | 0,91×, p = 0,011 | 1,43×, p = 0,021 | 0,21×, p = 0,025 | 992 / 87 |

**Konzervativní SE:** u každého koeficientu se bere větší z klasické chyby a chyby shlukované podle hráče. S 12 nevyváženými shluky (Barkley 36 %) jsou shlukové chyby samy nespolehlivé a u některých koeficientů vyšly užší než klasické.

**Síla důkazu v doporučeních:** *silný* = průkazné ve všech variantách (vzdálenost); *střední* = stabilní směr, ale v některé variantě p ≥ 0,05 (úhel, hlava, rozdíly mezi střelci); *nedoloženo* = po korekci na mnohonásobné testování nic (akce, situace).

## 4. Co se oproti předchozí verzi změnilo a proč

| Dříve | Nyní | Důvod |
| :-- | :-- | :-- |
| „Náš model (AUC 0,776) překonává xG (0,746)“ | křížově validované AUC 0,73 vs. 0,74, srovnatelné | 0,776 bylo AUC na trénovacích datech |
| Tukey HSD | Games-Howell | Levene zamítl shodu rozptylů |
| k = 3 shluky včetně xG | k = 4, bez xG | xG je z polohy spočítané; shluky by kopírovaly model xG |
| Penalty ve vzorku | vyřazeny | jiný typ zakončení |
| Střely bez souřadnic zahozeny | ponechány, imputace a analýzy bez polohy | vypadlo by 30 % gólů a chybění závisí na hráči |
| Doporučení k centru a kličce z regrese xG | doporučení z gólů; xG jen srovnání | regrese xG popisuje model understatu, ne realitu |
| Klasické SE, žádná korekce | konzervativní SE, Holm, varianta bez Barkleyho | závislost střel téhož hráče, mnohonásobné testování |
| Srovnání všech hráčů dohromady | jen otevřená hra, uvnitř role | rozdíl stoper × záložník je dán rolí |
| „Simpsonův paradox“ u hlaviček | zavádějící proměnná (confounding) | směr se neotáčí, hlava je horší i v hrubém srovnání |
| „+28 % gólů“ | „až +28 %, horní mez“ | z dálky se často střílí, protože bližší možnost nebyla |
| PCA a FA jako „objev latentních faktorů“ | potvrzení dvou os dané konstrukcí | tři proměnné jsou funkcemi dvou souřadnic (KMO 0,54) |
