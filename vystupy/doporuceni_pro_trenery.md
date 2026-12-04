# Doporučení pro trenéry: střelecká úspěšnost

*Text generuje skript `kody/02_analyza.py` ze souboru `data/clean_shots.csv`; každé číslo se při spuštění přepočítá. Doporučení platí pro hru bez penalt. U každého doporučení je uvedeno, ze kterého kroku vícerozměrné analýzy vychází (podrobnosti v příloze E).*

**Vzorek:** 729 střel bez penalt od 12 hráčů z let 2014–2020. Nejde o jeden tým, ale o kariérní střely hráčů jednoho kádru (Aston Villa 309, Everton 181, Lyon 131, Chelsea 79). Padlo 60 gólů, konverze 8,2 % (95% IS 6,4–10,5 %). Hráči dali 0,98 gólu na 1,00 očekávaného gólu (xG), tedy prakticky přesně podle kvality šancí. **Rezerva je proto ve výběru pozic, ne v samotném zakončení.**


---

## A. Shrnutí na jednu stránku

1. **O gólu rozhoduje hlavně hloubka, tedy jak blízko se střílí.** Shluková analýza dělí střely do 4 typů pozic. Z pozice „blízko“ (průměrně 10,6 m) se promění 19,8 % střel, z ostatních 2,8–6,9 %. Přitom 77,8 % střel padá z pozic s podprůměrnou konverzí.
2. **Úhel pomáhá, ale méně než přiblížení.** Faktorová analýza rozkládá polohu na hloubku a šířku; o 1 SD bližší pozice zvyšuje šanci na gól 2,07×, šířka sama průkazně nepůsobí (p = 0,382). Při stejné vzdálenosti dává 10° úhlu navíc zhruba tolik jako přiblížení o 3,5 m.
3. **Centr se vyplácí tím, kam dostane střelce, ne sám o sobě.** Ze stejného místa má střela po centru 0,59× kvalitu šance po přihrávce; po kličce 1,17×.
4. **Hlavička je záloha.** Hlavičky jdou z bližších pozic (průměrně 11,0 m proti 21,1 m u nohou), ale ze stejného místa mají 0,49× hodnotu střely nohou.
5. **Na sledování stačí vzdálenost střely.** Další proměnné předpověď gólu nezlepší (křížově validované AUC 0,730 pro vzdálenost, nejvýš 0,731 s dalšími proměnnými).

---

## B. Doporučení

### 1. Vybírejte pozici: střílet do 16 m, z dálky jen výjimečně
*Vychází z: krok 3 (shlukování pozic), krok 2 (faktorová analýza), jednorozměrný logit vzdálenosti.*

**Co říkají data.** Wardovo shlukování podle vzdálenosti, úhlu a boční odchylky (bez xG) dává tyto typy pozic: **blízko** (10,6 m, 22 % střel, konverze 19,8 %); **vápno – bok** (16,8 m, 28 % střel, konverze 6,9 %); **dálka – osa** (25,2 m, 20 % střel, konverze 5,4 %); **dálka – bok** (25,7 m, 30 % střel, konverze 2,8 %). Konverze se mezi nimi průkazně liší (χ² = 39,1, p < 0,001). Pravděpodobnost gólu klesá pod 10 % ve 15,6 m a pod 5 % ve 21,3 m (každý metr navíc: poměr šancí 0,877, p < 0,001).
**Velikost páky** (aritmetika, ne předpověď): kdyby se 20 % střel z podprůměrných pozic (vápno – bok, dálka – osa, dálka – bok) přesunulo do nadprůměrných, bylo by to 10,5 gólu na 100 střel místo 8,2, tedy **+28 %**.
**Co s tím na hřišti.** (a) Do zápasového plánu jasné kritérium: střelba do 16 m; dál jen při volném prostoru, přečíslení nebo dorážce. (b) Hra 6 na 5 na polovině hřiště, gól do 16 m za 3 body, z dálky za 1 bod. (c) Po zápase každému ukázat rozložení jeho střel podle typů pozic (tabulka D).
**Na co nezapomenout.** Data obsahují jen střely, ne akce, které střelou neskončily; přihrávka místo střely může skončit ztrátou. Hranici berte jako pravidlo k ověření v tréninku.
**Priorita: nejvyšší** — největší objem střel z nevýhodných pozic.

### 2. Přihrávka na osu se vyplatí, nejvíc když střelce zároveň přiblíží
*Vychází z: krok 2 (Spearman, parciální korelace, PCA a faktorová analýza), krok 5 (modely).*

**Co říkají data.** Vzdálenost, úhel a boční odchylka jsou silně provázané (Spearman vzdálenost–úhel r = -0,78). PCA ukazuje, že první komponenta vysvětluje 70 % rozptylu polohy a druhá 24 %. Faktorová analýza (Varimax) je pojmenuje jako **hloubku** a **šířku**: na 1 SD hloubky (blíž k brance) roste šance na gól 2,07× [1,55–2,76], na 1 SD šířky 0,87× [0,64–1,19], p = 0,382. Při stejné vzdálenosti úhel zvyšuje kvalitu šance (xG) 1,45× [1,33–1,58], p < 0,001 na každých 10°; pro skutečné góly je efekt průkazný (1,44× [1,05–1,99], p = 0,025) a parciální korelace úhlu s gólem očištěná o vzdálenost je r = 0,055 (p = 0,141).
**Co z toho plyne.** Samotná boční poloha o gólu nerozhoduje; rozhoduje, jak velkou část branky střelec vidí, a ta závisí hlavně na vzdálenosti. Při stejné vzdálenosti odpovídá 10° úhlu navíc přiblížení zhruba o 3,5 m. Přihrávka z boku na osu proto pomáhá, ale nejvíc tehdy, když střelce zároveň **přiblíží**. Důkaz pro úhel je smíšený: v modelu kvality šance jasný, u skutečných gólů hraniční (model p = 0,025, parciální korelace p = 0,141).
**Co s tím na hřišti.** (a) Z ostrého úhlu u brankové čáry nestřílet, ale stáhnout míč zpět před branku, do pozice „blízko“. (b) Cvik na rozhodnutí střela × přihrávka při nájezdu z křídla, s bodem jen za gól z pozice do 16 m.
**Priorita: střední** — efekt existuje, ale je podřízený hloubce.

### 3. Centr používejte k dostání se blíž, ne jako cíl; kličku neomezujte
*Vychází z: krok 5 (logistická regrese gólu a regrese kvality šance při stejné poloze).*

**Co říkají data.** Bez ohledu na polohu jde střela po centru z 11,5 m (po přihrávce z 21,9 m), proto má vyšší průměrné xG (0,150 proti 0,062). **Při stejné poloze, typu zakončení a situaci** je ale kvalita šance po centru 0,59× [0,49–0,72], p < 0,001 oproti přihrávce, po souboji ve vzduchu 0,30× [0,22–0,40], p < 0,001 a po přihrávce lobem 0,69× [0,57–0,84], p < 0,001. Po kličce je naopak 1,17× [1,01–1,36], p = 0,035 a dorážka se od přihrávky neliší (0,90× [0,65–1,25], p = 0,524). Na skutečných gólech jsou tytéž směry vidět, ale při 60 gólech jsou intervaly široké (centr 0,50× [0,17–1,47], p = 0,209, klička 0,46× [0,13–1,63], p = 0,229).
**Co z toho plyne.** Vysoký centr je dobrý prostředek, jak dostat míč do blízké zóny, ale z téhož místa je přihrávka po zemi (zpětná přihrávka, „cut-back“) lepší než míč vzduchem. Klička vytváří nadprůměrné šance ze stejného místa.
**Co s tím na hřišti.** (a) Vzorec „křídlo k brankové čáře + zpětná přihrávka po zemi na penaltu“ jako první volba, vysoký centr jako druhá. (b) Klička 1 na 1 v pokutovém území s okamžitým zakončením — kličku podporovat. (c) Dorážky trénovat jako návyk (běh za střelou), ne jako zdroj lepších šancí.
**Priorita: vysoká** — mění volbu poslední přihrávky, bez nákladů navíc.

### 4. Zakončení hlavou řešte jako speciál, ne jako hlavní plán
*Vychází z: krok 4 (Boxův M, MANOVA, Games-Howell), krok 5 (modely), mapa rozdílu xG.*

**Co říkají data.** Typy zakončení se liší tím, odkud se střílí: MANOVA vzdálenosti a úhlu podle typu zakončení, Pillaiova stopa = 0,193 (p < 0,001); Boxův M kovariance shodné nemají (p < 0,001), proto rozhoduje robustní Pillaiova stopa. Hlavičky jdou průměrně z 11,0 m pod úhlem 37°, nohy z 19,9–21,1 m pod 19–20° (Games-Howell hlava vs. pravá noha p < 0,001, pravá vs. levá p = 0,088). Hrubá konverze se mezi typy neliší (χ² p = 0,551) — **jenže ze stejného místa má hlavička 0,49× [0,38–0,64], p < 0,001 kvality šance nohy** a pro skutečné góly 0,17× [0,03–0,92], p = 0,040. Mapa rozdílu xG ukazuje totéž: průkazně lepší noha na 7,2 % (pravá) a 5,4 % (levá) plochy, lepší hlava na 0 %.
**Co s tím na hřišti.** (a) Když lze míč zpracovat a zakončit nohou, je to lepší volba; útočník u tyče rozhoduje do vteřiny. (b) Hlavičkový speciál 15 minut na trénink: centr z křídla, úder čelem na zadní tyč i na osu. (c) Konverzi hlav hodnotit až po zhruba 100 hlavičkách — dnes jich je 48.
**Priorita: střední.**

### 5. Standardky: nacvičené varianty držet, ale vysokou konverzi z rohů nepřeceňovat
*Vychází z: krok 5 (modely) a mapa konverze vs. xG.*

**Co říkají data.** Z rohů padlo 10 gólů z 67 střel (konverze 14,9 %, xG 4,5). Při stejné poloze a typu zakončení vychází pro góly po rohu poměr šancí 2,46× [1,01–6,03], p = 0,049, kvalita šance (xG) je ale 0,73× [0,61–0,86], p < 0,001. Góly z rohů tedy nestojí na lepších šancích, ale na zakončení nad očekávání — při tak malém počtu je to nejspíš série, která se nemusí opakovat. Přímé kopy mají v modelu xG 2,90× [2,63–3,20], p < 0,001 (understat je hodnotí zvlášť); konverze 6,2 % z 48 pokusů.
**Co s tím na hřišti.** (a) Rohové varianty udržovat a cílit je do zóny „blízko“. (b) U přímých kopů nechat rozhodnutí střela × krátká rozehrávka na kvalitě exekutora. (c) Penalty: ve vzorku jen 6 (3 proměněných), k nim nic nedoporučujeme.
**Priorita: nízká až střední.**

### 6. Individuální zpětná vazba k výběru střely a jednoduché sledování
*Vychází z: krok 6 (Kruskal-Wallis mezi střelci), krok 5 (křížově validované AUC).*

**Co říkají data.** Střelci se průkazně liší kvalitou vybíraných pozic (Kruskal-Wallis H = 60,9, p < 0,001). Tři hráči s největším podílem střel z dálky (Conor Hourihane, Douglas Luiz, Matt Targett) střílejí zpoza vápna v 77–82 % případů s xG 0,046–0,059 na střelu; tři s nejmenším (Ezri Konsa Ngoyo, Tyrone Mings, Ollie Watkins) jen v 7–20 % s xG 0,134–0,215. Pro sledování stačí vzdálenost: sama předpovídá gól s AUC 0,730, model xG 0,739 a přidání úhlu, typu zakončení, akce a situace ji nezlepší (nejvýš 0,731).
**Co s tím na hřišti.** (a) Po zápase každému hráči jeden řádek: počet střel, podíl zpoza vápna, xG, góly. (b) S hráči, kteří střílejí převážně z dálky, osobní domluva na hranici 16 m. (c) Měsíčně sledovat podíl střel z pozice „blízko“ — hlavní ukazatel, že doporučení 1 funguje.
**Priorita: vysoká** — řeší se komunikací, bez tréninkových nákladů.

---

## C. Mapy

![Izolinie průměrného xG podle typu zakončení](mapy_xg_zakonceni.png)

**Mapa 1 – hodnota pozice (k doporučení 1).** Průměrné xG střely z daného místa, jádrově vyhlazeno (h = 8 m). Šrafy = místo bez opory v datech, ne „nízká hodnota“. Plocha s xG ≥ 0,10: pravá noha 449 m²; levá noha 478 m²; hlava 269 m².

![Párový rozdíl xG mezi typy zakončení](mapy_xg_rozdil.png)

**Mapa 2 – které zakončení je ze stejného místa lepší (k doporučení 4).** Červená = vyšší xG u prvního zakončení v titulku, modrá = u druhého; tečkovaně = průkazný rozdíl. Mapa testuje tisíce bodů zároveň, takže kolem 5 % plochy se označí i náhodou — mezi pravou a levou nohou (4,2 %) proto rozdíl nevyvozujeme.

![Skutečná konverze vs. xG](mapy_konverze_vs_xg.png)

**Mapa 3 – dává se odtud víc gólů, než čeká model? (k úvodu a doporučení 5).** Celkem 60 gólů proti 61,4 xG; žádný typ zakončení se v součtu od modelu průkazně neliší (pravá p = 0,480, levá p = 0,496, hlava p = 0,212). Průkazné odchylky jsou jen na malých plochách a stojí na několika gólech — potvrzuje to, že rezerva je ve výběru pozic.


---

## D. Praktická tabulka: střílet, nebo přihrát?

Typy pozic z Wardova shlukování; rozhodnutí podle 95% intervalu konverze vůči průměru 8,2 %: celý interval nad průměrem = střílet, celý pod = přihrávat, jinak rozhoduje situace.

| Pozice | Vzdálenost | Úhel | Od osy | Podíl střel | Konverze [95% IS] | Rozhodnutí |
| :-- | --: | --: | --: | --: | --: | :-- |
| blízko | 10,6 m | 38° | 3,4 m | 22 % | 19,8 % [14,4–26,6] | střílet |
| vápno – bok | 16,8 m | 18° | 10,9 m | 28 % | 6,9 % [4,2–11,3] | střílet, když je volno; jinak hledat přihrávku |
| dálka – osa | 25,2 m | 17° | 3,0 m | 20 % | 5,4 % [2,8–10,4] | střílet, když je volno; jinak hledat přihrávku |
| dálka – bok | 25,7 m | 14° | 11,8 m | 30 % | 2,8 % [1,3–5,9] | přihrávat, střílet jen výjimkou |

---

## E. Technická příloha (pro obhajobu)

**Metodický řetězec.** Všechny kroky pracují s hrou bez penalt (729 střel). Polohu střely popisují tři proměnné: vzdálenost od středu branky, úhel, pod kterým střelec vidí branku, a boční odchylka od osy. xG do kroků 2–3 nevstupuje, protože je z polohy spočítané.

| Krok | Metody | Otázka | Výsledek | Doporučení |
| :-- | :-- | :-- | :-- | :-- |
| 1 Diagnostika | Shapiro-Wilk, Henze-Zirkler, Mahalanobis D², Levene | Smíme předpokládat normalitu a shodné rozptyly? | ne (HZ p < 0,001, Levene p < 0,001) → robustní metody | volba metod |
| 2 Struktura polohy | Spearman, parciální korelace, PCA, FA (Varimax), logit na skórech | Z jakých os se poloha skládá a která rozhoduje? | hloubka 2,07× na 1 SD, šířka p = 0,382 | 1, 2 |
| 3 Shlukování | Ward, K-means (ARI), silueta, χ², logit vzdálenosti | Jaké typy pozic existují a jak se z nich proměňuje? | 4 typy, χ² p < 0,001 | 1, tabulka D |
| 4 Typ zakončení | Boxův M, MANOVA, Welch ANOVA, Games-Howell, χ² | Liší se zakončení polohou a konverzí? | polohou ano (Pillai p < 0,001), konverzí ne (p = 0,551) | 4 |
| 5 Modely | logit gólu, OLS logitu xG (HC3), CV AUC vnořených modelů | Co rozhoduje při stejné poloze? | hlava, centr, vzduch ↓; klička ↑; vzdálenost stačí (AUC 0,730) | 3, 4, 5, 6 |
| 6 Střelci | Kruskal-Wallis | Liší se hráči výběrem pozic? | ano (p < 0,001) | 6 |
| 7–9 Mapy | Nadaraya-Watsonovo jádrové vyhlazení, bodový z-test | Kde na hřišti se efekty projevují? | viz sekce C | 1, 4, 5 |

**Proč robustní metody (krok 1).** Shapiro-Wilk zamítá normalitu všech proměnných polohy, Henze-Zirkler i vícerozměrnou normalitu (HZ = 25,9, p < 0,001); 4,0 % střel je podle Mahalanobisovy vzdálenosti odlehlých. Levene zamítá shodu rozptylů vzdálenosti mezi typy zakončení (p < 0,001). Proto: Spearmanovy korelace místo Pearsonových, Pillaiova stopa v MANOVA, Welchova ANOVA a Games-Howell místo Tukey HSD a logistická regrese místo diskriminační analýzy.

**PCA a faktorová analýza (krok 2).** KMO = 0,539, Bartlett χ² = 906,5 (p < 0,001). Vlastní čísla 2,10, 0,71, 0,19; dvě komponenty vysvětlují 93,6 % rozptylu. Zátěže po rotaci Varimax:

| proměnná | hloubka | šířka |
| :-- | :-- | :-- |
| vzdálenost | -0,877 | 0,130 |
| úhel | 0,795 | -0,478 |
| odchylka od osy | -0,249 | 0,725 |

**Shlukování (krok 3).** Silueta pro k = 2–6: 2: 0,455, 3: 0,372, 4: 0,356, 5: 0,362, 6: 0,336. Zvoleno k = 4 kvůli čitelnosti typů pozic; shoda Wardova řezu s K-means ARI = 0,396. Nízká silueta i ARI znamenají, že poloha střel je spojitá a shluky jsou praktická typologie, ne přirozeně oddělené skupiny.

| pozice | střel | gólů | vzdálenost (m) | úhel (°) | od osy (m) | průměrné xG | konverze (%) | IS dolní (%) | IS horní (%) | góly / xG |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| blízko | 162 | 32 | 10,60 | 38,38 | 3,35 | 0,20 | 19,75 | 14,35 | 26,55 | 0,97 |
| vápno – bok | 202 | 14 | 16,79 | 18,04 | 10,93 | 0,08 | 6,93 | 4,17 | 11,30 | 0,88 |
| dálka – osa | 147 | 8 | 25,21 | 16,76 | 3,00 | 0,04 | 5,44 | 2,78 | 10,37 | 1,38 |
| dálka – bok | 218 | 6 | 25,74 | 14,35 | 11,85 | 0,03 | 2,75 | 1,27 | 5,87 | 0,92 |

**Typy zakončení (krok 4).** Boxův M χ² = 90,5 (p < 0,001); MANOVA Pillai = 0,193 (p < 0,001), Wilks λ = 0,808 (p < 0,001); Welchova ANOVA vzdálenosti F = 181,0 (p < 0,001), úhlu F = 51,4 (p < 0,001).

| zakončení | střel | gólů | vzdálenost (m) | úhel (°) | průměrné xG | konverze (%) | IS dolní (%) | IS horní (%) |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| pravá noha | 280 | 24 | 21,07 | 18,92 | 0,08 | 8,57 | 5,83 | 12,44 |
| levá noha | 272 | 20 | 19,92 | 20,10 | 0,08 | 7,35 | 4,81 | 11,08 |
| hlava | 48 | 2 | 10,96 | 36,73 | 0,09 | 4,17 | 1,15 | 13,98 |

**Modely (krok 5).** Logistická regrese gólu: LLR χ² = 67,7 (p < 0,001), pseudo R² = 0,163, 60 gólů na 14 parametrů — intervaly jsou proto široké. Regrese logitu xG (robustní chyby HC3): R² = 0,787. Referenční kategorie: pravá noha, přihrávka, otevřená hra. Poměr = poměr šancí gólu (logit), resp. poměr šancí xG (regrese xG).

| efekt | gól: poměr | IS dolní | IS horní | p | xG: poměr | IS dolní  | IS horní  | p  |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| vzdálenost (+1 m) | 0,896 | 0,829 | 0,970 | 0,006 | 0,898 | 0,889 | 0,908 | < 0,001 |
| úhel (+10°) | 1,442 | 1,046 | 1,989 | 0,025 | 1,449 | 1,332 | 1,576 | < 0,001 |
| hlava (vs. pravá noha) | 0,173 | 0,032 | 0,923 | 0,040 | 0,492 | 0,377 | 0,642 | < 0,001 |
| levá noha (vs. pravá) | 0,754 | 0,382 | 1,488 | 0,415 | 1,025 | 0,942 | 1,115 | 0,567 |
| zakončení neznámé (vs. pravá noha) | 0,873 | 0,390 | 1,957 | 0,742 | 0,988 | 0,891 | 1,095 | 0,815 |
| souboj ve vzduchu (vs. přihrávka) | 0,191 | 0,036 | 1,004 | 0,051 | 0,297 | 0,222 | 0,398 | < 0,001 |
| přihrávka lobem (vs. přihrávka) | 0,808 | 0,170 | 3,836 | 0,789 | 0,693 | 0,572 | 0,840 | < 0,001 |
| centr (vs. přihrávka) | 0,502 | 0,171 | 1,472 | 0,209 | 0,590 | 0,487 | 0,717 | < 0,001 |
| jiná akce (vs. přihrávka) | 0,821 | 0,366 | 1,842 | 0,633 | 0,976 | 0,879 | 1,085 | 0,656 |
| dorážka (vs. přihrávka) | 0,420 | 0,087 | 2,027 | 0,280 | 0,899 | 0,648 | 1,248 | 0,524 |
| klička (vs. přihrávka) | 0,458 | 0,128 | 1,634 | 0,229 | 1,173 | 1,011 | 1,360 | 0,035 |
| přímý kop (vs. otevřená hra) | 3,010 | 0,663 | 13,676 | 0,154 | 2,901 | 2,630 | 3,201 | < 0,001 |
| po rohu (vs. otevřená hra) | 2,461 | 1,005 | 6,026 | 0,049 | 0,728 | 0,613 | 0,864 | < 0,001 |
| standardka (vs. otevřená hra) | 1,198 | 0,357 | 4,020 | 0,769 | 0,781 | 0,615 | 0,992 | 0,043 |

*Křížově validované AUC (5 složek × 20 opakování), proměnné se přidávají postupně:* xG (understat) 0,739; vzdálenost 0,730; + úhel 0,724; + typ zakončení 0,731; + akce před střelou 0,700; + situace 0,709.

*Akce před střelou (popisně):*

| akce | střel | gólů | vzdálenost (m) | průměrné xG | konverze (%) | IS dolní (%) | IS horní (%) |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| přihrávka | 313 | 22 | 21,86 | 0,06 | 7,03 | 4,69 | 10,41 |
| jiná | 181 | 16 | 22,07 | 0,08 | 8,84 | 5,51 | 13,88 |
| klička | 68 | 3 | 19,07 | 0,10 | 4,41 | 1,51 | 12,19 |
| centr | 67 | 10 | 11,50 | 0,15 | 14,93 | 8,31 | 25,34 |
| souboj ve vzduchu | 47 | 3 | 13,81 | 0,06 | 6,38 | 2,19 | 17,16 |
| přihrávka lobem | 29 | 2 | 17,17 | 0,05 | 6,90 | 1,91 | 21,96 |
| dorážka | 24 | 4 | 15,57 | 0,22 | 16,67 | 6,68 | 35,85 |

*Situace (popisně):*

| situace | střel | gólů | vzdálenost (m) | průměrné xG | konverze (%) | IS dolní (%) | IS horní (%) |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| otevřená hra | 575 | 42 | 19,70 | 0,09 | 7,30 | 5,45 | 9,73 |
| po rohu | 67 | 10 | 17,66 | 0,07 | 14,93 | 8,31 | 25,34 |
| přímý kop | 48 | 3 | 27,82 | 0,06 | 6,25 | 2,15 | 16,84 |
| standardka | 39 | 5 | 14,75 | 0,11 | 12,82 | 5,60 | 26,71 |

**Střelci (krok 6)** s alespoň 8 střelami:

| střelec | střel | gólů | vzdálenost (m) | zpoza vápna (%) | průměrné xG | konverze (%) |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| Conor Hourihane | 22 | 1 | 23,28 | 81,82 | 0,05 | 4,55 |
| Matt Targett | 22 | 1 | 20,71 | 77,27 | 0,05 | 4,55 |
| John McGinn | 45 | 3 | 21,85 | 73,33 | 0,06 | 6,67 |
| Douglas Luiz | 54 | 3 | 22,11 | 77,78 | 0,06 | 5,56 |
| Ross Barkley | 259 | 15 | 21,27 | 74,13 | 0,07 | 5,79 |
| Jack Grealish | 76 | 9 | 19,18 | 69,74 | 0,09 | 11,84 |
| Bertrand Traoré | 148 | 14 | 18,69 | 64,19 | 0,09 | 9,46 |
| Trézéguet | 58 | 5 | 16,28 | 41,38 | 0,12 | 8,62 |
| Tyrone Mings | 12 | 3 | 11,70 | 8,33 | 0,13 | 25,00 |
| Ezri Konsa Ngoyo | 15 | 3 | 11,59 | 6,67 | 0,16 | 20,00 |
| Ollie Watkins | 15 | 3 | 13,10 | 20,00 | 0,22 | 20,00 |

**Mapy (kroky 7–9).** Nadaraya-Watsonovo vyhlazení s Gaussovým jádrem (mapa 1 h = 8 m, mapa 2 h = 6 m, mapa 3 h = 8 m), maskováno jádrovou masou (součet vah v okolí bodu). Průkaznost bodovým z-testem (|rozdíl| > 1,96·SE); u mapy 3 je SE odvozena z modelu (rozptyl xG·(1 − xG)) a test se provádí jen tam, kde model v okolí čeká alespoň 1 gól.

**Volba šířky jádra (leave-one-out MSE):** h 3 m: 0,00800, h 4 m: 0,00837, h 5 m: 0,00888, h 6 m: 0,00946, h 8 m: 0,01064, h 10 m: 0,01166, h 12 m: 0,01243, h 14 m: 0,01298, h 16 m: 0,01338, h 18 m: 0,01367. Validace preferuje jemnější plochu; mapy používají hrubší vyhlazení kvůli čitelnosti.

## F. Meze, které je třeba znát

1. **Jde o asociaci, ne o příčinu.** Data neobsahují postavení obránců, skóre, kvalitu přihrávky ani únavu; „ze stejného místa“ znamená stejnou polohu, ne stejnou herní situaci.
2. **Gólů je málo (60).** Modely gólu mají široké intervaly; proto se opíráme i o regresi kvality šance (xG), která využívá všechny střely.
3. **xG je cizí model** (understat) — přenášíme i jeho zkreslení (např. nezná preferovanou nohu ani zatočení míče).
4. **Vzorek není jeden tým:** 12 hráčů z let 2014–2020 napříč kluby; výsledky odrážejí i zvyky konkrétních hráčů.
5. **Vyřazené střely bez souřadnic (263)** obsahují 27 z 90 gólů (konverze 10,3 % vs. 8,6 % u ponechaných, p = 0,485) — konverze ve vzorku může být mírně podhodnocená.
6. **U 129 střel (17,7 %) chybí typ zakončení** (`Unknown`); v modelech jsou jako samostatná kategorie, ve srovnání noha × hlava nefigurují.
7. **Shluky jsou typologie, ne přírodní skupiny** (silueta 0,36) — hranice mezi pozicemi jsou plynulé.
