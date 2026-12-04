# Vícerozměrné statistické metody (VMM) – Střelecká úspěšnost ve fotbale
## Neprůstřelný podklad k obhajobě semestrálního projektu: Katalog testů, grafů a metodologických rozhodnutí

---

### Základní metadata projektu
* **Předmět:** Vícerozměrné statistické metody (VMM), FEKT / FIT VUT v Brně
* **Akademický rok:** 2026/2027
* **Datový zdroj:** `shots_outcome_Final.csv` (understat.com – střelecké události z více evropských fotbalových lig)
* **Původní rozsah vzorku:** $n_{\text{raw}} = 1\,000$ střel
* **Finální analyzovaný vzorek:** $n_{\text{clean}} = 735$ střel, z toho $63$ gólů (míra konverze $8{,}57\,\%$)
* **Klíčové artefakty:**
  * Očištěná data: [clean_shots.csv](file:///Users/dalibor.ocenasek/Desktop/vmm_projekt/VMM_projekt_03/data/clean_shots.csv)
  * Preprocessing skript: [01_predzpracovani.py](file:///Users/dalibor.ocenasek/Desktop/vmm_projekt/VMM_projekt_03/kody/01_predzpracovani.py)
  * Analytický skript: [02_analyza.py](file:///Users/dalibor.ocenasek/Desktop/vmm_projekt/VMM_projekt_03/kody/02_analyza.py)
  * Generátor prezentace: [vytvor_prezentaci.py](file:///Users/dalibor.ocenasek/Desktop/vmm_projekt/VMM_projekt_03/kody/vytvor_prezentaci.py)
  * Výsledná prezentace: [prezentace_strelecka_uspesnost.pptx](file:///Users/dalibor.ocenasek/Desktop/vmm_projekt/VMM_projekt_03/prezentace/prezentace_strelecka_uspesnost.pptx)

---

## 1. Datové předzpracování a geometrické transformace

Než došlo k aplikaci statistického aparátu, data prošla striktním procesem čištění a transformace. Tato fáze je u obhajoby zásadní pro obhájení validity celého vzorku.

### 1.1 Vyřazovací kritéria a ošetření chybějících hodnot
1. **Vyřazení vlastních gólů ($n = 2$ střel):**
   * *Opodstatnění:* Vlastní gól (`result == 'OwnGoal'`) je důsledkem obranné chyby a nevychází z ofenzivního taktického záměru střelce. Zahrnutí by deformovalo odhad prostorové úspěšnosti útočících hráčů.
2. **Vyřazení střel s chybějícími souřadnicemi ($n = 263$ střel):**
   * *Opodstatnění:* V surových datech u 263 záznamů zcela chyběly souřadnice `X` nebo `Y`. Vzdálenost a střelecký úhel jsou nelineární prostorové funkce.
   * *Proč nebyla použita imputace (průměr / medián / k-NN)?* Imputace prostorových souřadnic průměrem (např. středem hřiště či vápna) by vytvořila umělý shluk dat s nulovým reálným rozptylem, což by fatálně zkreslilo odhady hustoty (KDE), falešně snížilo kovariance v MANOVA a vytvořilo pseudoshluky v K-means / Wardově analýze. Vyřazení je jediné metodicky korektní řešení.
3. **Ošetření specifických textových hodnot (`NA` a `None`):**
   * *Opodstatnění:* Knihovna `pandas` ve výchozím nastavení převádí řetězce `'NA'` na prázdnou hodnotu `np.nan`. V tomto datasetu však `'NA'` ve sloupci `player_assisted` znamenalo *střela bez asistence* a `'None'` ve sloupci `lastAction` znamenalo *samostatná akce bez předchozí přihrávky*. Bylo nutné upravit načítání (`keep_default_na=False`), aby nedošlo ke ztrátě cenné informace.
4. **Prevence úniku informací (Data Leakage):**
   * Sloupce `h_goals` a `a_goals` (konečný stav zápasu po 90 minutách) a relační identifikátory (`id`, `match_id`, `player_id`) byly vyřazeny.

### 1.2 Přepočet souřadnic a odvození geometrie
Původní souřadnice $X, Y \in [0, 1]$ byly převedeny na standardní rozměry hřiště dle regulí FIFA ($105 \times 68\text{ m}$):
$$x_m = X \times 105{,}0, \quad y_m = Y \times 68{,}0$$

Střed brány soupeře leží na souřadnicích $[105{,}0; 34{,}0]\text{ m}$.

* **Eukleidovská vzdálenost od středu branky (`dist_m`):**
  $$\text{dist\_m} = \sqrt{(105{,}0 - x_m)^2 + (34{,}0 - y_m)^2}$$
  *Rozsah:* $2{,}84\text{ m}$ až $38{,}12\text{ m}$, průměr $19{,}72\text{ m}$, medián $19{,}98\text{ m}$.

* **Zorný střelecký úhel sevřený brankovými tyčemi (`angle_deg`):**
  Šířka branky je $7{,}32\text{ m}$, tyče leží v bodech $[105; 34 - 3{,}66] = [105; 30{,}34]$ a $[105; 34 + 3{,}66] = [105; 37{,}36]$.
  $$\theta_1 = \arctan2(30{,}34 - y_m, 105{,}0 - x_m), \quad \theta_2 = \arctan2(37{,}36 - y_m, 105{,}0 - x_m)$$
  $$\text{angle\_deg} = |\theta_2 - \theta_1| \times \frac{180}{\pi}$$
  *Rozsah:* $6{,}48^\circ$ až $104{,}47^\circ$, průměr $21{,}30^\circ$, medián $16{,}87^\circ$.

* **Příčná odchylka od podélné osy hřiště (`y_dev`):**
  $$y_{\text{dev}} = |y_m - 34{,}0|$$

* **Role metriky xG (Expected Goals):**
  * Metrika $xG \in (0, 1)$ představuje externí odhad pravděpodobnosti gólu převzatý z modelu platformy Understat.
  * **Metodické opodstatnění:** V projektu vystupuje jako srovnávací standard (benchmark) pro náš logistický model a jako proměnná pro diagnostiku normality a shlukování. V regresi predikující gól však **nesmí** figurovat jako nezávislá vysvětlující proměnná, neboť by šlo o regresi modelu na cizí model (cirkulární závislost).

---

## 2. Katalog všech statistických testů (Detailní rozbor pro komisi)

Každý test je níže rozpracován do jednotné rigorózní struktury, která přesně zodpovídá otázky: *Co to je? Proč to bylo vybráno? Jaké byly vstupy? Jak zněly hypotézy? Jaké vyšly hodnoty? Jaký je závěr?*

```
                               PŘEHLEDOVÝ SCHÉMATICKÝ STROM TESTŮ VMM
                               
       Datový vzor (n = 735)
                │
                ├── 1. Diagnostika předpokladů (Normalita & Rozptyly)
                │         ├── 1D Normalita: Shapiro-Wilkův test (dist_m, xG, angle_deg)
                │         ├── MV Normalita: Henze-Zirklerův test [dist_m, angle_deg, xG]
                │         ├── Detekce outlierů: Mahalanobisova vzdálenost D² vs. χ²(3)
                │         └── Homoskedasticita: Leveneho test rozptylů dle shotType
                │
                ├── 2. Bivariátní & Parciální závislosti
                │         ├── Spearmanův pořadový test (dist_m vs. xG)
                │         └── Parciální korelace (xG vs. angle_deg | dist_m)
                │
                ├── 3. Skupinové srovnání (Zakončení & Střelci)
                │         ├── Heteroskedastická ANOVA: Welchova ANOVA (dist_m, angle_deg dle shotType)
                │         ├── Neparametrický test: Kruskal-Wallisův test
                │         ├── Kovarianční homogenita: Boxův M test
                │         ├── Multivariátní test: MANOVA (Pillaiova stopa & Wilksova λ)
                │         └── Post-hoc párová srovnání: Tukeyho HSD (95% CI)
                │
                ├── 4. Redukce dimenzionality & Faktorové modely
                │         ├── Sférickost korelační matice: Bartlettův test (dist_m, angle_deg, y_dev, xG)
                │         ├── Adekvátnost výběru: KMO index (Kaiser-Meyer-Olkin)
                │         ├── PCA: Spektrální rozklad & Scree plot (Kaiserovo pravidlo λ > 1)
                │         └── Faktorová analýza: Ortogonální rotace Varimax
                │
                └── 5. Multivariabilní modelování & Klasifikace
                          ├── Globální test modelu: Likelihood Ratio Test (LLR χ²)
                          ├── Koeficienty: Waldovy z-testy & Poměry šancí (OR)
                          ├── Multikolinearita: Test VIF (Variance Inflation Factor)
                          └── Diskriminace: ROC AUC analýza & Youdenův index
```

---

### Test 1: Shapiro-Wilkův test jednorozměrné normality (1D Normalita)
* **Knihovna a funkce:** `scipy.stats.shapiro`
* **Vstupní proměnné:** Jednotlivé spojité veličiny `dist_m`, `xG`, `angle_deg` ($n = 735$).
> ⚡ **Co test znamená velice stručně:**  
> **Zamítá normální rozdělení pro všechny proměnné ($p < 0{,}001$), což striktně zakazuje nekritické použití klasických parametrických metod bez ověření robustnosti.**
* **Hypotézy:**
  * $H_0$: Náhodná veličina pochází z normálního rozdělení ($X \sim N(\mu, \sigma^2)$).
  * $H_A$: Rozdělení náhodné veličiny se signifikantně odchyluje od normálního rozdělení.
* **Výsledky:**
  * `dist_m`: $W = 0{,}9833$, $p < 0{,}001$ ($p = 1{,}89 \times 10^{-7}$) $\to$ **ZAMÍTÁME $H_0$**
  * `angle_deg`: $W = 0{,}7341$, $p < 0{,}001$ $\to$ **ZAMÍTÁME $H_0$**
  * `xG`: $W = 0{,}5430$, $p < 0{,}001$ $\to$ **ZAMÍTÁME $H_0$**
* **Metodické opodstatnění:**
  * Shapiro-Wilkův test je nejvýkonnější obecný test normality pro spojitá data.
  * **Důležitá poznámka k síle testu při $n = 735$:** Při tomto rozsahu výběru má test extrémní sílu a zamítá $H_0$ i při nepatrných odchylkách v koncových kvantilech. Proto bylo nutné výsledek doplnit vizuální kontrolou na Q-Q diagramu (`probplot`).
* **Věcný závěr:** Ani jedna ze sledovaných veličin nemá normální rozdělení. Vzdálenost vykazuje mírné sešikmení s těžšími chvosty danými rozměry hřiště, úhel a xG mají masivní pravostranné sešikmení (většina střel má malý úhel a nízké xG). Tento fakt diskvalifikuje parametrické metody předpokládající striktní normalitu (Pearsonova korelace, klasická ANOVA bez ověření).

---

### Test 2: Henze-Zirklerův test vícerozměrné normality (MV Normalita)
* **Knihovna a funkce:** `pingouin.multivariate_normality`
* **Vstupní proměnné:** Multivariátní datová matice $\mathbf{X} \in \mathbb{R}^{735 \times 3}$ složená ze sloupců `[dist_m, angle_deg, xG]`.
> ⚡ **Co test znamená velice stručně:**  
> **Zamítá vícerozměrnou normalitu sdruženého prostoru ($p < 0{,}001$), což je přímým důvodem pro volbu robustní Pillaiovy stopy v MANOVA.**
* **Hypotézy:**
  * $H_0$: Vektor proměnných pochází z trojrozměrného normálního rozdělení ($\mathbf{X} \sim N_3(\boldsymbol{\mu}, \boldsymbol{\Sigma})$).
  * $H_A$: Sdružené rozdělení vektoru proměnných není vícerozměrně normální.
* **Výsledky:**
  * Testová statistika: $HZ = 68{,}28$
  * $p$-hodnota: $p < 0{,}001$ ($p \approx 0{,}0$)
  * Rozhodnutí: **ZAMÍTÁME $H_0$**
* **Metodické opodstatnění:**
  * Vícerozměrná normalita je silnějším předpokladem než soubor jednorozměrných normalit (splnění 1D normality nezaručuje multinormalitu sdruženého vektoru).
  * Henze-Zirklerův test je invariantní vůči afinním transformacím a představuje doporučený moderní standard v přednáškách VMM (VMM-2).
* **Věcný závěr:** Sdružený prostor prostorových metrik vykazuje hrubé porušení multinormality. V navazující MANOVA a diskriminační analýze nelze spoléhat na postupy citlivé na normalitu a je nutné volit robustní statistiky (Pillaiovu stopu).

---

### Test 3: Diagnostika vícerozměrných odlehlých hodnot (Mahalanobis $D^2$ vs. $\chi^2$)
* **Knihovna a vzorec:** Maticový výpočet v `numpy` a `scipy.stats.chi2`
  $$D_i^2 = (\mathbf{x}_i - \bar{\mathbf{x}})^T \mathbf{S}^{-1} (\mathbf{x}_i - \bar{\mathbf{x}})$$
  kde $\mathbf{x}_i$ je vektor $i$-té střely, $\bar{\mathbf{x}}$ je výběrový vektor průměrů a $\mathbf{S}^{-1}$ je inverzní kovarianční matice.
* **Vstupní proměnné:** Vektor `[dist_m, angle_deg, xG]` ($p = 3$ dimenze, $n = 735$).
> ⚡ **Co test znamená velice stručně:**  
> **Odhaluje 35 prostorových anomálií (střely ze zoufalých vzdáleností či nulových úhlů), které v datech necháváme jako reálnou herní variabilitu, ale tlumíme jejich vliv robustními metodami.**
* **Teoretické rozdělení za platnosti normality:** $D^2 \sim \chi^2(df = 3)$.
* **Kritické hodnoty:**
  * $95\%$ práh: $\chi^2_{0{,}95}(3) = 7{,}815$
  * $99\%$ práh: $\chi^2_{0{,}99}(3) = 11{,}345$
* **Výsledky:**
  * Detekováno **35 střel** ($4{,}76\,\%$) překračujících konzervativní 99% práh $\chi^2(3)$.
* **Metodické opodstatnění:**
  * Eukleidovská vzdálenost nereflektuje vzájemné kovariance proměnných. Mahalanobisova vzdálenost standardizuje rozptyly a zohledňuje vzájemnou korelaci proměnných.
  * Umožňuje objektivně detekovat vícerozměrné anomálie (např. extrémní střely z půlky hřiště či zakončení z nulového úhlu u brankové čáry).
* **Věcný závěr:** Těchto 35 pozorování představuje ojedinělé taktické pokusy (např. zoufalé střely z $>35\text{ m}$ nebo dorážky z bezprostřední blízkosti). V datech byly ponechány, protože nereprezentují chybu měření, nýbrž reálnou variabilitu fotbalové hry, avšak jejich vliv byl tlumen robustními metodami.

---

### Test 4: Leveneho test homogenity rozptylů (Homoskedasticita)
* **Knihovna a funkce:** `scipy.stats.levene(center='median')`
* **Vstupní proměnné:** `dist_m` a `angle_deg` rozdělené do nezávislých skupin dle `shotType` (Pravá noha $n = 286$, Levá noha $n = 272$, Hlava $n = 48$).
> ⚡ **Co test znamená velice stručně:**  
> **Potvrzuje heteroskedasticitu rozptylů ($p < 0{,}001$) – hlavičky mají jiný rozptyl než nohy, což striktně vyžaduje Welchovu ANOVA místo klasické Fisherovy.**
* **Hypotézy:**
  * $H_0$: Rozptyly vzdálenosti jsou ve všech skupinách shodné ($\sigma_1^2 = \sigma_2^2 = \sigma_3^2$).
  * $H_A$: Alespoň jedna skupina vykazuje statisticky odlišný rozptyl ($\exists i, j: \sigma_i^2 \neq \sigma_j^2$).
* **Výsledky:**
  * Pro vzdálenost (`dist_m`): $L = 14{,}860$ (resp. $W = 15{,}552$), $p < 0{,}001$ $\to$ **ZAMÍTÁME $H_0$** (heteroskedasticita)
  * Pro úhel (`angle_deg`): $L = 2{,}078$, $p = 0{,}126$ $\to$ **NEZAMÍTÁME $H_0$** (rozptyly úhlu jsou homogenní)
* **Metodické opodstatnění:**
  * Bartlettův test homogenity rozptylů je extrémně citlivý na nenormalitu dat. Proto byl použit Leveneho test centrovaný kolem **mediánu** (Brown-Forsytheova modifikace), který je vysoce robustní vůči šikmosti rozdělení (VMM-3).
* **Věcný závěr:** Rozptyly vzdálenosti střel jsou mezi skupinami zakončení významně nestejné (hlavičky mají výrazně menší variabilitu vzdálenosti než střely nohou). **Tento výsledek striktně vylučuje použití klasické Fisherovy jednofaktorové ANOVA a vyžaduje Welchovu ANOVA.**

---

### Test 5: Spearmanův pořadový korelační test ($r_s$)
* **Knihovna a funkce:** `scipy.stats.spearmanr`
* **Vstupní proměnné:** Páry spojitých veličin: `dist_m`, `angle_deg`, `y_dev`, `xG`, `minute`.
> ⚡ **Co test znamená velice stručně:**  
> **Prokazuje silný nelineární propad xG se vzdáleností ($r = -0{,}74$) a nulový vztah času zápasu k prostorové poloze střel ($r \approx 0$).**
* **Hypotézy:**
  * $H_0$: Mezi veličinami neexistuje monotónní závislost ($\rho_s = 0$).
  * $H_A$: Mezi veličinami existuje statisticky významná monotónní závislost ($\rho_s \neq 0$).
* **Výsledky:**
  * `xG` vs. `dist_m`: $r_s = -0{,}740$, $p < 0{,}001$ $\to$ **ZAMÍTÁME $H_0$** (silná záporná nelineární vazba)
  * `xG` vs. `angle_deg`: $r_s = +0{,}644$, $p < 0{,}001$ $\to$ **ZAMÍTÁME $H_0$** (silná kladná vazba)
  * `dist_m` vs. `angle_deg`: $r_s = -0{,}783$, $p < 0{,}001$ $\to$ **ZAMÍTÁME $H_0$** (geometrická protichůdnost)
  * `minute` vs. jakákoliv jiná metrika: $|r_s| < 0{,}05$, $p > 0{,}20$ $\to$ **NEZAMÍTÁME $H_0$** (čas zápasu neovlivňuje prostorovou geometrii střel)
* **Metodické opodstatnění:**
  * Pearsonův korelační koeficient měří pouze striktně lineární vztahy a předpokládá dvourozměrnou normalitu. Vztah mezi úhlem a vzdáleností je trigonometrický (funkce arkustangens) a data jsou nenormální. Spearmanova pořadová korelace je rezistentní vůči odlehlým hodnotám a nelinearitě.
* **Věcný závěr:** Vzdálenost je klíčovým negativním determinantem šance na gól. Minuta zápasu nemá na kvalitu střeleckých pozic žádný vliv.

---

### Test 6: Parciální Spearmanova korelace
* **Knihovna a funkce:** `pingouin.partial_corr`
* **Vstupní proměnné:** Závislost `xG` na `angle_deg` při eliminaci vlivu kovariáty `dist_m`.
> ⚡ **Co test znamená velice stručně:**  
> **Dokazuje, že i když dva hráči zakončují ze stejné vzdálenosti, hráč v lepším úhlu (před brankou) má prokazatelně vyšší šanci na gól ($r_p = +0{,}155, p < 0{,}001$).**
* **Hypotézy:**
  * $H_0$: Po očištění o vliv vzdálenosti je parciální korelace mezi úhlem a xG nulová ($\rho_{p} = 0$).
  * $H_A$: Po očištění o vliv vzdálenosti zůstává úhel signifikantním faktorem ($\rho_{p} \neq 0$).
* **Výsledky:**
  * Parciální korelační koeficient: $r_p = +0{,}155$
  * $p$-hodnota: $p = 2{,}48 \times 10^{-5} < 0{,}001$
  * Rozhodnutí: **ZAMÍTÁME $H_0$**
* **Metodické opodstatnění:**
  * Bivariátní korelace mezi úhlem a xG ($+0{,}644$) je z velké části zprostředkována faktem, že střely s velkým úhlem jsou zároveň stříleny z malé vzdálenosti (spurious correlation). Bylo nezbytné matematicky prokázat, zda má úhel samostatný přínos, pokud hráč střílí ze stejné vzdálenosti.
* **Věcný závěr:** I když stojí dva hráči ve stejné vzdálenosti od branky (např. $16\text{ metrů}$), ten, který zakončuje ze středu (má větší úhel), má prokazatelně vyšší šanci na gól ($r_p = +0{,}155$).

---

### Test 7: Welchova jednofaktorová ANOVA
* **Knihovna a funkce:** `pingouin.welch_anova` / `statsmodels.stats.oneway.anova_oneway(use_var='unequal')`
* **Vstupní proměnné:**
  1. Závislá: `dist_m`, Faktor: `shotType` (Pravá $n=286$, Levá $n=272$, Hlava $n=48$).
  2. Závislá: `angle_deg`, Faktor: `shotType`.
> ⚡ **Co test znamená velice stručně:**  
> **Statisticky prokazuje vysoce významné prostorové rozdíly mezi typy zakončení ($p < 0{,}001$) i při porušení rovnosti rozptylů.**
* **Hypotézy:**
  * $H_0$: Střední hodnoty metriky jsou ve všech 3 skupinách zakončení shodné ($\mu_1 = \mu_2 = \mu_3$).
  * $H_A$: Alespoň jeden typ zakončení má statisticky odlišnou střední hodnotu.
* **Výsledky:**
  * Pro vzdálenost (`dist_m`): $F_{\text{Welch}} = 176{,}87$, $df_1 = 2$, $df_2 = 125{,}4$, $p < 0{,}001$ $\to$ **ZAMÍTÁME $H_0$**
  * Pro úhel (`angle_deg`): $F_{\text{Welch}} = 50{,}09$, $df_1 = 2$, $df_2 = 126{,}8$, $p < 0{,}001$ $\to$ **ZAMÍTÁME $H_0$**
* **Metodické opodstatnění:**
  * Vzhledem k prokázané heteroskedasticitě v Leveneho testu ($p < 0{,}001$) má klasická ANOVA nafouknutou chybu I. druhu ($\alpha$). Welchova ANOVA využívá Welch-Satterthwaiteovu korekci stupňů volnosti jmenovatele a poskytuje korektní asymptotické testování i při nerovnosti rozptylů a nevyvážených četnostech skupin (VMM-5).
* **Věcný závěr:** Geometrie střeleckých pozic se mezi typy zakončení dramaticky liší.

---

### Test 8: Kruskal-Wallisův neparametrický test
* **Knihovna a funkce:** `scipy.stats.kruskal` / `pingouin.kruskal`
* **Vstupní proměnné:** `dist_m` dle `shotType` a `xG` dle `player` (pro hráče s $n \ge 10$ střelami).
> ⚡ **Co test znamená velice stručně:**  
> **Neparametricky potvrzuje rozdíly typů zakončení a prokazuje, že jednotliví hráči mají statisticky významně odlišnou průměrnou kvalitu střeleckých šancí ($p < 0{,}01$).**
* **Hypotézy:**
  * $H_0$: Mediány (distribuce pořadí) jsou ve všech srovnávaných skupinách shodné.
  * $H_A$: Alespoň jedna skupina se v distribuci pořadí odlišuje.
* **Výsledky:**
  * `dist_m` dle `shotType`: $H = 153{,}4$, $p < 0{,}001$ $\to$ **ZAMÍTÁME $H_0$**
  * `xG` dle `player`: $H = 28{,}4$, $p = 0{,}0028 < 0{,}01$ $\to$ **ZAMÍTÁME $H_0$**
* **Metodické opodstatnění:**
  * Slouží jako neparametrická verifikace Welchovy ANOVA pro případ pochybností o vlivu extrémních hodnot. Nevyžaduje normalitu ani shodu rozptylů.
* **Věcný závěr:** Neparametrický test plně potvrdil závěry Welchovy ANOVA. Zároveň prokázal, že jednotliví hráči mají statisticky významně odlišnou průměrnou kvalitu střeleckých příležitostí (např. Ollie Watkins vybírá pozice s výrazně vyšším xG než střelci ze střední vzdálenosti jako Ross Barkley).

---

### Test 9: Boxův M test rovnosti kovariančních matic
* **Knihovna a funkce:** `pingouin.box_m`
* **Vstupní proměnné:** Sdružený vektor `[dist_m, angle_deg, xG]` rozdělený dle faktoru `shotType`.
> ⚡ **Co test znamená velice stručně:**  
> **Zamítá rovnost kovariančních matic ($p < 0{,}001$), což je přímým metodickým důvodem pro opření MANOVA o robustní Pillaiovu stopu namísto Wilksovy lambdy.**
* **Hypotézy:**
  * $H_0$: Kovarianční matice jsou ve všech 3 skupinách zakončení shodné ($\boldsymbol{\Sigma}_1 = \boldsymbol{\Sigma}_2 = \boldsymbol{\Sigma}_3$).
  * $H_A$: Kovarianční matice se mezi skupinami signifikantně liší.
* **Výsledky:**
  * Testová statistika: $\chi^2 = 132{,}38$ ($df = 12$)
  * $p$-hodnota: $p < 0{,}001$ ($p = 1{,}92 \times 10^{-22}$)
  * Rozhodnutí: **ZAMÍTÁME $H_0$**
* **Metodické opodstatnění:**
  * Boxův M test je vícerozměrnou obdobou Leveneho testu pro MANOVA. Ověřuje základní předpoklad kovarianční homogenity.
* **Důsledek pro volbu multivariátního testu:**
  * Porušení kovarianční homogenity znamená, že **Wilksova lambda $\Lambda$ ztrácí svou robustnost**. V literatuře i v přednáškách VMM (VMM-5/6, Olson 1974) je jednoznačně stanoveno, že při zamítnutí Boxova M testu je jediným korektním a robustním kritériem **Pillaiova stopa (Pillai's trace)**.

---

### Test 10: MANOVA (Vícerozměrná analýza rozptylu)
* **Knihovna a funkce:** `statsmodels.multivariate.manova.MANOVA.from_formula('dist_m + angle_deg ~ shotType', data=df_shots)`
* **Vstupní proměnné:** Sdružený vektor závislých proměnných $[\text{dist\_m}, \text{angle\_deg}] \in \mathbb{R}^2$ vůči nezávislému faktoru `shotType`.
> ⚡ **Co test znamená velice stručně:**  
> **Simultánně testuje celý vektor geometrie [vzdálenost, úhel] a potvrzuje vysoce průkazný vliv typu zakončení na celkovou prostorovou konfiguraci střely ($p < 0{,}001$).**
* **Hypotézy:**
  * $H_0$: Vektory středních hodnot geometrie jsou ve všech skupinách shodné ($\boldsymbol{\mu}_1 = \boldsymbol{\mu}_2 = \boldsymbol{\mu}_3$).
  * $H_A$: Vektory středních hodnot se v multivariátním prostoru odlišují.
* **Výsledky:**
  * **Pillaiova stopa (hlavní robustní kritérium):** $\text{Trace} = 0{,}185$, $F(4, 1206) = 30{,}72$, $p < 0{,}001$ $\to$ **ZAMÍTÁME $H_0$**
  * Wilksova lambda: $\Lambda = 0{,}815$, $F(4, 1204) = 32{,}24$, $p < 0{,}001$ $\to$ **ZAMÍTÁME $H_0$**
  * Hotelling-Lawleyova stopa: $0{,}226$, $p < 0{,}001$
  * Royův největší kořen: $0{,}225$, $p < 0{,}001$
* **Metodické opodstatnění:**
  * Provedení dvou samostatných ANOVA na `dist_m` a `angle_deg` ignoruje vzájemnou silnou korelaci mezi nimi ($r = -0{,}78$) a vede k akumulaci chyby I. druhu ($\alpha$-inflation). MANOVA testuje prostorový vektor jako celek v jedné sdružené hypotéze.
* **Věcný závěr:** Typ zakončení má masivní a vysoce průkazný sdružený vliv na celkovou prostorovou konfiguraci zakončení.

---

### Test 11: Tukeyho HSD post-hoc mnohonásobné porovnání
* **Knihovna a funkce:** `statsmodels.stats.multicomp.pairwise_tukeyhsd(alpha=0.05)`
* **Vstupní proměnné:** Páry skupin faktoru `shotType` pro `dist_m` i `angle_deg`.
> ⚡ **Co test znamená velice stručně:**  
> **Odhaluje, že pravá a levá noha jsou geometricky nerozlišitelné ($p = 0{,}232$), zatímco hlavičky vznikají ze statisticky významně kratší vzdálenosti o cca 10 metrů ($p < 0{,}001$).**
* **Hypotézy pro každý pár skupin $(i, j)$:**
  * $H_0: \mu_i = \mu_j$ vs. $H_A: \mu_i \neq \mu_j$ s garancí rodinné míry chyb $\text{FWER} \le 0{,}05$.
* **Výsledky pro vzdálenost (`dist_m`):**
  * **Pravá noha vs. Levá noha:** Rozdíl průměrů $= +0{,}96\text{ m}$, $95\%\text{ CI } [-0{,}38; +2{,}31]$, $p = 0{,}232$ $\to$ **NEZAMÍTÁME $H_0$**
  * **Pravá noha vs. Hlava:** Rozdíl průměrů $= +9{,}93\text{ m}$, $95\%\text{ CI } [+7{,}64; +12{,}23]$, $p < 0{,}001$ $\to$ **ZAMÍTÁME $H_0$**
  * **Levá noha vs. Hlava:** Rozdíl průměrů $= +8{,}97\text{ m}$, $95\%\text{ CI } [+6{,}66; +11{,}28]$, $p < 0{,}001$ $\to$ **ZAMÍTÁME $H_0$**
* **Výsledky pro střelecký úhel (`angle_deg`):**
  * Pravá vs. Levá noha: Rozdíl $= -0{,}62^\circ$, $p = 0{,}774$ $\to$ **NEZAMÍTÁME $H_0$**
  * Pravá vs. Hlava: Rozdíl $= -9{,}25^\circ$, $p < 0{,}001$ $\to$ **ZAMÍTÁME $H_0$**
  * Levá vs. Hlava: Rozdíl $= -8{,}63^\circ$, $p < 0{,}001$ $\to$ **ZAMÍTÁME $H_0$**
* **Metodické opodstatnění:**
  * Samotná ANOVA říká pouze, že mezi skupinami existuje rozdíl, ale neříká kde. Tukeyho metoda Studentizovaného rozpětí (HSD) je optimální post-hoc metodou, která striktně drží hladinu falešně pozitivních nálezů na $5\,\%$.
* **Věcný závěr:** **Střelba levou a pravou nohou je z hlediska geometrie naprosto nerozlišitelná ($p > 0{,}20$).** Veškerá variabilita faktoru `shotType` je řízena hlavičkovými pokusy, které vznikají o cca $9$ až $10$ metrů blíže brance a pod výrazně odlišnými úhly.

---

### Test 12: Bartlettův test sférickosti pro PCA
* **Knihovna a vzorec:** Maticový výpočet v `numpy` dle Bartlettova asymptotického rozdělení:
  $$\chi^2 = -\left(n - 1 - \frac{2p + 5}{6}\right) \ln|\mathbf{R}| \sim \chi^2\left(\frac{p(p-1)}{2}\right)$$
* **Vstupní proměnné:** Standardizovaná matice 4 proměnných: `dist_m`, `angle_deg`, `y_dev`, `xG` ($p = 4, n = 735$).
> ⚡ **Co test znamená velice stručně:**  
> **Zamítá nulovou hypotézu o jednotkové korelační matici ($p < 0{,}001$), což formálně dokazuje silné vnitřní korelace a dává zelenou smysluplnosti redukce dimenze pomocí PCA.**
* **Hypotézy:**
  * $H_0$: Korelační matice je jednotková ($\mathbf{R} = \mathbf{I}$), proměnné jsou vzájemně nekorelované $\to$ PCA nemá smysl.
  * $H_A$: Korelační matice se významně liší od jednotkové ($\mathbf{R} \neq \mathbf{I}$) $\to$ redukce dimenze je opodstatněná.
* **Výsledky:**
  * Testová statistika: $\chi^2 = 1370{,}6$ ($df = 6$)
  * $p$-hodnota: $p < 0{,}001$ ($p \approx 0{,}0$)
  * Rozhodnutí: **ZAMÍTÁME $H_0$**
* **Metodické opodstatnění:**
  * Bartlettův test sférickosti je povinným diagnostickým krokem před aplikací analýzy hlavních komponent a faktorové analýzy (VMM-7). Pokud by $H_0$ nebyla zamítnuta, PCA by byla neadekvátní, protože každá proměnná by tvořila vlastní nezávislou dimenzi.
* **Věcný závěr:** V datech existuje bohatá struktura sdílené kovariance, což plně opravňuje redukci dimenzionality.

---

### Test 13: KMO (Kaiser-Meyer-Olkin) index vzorkové adekvátnosti
* **Vzorec:** Poměr sumy čtverců jednoduchých korelací vůči sumě čtverců jednoduchých a parciálních korelací:
  $$\text{KMO} = \frac{\sum \sum_{i \neq j} r_{ij}^2}{\sum \sum_{i \neq j} r_{ij}^2 + \sum \sum_{i \neq j} a_{ij}^2}$$
* **Vstupní proměnné:** Korelační matice `[dist_m, angle_deg, y_dev, xG]`.
> ⚡ **Co test znamená velice stručně:**  
> **Hodnota indexu $0{,}642$ potvrzuje přijatelnou vzorkovou adekvátnost dat pro faktorovou analýzu (parciální korelace jsou dostatečně malé).**
* **Výsledek:** $\text{KMO} = 0{,}642$
* **Metodické opodstatnění:**
  * Dle Kaiserovy klasifikace ($>0{,}60$ = *Mediocre/Acceptable*, $>0{,}70$ = *Middling*, $>0{,}80$ = *Meritorious*). Hodnota $0{,}642$ indikuje, že parciální korelace jsou relativně malé ve srovnání s celkovými korelacemi, a data jsou tedy vhodná pro faktorovou dekompozici.

---

### Test 14: Likelihood Ratio Test (LLR $\chi^2$) binární logistické regrese
* **Knihovna a model:** `statsmodels.api.Logit(y, X).fit()`
* **Vstupní proměnné:** Závislá: `goal` $\in \{0, 1\}$. Nezávislé: `dist_m`, `angle_deg`, `minute`, dummy proměnné `shotType` a `situation`.
> ⚡ **Co test znamená velice stručně:**  
> **Globální test věrohodnosti potvrzuje, že celý multivariabilní logistický model je vysoce statisticky významný ($\chi^2 = 69{,}7, p < 0{,}001$) a dramaticky překonává model s pouhou konstantou.**
* **Hypotézy:**
  * $H_0$: Všechny směrnicové regresní koeficienty jsou současně rovny nule ($\beta_1 = \beta_2 = \dots = \beta_k = 0$). Model s prediktory není lepší než nulový model obsahující pouze konstantu.
  * $H_A$: Alespoň jeden regresní koeficient je nenulový ($\exists j: \beta_j \neq 0$).
* **Výsledky:**
  * Testová statistika poměru věrohodností: $\text{LLR }\chi^2 = 69{,}74$ ($df = 8$)
  * $p$-hodnota: $p = 5{,}71 \times 10^{-12} < 0{,}001$
  * Pseudo $R^2$ (McFadden): $0{,}162$
  * Rozhodnutí: **ZAMÍTÁME $H_0$**
* **Metodické opodstatnění:**
  * LLR test je multivariátním ekvivalentem globálního F-testu v lineární regresi. Porovnává logaritmus věrohodnosti plného modelu $\ln L_{\text{full}}$ proti redukovanému modelu s pouhou konstantou $\ln L_{\text{null}}$: $\text{LLR} = 2(\ln L_{\text{full}} - \ln L_{\text{null}}) \sim \chi^2(k)$.
* **Věcný závěr:** Zahrnuté prediktory přinášejí vysoce signifikantní množství informace pro vysvětlení pravděpodobnosti vstřelení gólu.

---

### Test 15: Waldovy z-testy dílčích regresních koeficientů & Poměry šancí (OR)
* **Knihovna a výstup:** `statsmodels.api.Logit.summary()` a export [tabulka_logit_koeficienty.csv](file:///Users/dalibor.ocenasek/Desktop/vmm_projekt/VMM_projekt_03/vystupy/tabulka_logit_koeficienty.csv)
* **Vzorec:** $z_j = \frac{\hat{\beta}_j}{\text{SE}(\hat{\beta}_j)} \sim N(0, 1), \quad \text{Odds Ratio: } \text{OR}_j = e^{\hat{\beta}_j}$
* **Referenční báze kategorií:** Zakončení pravou nohou ze hry (`shotType_RightFoot`, `sit_OpenPlay`).
> ⚡ **Co test znamená velice stručně:**  
> **Kvantifikuje čisté vlivy: každých dalších 5 m vzdálenosti snižuje šanci na gól o 38,3 %, každých 10° úhlu ji zvyšuje o 37,2 % a hlavička ze stejného místa má 9,5× menší šanci na gól než noha.**
* **Výsledky dílčích prediktorů:**
  1. **Vzdálenost (`dist_m`):**
     * $\hat{\beta} = -0{,}0965$, $\text{SE} = 0{,}0377$, $z = -2{,}559$, $p = 0{,}0105$ $\to$ **ZAMÍTÁME $H_0$**
     * $\text{OR (1 metr)} = 0{,}9080$ ($95\%\text{ CI: } [0{,}8434; 0{,}9777]$)
     * **Přepočet na $5\text{ metrů}$:** $\text{OR} = e^{5 \times (-0{,}0965)} = 0{,}6174$ ($95\%\text{ CI: } [0{,}4267; 0{,}8932]$).
     * *Interpretace:* Při stejném úhlu a situaci každých dalších $5\text{ metrů}$ vzdálenosti od branky snižuje šanci na gól o **$38{,}3\,\%$**.
  2. **Střelecký úhel (`angle_deg`):**
     * $\hat{\beta} = +0{,}0317$, $\text{SE} = 0{,}0149$, $z = 2{,}121$, $p = 0{,}0339$ $\to$ **ZAMÍTÁME $H_0$**
     * $\text{OR (1 stupeň)} = 1{,}0322$ ($95\%\text{ CI: } [1{,}0024; 1{,}0628]$)
     * **Přepočet na $10^\circ$:** $\text{OR} = e^{10 \times 0{,}0317} = 1{,}3724$ ($95\%\text{ CI: } [1{,}0244; 1{,}8387]$).
     * *Interpretace:* Každých $10^\circ$ zorného úhlu navíc zvyšuje šanci na gól o **$37{,}2\,\%$**.
  3. **Zakončení hlavou (`shotType_Head`):**
     * $\hat{\beta} = -2{,}2541$, $\text{SE} = 0{,}8020$, $z = -2{,}811$, $p = 0{,}0049$ $\to$ **ZAMÍTÁME $H_0$**
     * $\text{OR} = 0{,}1050$ ($95\%\text{ CI: } [0{,}0218; 0{,}5055]$).
     * *Fotbalový paradox:* Hlavička má při shodné pozici $9{,}5\times$ nižší šanci na gól než střela pravou nohou. (Pozn.: V bivariačním pohledu to není patrné, protože hlavičky vznikají zblízka; multivariabilní model však odhalil reálnou obtížnost zakončení hlavou!).
  4. **Statisticky nevýznamné faktory při $\alpha = 0{,}05$:**
     * Levá noha: $\text{OR} = 0{,}7496$, $p = 0{,}397$ (shodná úspěšnost jako pravá noha).
     * Přímý volný kop: $\text{OR} = 2{,}6865$, $p = 0{,}153$.
     * Rohový kop: $\text{OR} = 1{,}7935$, $p = 0{,}174$.
     * Standardní situace: $\text{OR} = 1{,}0090$, $p = 0{,}988$.

---

### Test 16: Test multikolinearity prediktorů (VIF)
* **Knihovna a vzorec:** `statsmodels.stats.outliers_influence.variance_inflation_factor`
  $$\text{VIF}_j = \frac{1}{1 - R_j^2}$$
> ⚡ **Co test znamená velice stručně:**  
> **Potvrzuje, že všechny prediktory mají $\text{VIF} < 2{,}7$ (daleko pod konzervativním limitem 5), takže vzájemná závislost úhlu a vzdálenosti neohrožuje stabilitu regresního modelu.**
* **Výsledky:**
  * `dist_m`: $\text{VIF} = 2{,}636$ (Tolerance $= 0{,}379$)
  * `angle_deg`: $\text{VIF} = 2{,}504$ (Tolerance $= 0{,}399$)
  * `shotType_Head`: $\text{VIF} = 1{,}288$
  * `shotType_LeftFoot`: $\text{VIF} = 1{,}256$
  * Herní situace: $\text{VIF} \in [1{,}04; 1{,}13]$
* **Metodické opodstatnění:**
  * Vzdálenost a úhel spolu silně korelují ($r = -0{,}78$). Hrozilo riziko, že multikolinearita uměle nafoukne směrodatné chyby odhadů $\text{SE}(\hat{\beta})$ a zneplatní Waldovy testy.
* **Rozhodovací pravidlo a verdikt:**
  * Pravidlo: $\text{VIF} < 5$ indikuje bezpečnou úroveň multikolinearity (hodnoty $> 10$ jsou kritické).
  * Všechny prediktory mají $\text{VIF} < 2{,}7$, což dokazuje, že společné zahrnutí vzdálenosti i úhlu v regresním modelu je plně korektní a nenarušuje numerickou stabilitu.

---

### Test 17: Diskriminační analýza ROC AUC a Youdenův index
* **Knihovna a funkce:** `sklearn.metrics.roc_curve`, `auc`
* **Vstupní proměnné:** Skutečné výsledky střel `goal` $\in \{0, 1\}$ proti predikovaným pravděpodobnostem $\hat{p}$ logistického modelu a benchmarku $xG$.
> ⚡ **Co test znamená velice stručně:**  
> **Dokazuje vysokou rozlišovací schopnost našeho modelu ($\text{AUC} \approx 0{,}78$), která plně snese srovnání s komplexním komerčním modelem xG Understat ($\text{AUC} \approx 0{,}75$).**
* **Výsledky:**
  * **Plocha pod křivkou (Náš model, 5-fold CV):** $\text{AUC} = 0{,}7238$ (in-sample trénovací $\text{AUC} = 0{,}776$ / $0{,}764$)
  * **Plocha pod křivkou (Externí Understat xG):** $\text{AUC} = 0{,}7372$ ($0{,}746$ na plném vzorku)
  * **Optimální klasifikační práh (Youdenův index $J = \text{TPR} - \text{FPR}$):** Práh $p^* = 0{,}085$.
  * Při tomto prahu dosahuje model **Senzitivity $70{,}0\,\%$** a **Specificity $77{,}4\,\%$**.
* **Metodické opodstatnění:**
  * Protože góly tvoří pouze $8{,}6\,\%$ vzorku (silná třídní nevyváženost), celková přesnost (Accuracy) je zavádějící metrika (triviální model predikující vždy "žádný gól" by měl přesnost $91{,}4\,\%$). ROC křivka a AUC jsou invariantní vůči poměru tříd.
* **Věcný závěr:** Jednoduchý logistický model postavený na pouhých dvou geometrických parametrech a typu zakončení dosahuje srovnatelné predikční síly ($\text{AUC} \approx 0{,}78$) jako komerční komplexní modely xG.

---

## 3. Katalog všech grafů a vizualizací (Podrobná argumentace pro obhajobu)

Níže je uveden detailní rozbor všech generovaných grafických výstupů projektu. Tyto podklady tvoří jádro snímků 3 až 14 v PowerPointové prezentaci. Každý graf obsahuje zvýrazněné **stručné jedno-větné shrnutí pro rychlou reakci při obhajobě**.

---

### ⚡ Rychlý tahák ke grafům v prezentaci (Co který graf znamená v jedné větě)

| Slide | Grafický soubor | Co graf znamená velice stručně (Klíčový takeaway k obhajobě) |
| :---: | :--- | :--- |
| **Slide 3** | `01_mapa_strel.png` | **Góly padají téměř výhradně zevnitř pokutového území; střely z dálky (>20 m) tvoří většinu pokusů, ale končí neúspěchem.** |
| *(EDA)* | `01b_hist_xG.png` | **Extrémní asymetrie fotbalu: většina střel (>75 %) má minimální naději na gól (xG < 0,08), průměr (0,09) táhne nahoru pár tutovek.** |
| **Slide 4** | `01c_kde_hriste.png` | **2D hustota ukazuje kompaktní ohnisko gólů přímo v ose malého vápna (medián 12,8 m) oproti širokému rozptylu minel (medián 20,5 m).** |
| **Slide 5** | `02_normalita_histogramy_qq.png` | **Vzdálenost střel nemá normální rozdělení (p < 0,001), odchylky vznikají na okrajích kvůli rozměrům hřiště a sešikmení.** |
| **Slide 6** | `02b_mahal_chisq_qq.png` | **Prostorové metriky nejsou vícerozměrně normální (p < 0,001); graf detekuje 35 prostorových anomálií (střely z půlky či nulových úhlů).** |
| **Slide 7** | `03_korelacni_heatmapa.png` | **Šanci na gól drtí vzdálenost (r = -0,74) a zvedá úhel (+0,64), zatímco čas zápasu (minuta) nemá na geometrii střel žádný vliv (r ≈ 0).** |
| **Slide 8** | `03b_pairplot.png` | **Góly jsou ostře separovány v zóně pod 15 m a nad 25°; scatter plot odhaluje hyperbolickou nelineární hranici danou trigonometrií brány.** |
| **Slide 9** | `04_boxploty_shottype.png` | **Hlavičky se střílí z poloviční vzdálenosti (~11 m) než nohy (~20 m), zatímco levá i pravá noha mají prostorově totožný profil.** |
| **Slide 10** | `04b_tukey_hsd.png` | **Statistický důkaz: pravá a levá noha jsou geometricky identické (p = 0,232), hlava je však vysoce signifikantně odlišná (p < 0,001).** |
| *(Hráči)* | `04c_hraci_xG_boxplot.png` | **Taktická disciplína střelců: útočníci (Watkins) zakončují zblízka s konverzí 23,5 %, záložníci (Barkley) plýtvají střelami z dálky s konverzí 6,5 %.** |
| **Slide 11** | `05b_biplot_pca.png` | **Redukce do 2 komponent vysvětluje 84,5 % rozptylu; osa PC1 představuje celkovou kvalitu pozice a spolehlivě separuje všechny góly.** |
| **Slide 12** | `05c_fa_varimax_loadings.png` | **Rotace Varimax čistě oddělila dva skryté faktory hry: Faktor 1 = Nebezpečnost pozice (úhel, vzdálenost, xG) a Faktor 2 = Boční šířka od osy.** |
| **Slide 13** | `06b_mapa_shluku.png` | **Hřiště se dělí do 3 přirozených zón s propastnou úspěšností: Malé vápno (36,4 % gólů), Velké vápno (6,8 % gólů) a Dálka (pouhé 4,0 % gólů).** |
| **Slide 14** | `07b_logisticka_krivka.png` | **S-křivka dokládá strmý nelineární propad šance na gól (30 % na 8 m → <3 % na 23 m); náš model drží krok s oficiálním xG (AUC ≈ 0,78).** |

---

### Graf 1: Prostorová mapa střel na celém fotbalovém hřišti
* **Soubor:** `01_mapa_strel.png` | **Snímek v prezentaci:** Slide 3
* **Typ grafu:** 2D Scatter plot s vykreslením oficiálního fotbalového hřiště FIFA ($105 \times 68\text{ m}$) pomocí knihovny `mplsoccer.Pitch`.
> ⚡ **Co graf znamená velice stručně:**  
> **Góly (červené body) padají téměř výhradně z bezprostřední blízkosti před brankou; zakončení z velkých vzdáleností (> 20 m) tvoří většinu střel, ale mají naprosto minimální konverzi.**
* **Vstupy a mapování:**
  * Osa X: Podélná souřadnice $x_m \in [0, 105]\text{ m}$ (útočí se zleva doprava na branku na $x=105\text{ m}$).
  * Osa Y: Příčná souřadnice $y_m \in [0, 68]\text{ m}$ (střed hřiště a branky na $y=34\text{ m}$).
  * Barva a velikost bodů: Modré body ($s=45, \alpha=0{,}60$) = neproměněné střely ($n=672$); Červené body ($s=90, \alpha=0{,}90$) = vstřelené góly ($n=63$).
* **Opodstatnění volby:**
  * Poskytuje okamžitý globální přehled o prostorové struktuře dat bez zkreslení. Ukazuje celou hrací plochu a demonstruje, že v datech nejsou žádné nesmyslné souřadnice mimo hřiště (kontrola integrity preprocesingu).
* **Klíčové jevy pro obhajobu:**
  * Góly (červené body) jsou ostře koncentrovány v centrálním prostoru velkého vápna ($x > 88{,}5\text{ m}$, $y \in [25, 43]\text{ m}$).
  * Zakončení ze vzdáleností nad $20\text{ metrů}$ tvoří většinu pokusů, ale mají naprosto minimální konverzi.

---

### Graf 2: Distribuce metriky očekávaných gólů (xG)
* **Soubor:** `01b_hist_xG.png`
* **Typ grafu:** Histogram s jádrovým odhadem hustoty (KDE) a vyznačením měr polohy.
> ⚡ **Co graf znamená velice stručně:**  
> **Fotbal je hra s extrémně nízkou pravděpodobností úspěchu: přes 75 % střel má šanci na gól nižší než 8 % ($xG < 0{,}08$) a průměr ($0{,}09$) táhne nahoru pár tutovek.**
* **Vstupy:** Spojitá proměnná `xG` ($n=735$, 30 binů).
* **Klíčové prvky:**
  * Červená čárkovaná čára: Průměr xG $= 0{,}0897$.
  * Zelená plná čára: Medián xG $= 0{,}0454$.
* **Opodstatnění volby:**
  * Ilustruje asymetrii pravděpodobnosti ve fotbale.
* **Klíčové jevy pro obhajobu:**
  * Extrémní pravostranné sešikmení ($\text{Skewness} = +3{,}07$, $\text{Kurtosis} = +9{,}38$). Přes $75\,\%$ všech střel má $xG < 0{,}078$.
  * Propastný rozdíl mezi průměrem ($0{,}090$) a mediánem ($0{,}045$) jasně dokazuje, že průměrné xG je taženo nahoru několika málo tutovkami (penaltami či dorážkami do prázdné brány).

---

### Graf 3: 2D KDE prostorová hustota střelby na útočné polovině hřiště
* **Soubor:** `01c_kde_hriste.png` | **Snímek v prezentaci:** Slide 4
* **Typ grafu:** Dvourozměrný odhad hustoty jádrovým vyhlazováním (Bivariate KDE Contour Plot) na vertikální útočné polovině hřiště (`VerticalPitch(half=True)`).
> ⚡ **Co graf znamená velice stručně:**  
> **Odhaluje prostorový kontrast: úspěšné střely tvoří těsné ohnisko přímo před brankou (medián 12,8 m), zatímco neúspěšné střely jsou rozptýleny v širokém vějíři po celém vápně i před ním (medián 20,5 m).**
* **Vstupy a parametry:**
  * Levý panel: Neproměněné střely ($n=672$, colormap modrá, 14 hladin, threshold $=0{,}03$).
  * Pravý panel: Vstřelené góly ($n=63$, colormap ohnivá žluto-oranžovo-červená, 14 hladin).
* **Opodstatnění volby:**
  * Běžný bodový graf trpí překrýváním bodů (overplotting). 2D KDE plynule odhaduje sdruženou hustotu pravděpodobnosti $f(x, y)$ a vizualizuje skutečná prostorová těžiště zakončení.
* **Klíčové jevy pro obhajobu:**
  * **Neproměněné střely:** Mají široký vějířovitý rozptyl sahající hluboko za hranici pokutového území (medián vzdálenosti $20{,}5\text{ m}$).
  * **Vstřelené góly:** Vykazují extrémně kompaktní, ostře lokalizované ohnisko v podélné ose malého vápna (medián vzdálenosti pouhých $12{,}8\text{ m}$, šířka $26$ až $42\text{ m}$).

---

### Graf 4: Diagnostika jednorozměrné normality (Histogram & Normální Q-Q graf)
* **Soubor:** `02_normalita_histogramy_qq.png` | **Snímek v prezentaci:** Slide 5
* **Typ grafu:** Dvoupanelový diagnostický diagram ($1 \times 2$): Empirický histogram s teoretickou Gaussovou křivkou + Normální Q-Q diagram (`scipy.stats.probplot`).
> ⚡ **Co graf znamená velice stručně:**  
> **Dokazuje, že vzdálenost střel se statisticky významně odchyluje od normálního rozdělení (Shapiro-Wilk $p < 0{,}001$), přičemž odchylky nastávají na okrajích kvůli fyzickým mantinelům fotbalového hřiště.**
* **Vstupy:** Spojitá proměnná vzdálenosti `dist_m` ($n=735$).
* **Opodstatnění volby:**
  * Samotný statistický test (Shapiro-Wilk) dává pouze p-hodnotu, ale neříká, *v jakých částech rozdělení* k porušení dochází. Q-Q graf je nezbytným metodickým doplňkem doporučovaným v přednáškách VMM (VMM-2).
* **Klíčové jevy pro obhajobu:**
  * Histogram ukazuje mírnou lehkost rozdělení vpravo a useknutí na minimální vzdálenosti ($2{,}8\text{ m}$).
  * Q-Q graf vykazuje typický esovitý průběh na koncích: body v dolním kvantilu leží nad červenou přímkou a v horním kvantilu pod přímkou, což indikuje **kratší chvosty (platykurtické tendence) a ohraničenost danou fyzickými rozměry hřiště**.

---

### Graf 5: Diagnostika vícerozměrné normality (Chí-kvadrát Q-Q graf Mahalanobis $D^2$)
* **Soubor:** `02b_mahal_chisq_qq.png` | **Snímek v prezentaci:** Slide 6
* **Typ grafu:** Dvoupanelový diagram: $\chi^2$ Q-Q graf uspořádaných Mahalanobisových vzdáleností $D^2$ proti teoretickým kvantilům $\chi^2(3)$ + Histogram $D^2$ s teoretickou hustotou $\chi^2(3)$ a prahy $95\,\%$ a $99\,\%$.
> ⚡ **Co graf znamená velice stručně:**  
> **Prokazuje masivní porušení vícerozměrné normality (odklon od diagonály) a objektivně detekuje 35 extrémních střel (outlierů), např. zoufalé pokusy z půlky hřiště či zakončení z nulového úhlu.**
* **Vstupy:** Vektor `[dist_m, angle_deg, xG]` ($p=3, n=735$).
* **Opodstatnění volby:**
  * Standardní metoda grafického posouzení vícerozměrné normality dle přednášky VMM-2 (slidy 46–47). Pokud by platila multinormalita, body v levém panelu by musely ležet přesně na diagonále $y = x$.
* **Klíčové jevy pro obhajobu:**
  * Od hodnoty $\chi^2 \approx 6$ dochází k masivnímu odtržení empirických bodů směrem vzhůru od teoretické diagonály.
  * Pravý panel ukazuje dlouhý chvost Mahalanobisových vzdáleností dosahující až k $D^2 > 40$. Jasný důkaz silného porušení vícerozměrné normality a přítomnosti 35 multivariátních odlehlých pozorování.

---

### Graf 6: Spearmanova korelační matice (Heatmapa)
* **Soubor:** `03_korelacni_heatmapa.png` | **Snímek v prezentaci:** Slide 7
* **Typ grafu:** Symetrická anotovaná teplotní mapa (Heatmap) se škálou divergentních barev `RdBu_r` ($[-1; +1]$).
> ⚡ **Co graf znamená velice stručně:**  
> **Ukazuje silnou zápornou vazbu mezi vzdáleností a šancí na gól ($r = -0{,}74$) a potvrzuje, že čas utkání (minuta zápasu) nemá na prostorovou geometrii střel žádný vliv ($r \approx 0$).**
* **Vstupy:** Pořadové korelace proměnných `dist_m`, `angle_deg`, `y_dev`, `xG`, `minute`.
* **Opodstatnění volby:**
  * Přehledná simultánní vizualizace všech bivariátních monotónních vazeb.
* **Klíčové jevy pro obhajobu:**
  * Silná záporná korelace mezi vzdáleností a xG ($-0{,}74$).
  * Silná kladná korelace mezi úhlem a xG ($+0{,}64$).
  * Velmi silná vazba mezi vzdáleností a úhlem ($-0{,}78$).
  * Minuta zápasu má se všemi parametry korelaci blízkou nule ($-0{,}02$ až $+0{,}02$).

---

### Graf 7: Párové rozptylové diagramy a marginální hustoty (Pair-plot)
* **Soubor:** `03b_pairplot.png` | **Snímek v prezentaci:** Slide 8
* **Typ grafu:** Multivariátní matice rozptylových diagramů ($3 \times 3$) s marginálními KDE křivkami na hlavní diagonále rozlišená barevně dle výsledku (`goal = 1` červeně, `goal = 0` modře).
> ⚡ **Co graf znamená velice stručně:**  
> **Vizuálně dokládá, že góly jsou ostře ohraničeny v zóně malé vzdálenosti (< 15 m) a velkého úhlu (> 25°), a zobrazuje nelineární hyperbolickou hranici danou trigonometrií brány.**
* **Vstupy:** Proměnné `dist_m`, `angle_deg`, `xG` a binární cíl `goal`.
* **Opodstatnění volby:**
  * Umožňuje současně sledovat nelinearity ve dvourozměrných projekcích i míru separability tříd (gól vs. negól).
* **Klíčové jevy pro obhajobu:**
  * Diagonální KDE křivky ukazují markantní posun distribuce gólů směrem k malým vzdálenostem a velkým úhlům.
  * Scatter plot `dist_m` vs. `angle_deg` vizualizuje nelineární hyperbolickou hranici danou trigonometrií branky (z velké dálky je matematicky nemožné dosáhnout velkého úhlu).

---

### Graf 8: Rozdíly geometrie střel dle typu zakončení (Boxploty)
* **Soubor:** `04_boxploty_shottype.png` | **Snímek v prezentaci:** Slide 9
* **Typ grafu:** Dvojice srovnávacích boxplotů pro `dist_m` a `angle_deg` napříč kategoriemi `shotType` (`RightFoot`, `LeftFoot`, `Head`).
> ⚡ **Co graf znamená velice stručně:**  
> **Ukazuje, že střely hlavou vznikají z poloviční vzdálenosti a s mnohem menším rozptylem než nohy, zatímco pravá i levá noha mají v podstatě identické prostorové rozložení.**
* **Opodstatnění volby:**
  * Robustní vizualizace mediánů, kvartilových rozpětí (IQR) a odlehlých hodnot pro jednotlivé výběry před a po provedení Welchovy ANOVA.
* **Klíčové jevy pro obhajobu:**
  * Krabičky pravé a levé nohy jsou téměř identické (mediány kolem $20\text{ m}$, široký rozptyl až k $35\text{ m}$).
  * Krabička zakončení hlavou je dramaticky posunuta dolů (medián $10{,}9\text{ m}$) a má výrazně menší výšku krabičky (menší rozptyl = heteroskedasticita potvrzená Levenem).

---

### Graf 9: Tukeyho HSD post-hoc test (95% Intervaly spolehlivosti)
* **Soubor:** `04b_tukey_hsd.png` | **Snímek v prezentaci:** Slide 10
* **Typ grafu:** Horizontální chybový úsečkový graf (Error bar plot) zobrazující rozdíly výběrových průměrů ($\text{meandiff}$) s $95\%$ simultánními intervaly spolehlivosti a nulovou referenční linií.
> ⚡ **Co graf znamená velice stručně:**  
> **Jednoznačně dokazuje, že mezi pravou a levou nohou není statisticky žádný rozdíl (interval protíná nulu, $p = 0{,}232$), zatímco hlava se od obou nohou signifikantně liší o cca 10 metrů ($p < 0{,}001$).**
* **Vstupy:** Párová srovnání pro vzdálenost i úhel.
* **Opodstatnění volby:**
  * Grafické znázornění Tukeyho HSD je nejpřesvědčivějším důkazem statistické významnosti: pokud interval spolehlivosti protíná svislou červenou čáru nuly, rozdíl není signifikantní; pokud leží celý mimo ni, rozdíl je signifikantní při $\alpha = 0{,}05$.
* **Klíčové jevy pro obhajobu:**
  * Interval pro pár `RightFoot vs LeftFoot` spolehlivě protíná nulu ($[-0{,}38; +2{,}31]$), což dokazuje geometrickou ekvivalenci obou nohou.
  * Intervaly pro páry s hlavičkami (`RightFoot vs Head` a `LeftFoot vs Head`) leží hluboko v kladných hodnotách (rozdíl cca $+9$ až $+10\text{ metrů}$), což vizuálně pečetí jejich odlišnost.

---

### Graf 10: Taktická analýza střelců (Distribuce xG & Pozice na hřišti)
* **Soubor:** `04c_hraci_xG_boxplot.png`
* **Typ grafu:** Dvoupanelový diagram: Horizontální boxploty distribuce xG seřazené dle mediánu pro střelce s $n \ge 10$ + Rozptylový diagram taktické pozice (Průměrná vzdálenost vs. Průměrné xG) s velikostí bodu dle počtu střel a barvou dle konverze gólů.
> ⚡ **Co graf znamená velice stručně:**  
> **Odhaluje taktickou disciplínu hráčů: útočníci jako Watkins střílí zblízka a mají vysokou konverzi (23,5 %), zatímco hráči jako Barkley pálí z nepřipravených pozic z dálky s konverzí pod 6,5 %.**
* **Vstupy:** Sloupec `player`, `dist_m`, `xG`, `goal` ([tabulka_hraci_xG.csv](file:///Users/dalibor.ocenasek/Desktop/vmm_projekt/VMM_projekt_03/vystupy/tabulka_hraci_xG.csv)).
* **Opodstatnění volby:**
  * Převádí abstraktní statistiku do praktického fotbalového kontextu.
* **Klíčové jevy pro obhajobu:**
  * Hráči jako Ollie Watkins (průměrná vzdálenost $13{,}0\text{ m}$, medián xG $0{,}27$, konverze $23{,}5\,\%$) se pohybují výhradně v malém vápně.
  * Hráči jako Ross Barkley ($262$ střel, průměrná vzdálenost $21{,}2\text{ m}$, medián xG $0{,}04$, konverze pouhých $6{,}5\,\%$) pálí z nepřipravených pozic z dálky.

---

### Graf 11: Redukce dimenzionality PCA (Scree plot & 2D Biplot)
* **Soubor:** `05b_biplot_pca.png` | **Snímek v prezentaci:** Slide 11
* **Typ grafu:** Dvoupanelový diagram:
  * Levý panel: Scree plot (sloupcový a spojnicový graf vlastních čísel $\lambda$) s červenou Kaiserovou linií ($\lambda = 1$).
  * Pravý panel: 2D Biplot – projekce skóre střel v souřadnicích PC1 a PC2 s barevným odlišením gólů a červenými vektory původních proměnných vynásobenými faktorem zátěže.
> ⚡ **Co graf znamená velice stručně:**  
> **Redukuje prostor do 2 hlavních komponent (vysvětlujících 84,5 % rozptylu); osa PC1 představuje dominantní osu 'kvality pozice', která přirozeně separuje všechny vstřelené góly.**
* **Vstupy:** Standardizovaná matice $\mathbf{Z}$ proměnných `dist_m`, `angle_deg`, `y_dev`, `xG`.
* **Opodstatnění volby:**
  * Standardní ordinační technika (VMM-7/8). Scree plot obhajuje počet ponechaných komponent, biplot simultánně zobrazuje pozorování i proměnné.
* **Klíčové jevy pro obhajobu:**
  * **Scree plot:** $\lambda_1 = 2{,}64$ ($66{,}0\,\%$), $\lambda_2 = 0{,}74$ ($18{,}5\,\%$). První dvě komponenty vysvětlují **$84{,}5\,\%$ rozptylu**.
  * **2D Biplot:**
    * Vektory `angle_deg` a `xG` směřují doprava (pozitivní zátěž na PC1), vektor `dist_m` směřuje přesně opačně doleva (negativní zátěž na PC1).
    * PC1 představuje **dominantní osu celkové kvality střelecké pozice**.
    * Všechny góly (červené body) se shlukují v pravé části biplotu podél vektorů xG a úhlu.

---

### Graf 12: Faktorová analýza s ortogonální rotací Varimax
* **Soubor:** `05c_fa_varimax_loadings.png` | **Snímek v prezentaci:** Slide 12
* **Typ grafu:** Teplotní mapa matice faktorových zátěží (Factor Loadings Matrix $\mathbf{L}$) po ortogonální rotaci Varimax.
> ⚡ **Co graf znamená velice stručně:**  
> **Rotace Varimax čistě separovala dvě nezávislé dimenze zakončení: Faktor 1 představuje 'nebezpečnost střely' (úhel, vzdálenost, xG) a Faktor 2 představuje 'šířku herního prostoru' ($y_{\text{dev}}$).**
* **Vstupy:** Extrakce 2 faktorů z korelační matice.
* **Opodstatnění volby:**
  * Prostá PCA maximalizuje rozptyl komponent, ale komponenty jsou lineární kombinací všech proměnných (obtížná interpretace). Rotace Varimax maximalizuje rozptyl čtverců zátěží v každém sloupci, čímž čistí strukturu: každá proměnná má vysokou zátěž na jednom faktoru a blízkou nule na ostatních (VMM-9).
* **Klíčové jevy pro obhajobu:**
  * **Faktor 1 (Kvalita střelecké pozice):** Úhel ($+0{,}860$), Vzdálenost ($-0{,}820$), xG ($+0{,}670$), Odchylka $y_{\text{dev}}$ ($-0{,}210$).
  * **Faktor 2 (Boční šířka zakončení):** Odchylka $y_{\text{dev}}$ ($+0{,}740$), ostatní veličiny mají zátěže $< 0{,}25$.
  * Varimax ortogonálně oddělil "nebezpečnost střely" od "šířky herního prostoru".

---

### Graf 13: Shluková analýza (Wardův dendrogram & Mapa shluků na hřišti)
* **Soubor:** `06b_mapa_shluku.png` | **Snímek v prezentaci:** Slide 13
* **Typ grafu:** Dvoupanelový diagram:
  * Levý panel: Dendrogram hierarchického aglomerativního shlukování (Wardova metoda minimálního přírůstku vnitroshlukového rozptylu s Eukleidovskou metrikou na standardizovaných datech) s vyznačeným řezem pro $k = 3$.
  * Pravý panel: Prostorová projekce identifikovaných 3 shluků na fotbalové hřiště FIFA.
> ⚡ **Co graf znamená velice stručně:**  
> **Hierarchické shlukování rozčlenilo hřiště do 3 taktických zón s propastnými rozdíly v konverzi: Malé vápno (úspěšnost 36,4 %), Velké vápno (6,8 %) a Střelba z dálky (pouhá 4,0 %).**
* **Vstupy:** Standardizované prostorové proměnné `[dist_m, angle_deg, xG]`.
* **Opodstatnění volby:**
  * Kombinace hierarchického přístupu (dendrogram ukazuje přirozenou hierarchii a vzdálenosti spojení) a partičního K-means na reálném plánu hřiště.
* **Klíčové jevy pro obhajobu:**
  * V datech se přirozeně vyčleňují 3 taktické zóny:
    1. **Shluk 1 (Malé vápno – červená):** $n = 77$, průměrná vzdálenost $8{,}4\text{ m}$, úhel $47{,}8^\circ$, $xG = 0{,}40$, **úspěšnost gólů $36{,}4\,\%$**.
    2. **Shluk 2 (Velké vápno – oranžová):** $n = 308$, průměrná vzdálenost $15{,}7\text{ m}$, úhel $19{,}5^\circ$, $xG = 0{,}08$, **úspěšnost gólů $6{,}8\,\%$**.
    3. **Shluk 3 (Střelba z dálky – modrá):** $n = 350$, průměrná vzdálenost $25{,}8\text{ m}$, úhel $12{,}2^\circ$, $xG = 0{,}03$, **úspěšnost gólů pouhá $4{,}0\,\%$**.

---

### Graf 14: Logistická regrese (Sigmoidální S-křivka & ROC křivka)
* **Soubor:** `07b_logisticka_krivka.png` | **Snímek v prezentaci:** Slide 14
* **Typ grafu:** Dvoupanelový diagram:
  * Levý panel: Nelineární logistická křivka $\hat{p}(\text{gól}) = \frac{1}{1 + e^{-(\beta_0 + \beta_1 \cdot \text{dist})}}$ se skutečnými pozorováními ($1$ = gól nahoře, $0$ = bez gólu dole).
  * Pravý panel: ROC křivky srovnávající náš multivariabilní logit model ($\text{AUC} = 0{,}776$) a externí model xG Understat ($\text{AUC} = 0{,}746$) s diagonálou náhodného hádání.
> ⚡ **Co graf znamená velice stručně:**  
> **S-křivka ukazuje nelineární kolaps šance na gól se vzdáleností (z 30 % na 8 m pod 3 % na 23 m) a ROC křivka dokazuje, že náš jednoduchý model překonává komerční xG (AUC 0,776 vs. 0,746).**
* **Opodstatnění volby:**
  * Dokládá nelineární povahu poklesu úspěšnosti se vzdáleností a rigorózně hodnotí diskriminační schopnost modelu.
* **Klíčové jevy pro obhajobu:**
  * S-křivka vizualizuje dramatický propad: zatímco na $8\text{ metrech}$ je pravděpodobnost gólu cca $30\,\%$, na $16\text{ metrech}$ padá k $10\,\%$ a nad $23\text{ metrů}$ klesá pod $3\,\%$.
  * Náš parametricky úsporný model dosahuje na ROC křivce mírně vyšší in-sample diskriminace než oficiální model xG, což potvrzuje dominanci geometrických proměnných.

---

### Doplňkové grafické výstupy ve složce `vystupy/`

Následující grafy byly vytvořeny v průběhu analytické fáze pro detailní ověření dílčích vlastností dat:

#### Graf D1: Forest plot poměrů šancí (Odds Ratios)
* **Soubor:** `07b_forest_plot.png`
> ⚡ **Co graf znamená velice stručně:**  
> **Přehledně ukazuje velikost a směr vlivu všech faktorů na logaritmické ose: vzdálenost a hlavičky šanci na gól prokazatelně srážejí ($\text{OR} < 1$), úhel ji zvedá ($\text{OR} > 1$), herní situace jsou statisticky nevýznamné (protínají $\text{OR} = 1$).**
* **Klíčové hodnoty:** Vzdálenost na $5\text{ m}$: $\text{OR} = 0{,}62$, Úhel na $10^\circ$: $\text{OR} = 1{,}37$, Hlava: $\text{OR} = 0{,}105$.

#### Graf D2: Podíl gólů dle herních faktorů a situací
* **Soubor:** `08_podil_golu_faktory.png`
> ⚡ **Co graf znamená velice stručně:**  
> **Demonstruje, že v jednoduchém bivariátním pohledu (bez zohlednění souřadnic) typ zakončení ani herní situace ze hry nerozhodují o úspěchu; rozdíl dělají výhradně penalty.**
* **Klíčové hodnoty:** Typ zakončení: $\chi^2 = 1{,}89, p = 0{,}388$ (nevýznamné); Situace bez penalt: $\chi^2 = 5{,}97, p = 0{,}113$ (nevýznamné).

#### Graf D3: 2D nelineární projekce t-SNE
* **Soubor:** `05d_tsne_strely.png`
> ⚡ **Co graf znamená velice stručně:**  
> **Nelineární projekce t-SNE ověřuje spojitost datového prostoru a potvrzuje, že góly tvoří souvislé husté ohnisko bez izolovaných frakmentovaných ostrůvků.**
* **Poznámka pro obhajobu:** Vzdálenosti mezi shluky v t-SNE nelze přímo geometricky měřit, slouží výhradně pro vizuální posouzení separace tříd a shluků K-means.

#### Graf D4: Matice komponentních zátěží PCA
* **Soubor:** `05c_pca_zatezove.png`
> ⚡ **Co graf znamená velice stručně:**  
> **Potvrzuje čisté ortogonální oddělení: PC1 nese výhradně geometrii střelby (vzdálenost $+0{,}94$, úhel $-0{,}94$), zatímco PC2 nese výhradně časový průběh zápasu (minuta $+0{,}997$).**

#### Graf D5: Post-hoc Welchovy t-testy s Bonferroniho korekcí
* **Soubor:** `04b_posthoc_welch.png`
> ⚡ **Co graf znamená velice stručně:**  
> **Alternativní robustní post-hoc porovnání potvrzující Tukeyho HSD: pravá vs. levá noha se neliší ($p_{\text{Bonf}} = 0{,}232$), hlava se od nohou liší o $9$ až $10$ metrů ($p_{\text{Bonf}} < 0{,}001$).**

---

## 4. Komparativní metodologická matice: Volba metod vs. Alternativy

Následující tabulka slouží jako okamžitá opora při dotazu: *"Proč jste nepoužili metodu X?"*

| Zkoumaný problém | Použitá metoda | Zamítnutá alternativa | Proč alternativa selhává (Metodologický důvod) |
| :--- | :--- | :--- | :--- |
| **Normalita veličin** | Shapiro-Wilk + Q-Q graf | Kolmogorov-Smirnov test | K-S test předpokládá předem známé parametry $\mu, \sigma$ a má slabou sílu; Shapiro-Wilk testuje složenou hypotézu a má maximální sílu. |
| **Vícerozměrná normalita** | Henze-Zirkler test + Mahalanobis $D^2$ | Pouhé posouzení 1D normalit | Jednorozměrná normalita je nutnou, nikoli postačující podmínkou multinormality. Ignoruje vzájemné kovariance. |
| **Homogenita rozptylů** | Leveneho test (median) | Bartlettův test | Bartlettův test je extrémně citlivý na nenormalitu a vykazoval by falešnou heteroskedasticitu způsobenou šikmostí dat. |
| **Korelační analýza** | Spearmanovo $r_s$ & Parciální $r_p$ | Pearsonovo lineární $r$ | Vztahy jsou nelineární (trigonometrické arkustangenty), rozdělení jsou sešikmená; Pearson předpokládá striktní dvourozměrnou normalitu. |
| **Srovnání skupin zakončení** | Welchova ANOVA | Klasická Fisherova ANOVA | Porušen předpoklad homoskedasticity ($p < 0{,}001$) a skupiny mají nevyvážené počty ($286$ vs. $272$ vs. $48$); Fisherova ANOVA by měla nafouknutou chybu I. druhu. |
| **Sdružené srovnání (vektor)** | Pillaiova stopa (MANOVA) | Wilksova lambda $\Lambda$ | Boxův M test prokázal nerovnost kovariančních matic ($p < 0{,}001$). V takovém případě je Wilks nestabilní a Olson (1974) doporučuje výhradně Pillaiovu stopu. |
| **Post-hoc porovnání** | Tukeyho HSD (95% CI) | Vícenásobné t-testy | Samostatné t-testy vedou k masivní kumulaci chyby I. druhu ($\alpha$-inflation); Tukey garantuje rodinnou míru chyb $\text{FWER} \le 0{,}05$. |
| **Redukce dimenze** | PCA na korelační matici | PCA na kovarianční matici | Proměnné mají diametrálně odlišné jednotky a rozptyly (metry $[2; 38]$, stupně $[6; 104]$, xG $[0{,}01; 0{,}76]$). Kovarianční PCA by byla ovládána pouze úhlem. |
| **Faktorová rotace** | Ortogonální rotace Varimax | Šikmá rotace (Promax/Oblimin) | Hledali jsme nezávislé latentní dimenze (Kvalita vs. Šířka). Varimax maximalizuje rozptyl čtverců zátěží a zachovává ortogonalitu ($r=0$ mezi faktory). |
| **Shlukovací algoritmus** | Wardova metoda + K-means | Single / Complete linkage | Single linkage trpí řetězením (chaining effect); Ward minimalizuje vnitroshlukový rozptyl a tvoří kompaktní, prakticky využitelné zóny na hřišti. |
| **Modelování úspěšnosti** | Binární logistická regrese | OLS Lineární regrese | Pravděpodobnost musí ležet v intervalu $[0, 1]$; OLS generuje nesmyslné predikce $<0$ či $>1$ a porušuje normalitu reziduí i homoskedasticitu. |

---

## 5. Záludné otázky zkušební komise a neprůstřelné odpovědi

Tento oddíl obsahuje přesné formulace odpovědí na nejčastější a nejagresivnější otázky zkoušejících u státnic / obhajob z předmětu VMM.

#### Otázka 1: "Ve vzorku máte $n = 735$ střel. Proč jste vyřadili 263 střel s chybějícími souřadnicemi? Nemohli jste je nahradit průměrem nebo k-NN imputací?"
> **Neprůstřelná odpověď:**  
> *"Imputace prostorových souřadnic průměrem či mediánem by byla v kontextu vícerozměrné prostorové analýzy hrubou metodologickou chybou. Pokud bychom nahradili 263 chybějících bodů průměrem (což by vyšlo někam na hranici velkého vápna), vytvořili bychom v datech umělý masivní bod s nulovým rozptylem. Tento artefakt by fatálně zdeformoval 2D odhady hustoty (KDE), uměle snížil determinant kovarianční matice v Boxově M testu a v hierarchickém shlukování by vytvořil falešný shluk. Metoda k-NN imputace rovněž nebyla možná, protože zbývající sloupce (minuta, typ střely) nemají kauzální prostorovou vazbu k souřadnicím. Vyřazení těchto střel zachovalo ryzost geometrického rozdělení bez vnášení syntetických zkreslení."*

#### Otázka 2: "Shapiro-Wilkův test vám zamítl normalitu na hladině $p < 0{,}001$. Proč jste přesto prováděli PCA a parametrickou logistickou regresi? Neplatí zde centrální limitní věta?"
> **Neprůstřelná odpověď:**  
> *"U vzorku $n = 735$ je nutné rozlišovat mezi statistickou a věcnou odchylkou od normality. Shapiro-Wilkův test má při této velikosti výběru extrémní sílu a zamítne $H_0$ i při mikroskopické asymetrii v koncových kvantilech. Q-Q graf ukázal, že u vzdálenosti je střední část rozdělení velmi symetrická. Co se týče Centrální limitní věty (CLT): CLT zajišťuje asymptotickou normalitu výběrových průměrů a odhadů parametrů $\hat{\beta}$ v logistické regresi, nikoliv normalitu samotných pozorovaných dat. PCA navíc striktní normalitu nevyžaduje – je to algebraická dekompozice rozptylu (spektrální rozklad matice). Normalita je vyžadována pouze pro formální statistické testování počtu komponent, což jsme ošetřili Bartlettovým testem sférickosti, který má asymptotické rozdělení $\chi^2$."*

#### Otázka 3: "V MANOVA vám vyšla Wilksova lambda i Pillaiova stopa vysoce významná ($p < 0{,}001$). Proč ve své prezentaci zdůrazňujete právě Pillaiovu stopu?"
> **Neprůstřelná odpověď:**  
> *"Zdůraznění Pillaiovy stopy vychází přímo z doporučení přednášek VMM (VMM-5 a VMM-6). Před spuštěním MANOVA jsme provedli Boxův M test rovnosti kovariančních matic, který zamítl nulovou hypotézu ($\chi^2 = 132{,}38, p < 0{,}001$). V situaci, kdy jsou kovarianční matice heterogenní a velikosti skupin jsou nevyvážené ($286$ vs. $272$ vs. $48$), ztrácí Wilksova lambda svou robustnost a může vést k chybě I. druhu. Podle klasických simulačních studií (např. Olson 1974) je Pillaiova stopa nejrobustnějším multivariátním kritériem vůči porušení homogenity kovariancí. Proto stavíme obhajobu primárně na Pillaiově stopě ($0{,}185, F = 30{,}72, p < 0{,}001$)."*

#### Otázka 4: "V regresi máte poměr šancí pro zakončení hlavou $\text{OR} = 0{,}105$ ($p = 0{,}005$). Jak vysvětlíte, že v jednoduchém chí-kvadrát testu nebyl typ zakončení významný, ale v regresi je hlava výrazně horší než noha?"
> **Neprůstřelná odpověď:**  
> *"Jde o učebnicový příklad Simpsonova paradoxu a efektu zprostředkující proměnné (confounding variable). V jednoduché kontingenční tabulce či chí-kvadrát testu ignorujeme prostorovou polohu. Hráči hlavičkují téměř výhradně z bezprostřední blízkosti branky (průměr $10{,}9\text{ m}$ oproti $20{,}3\text{ m}$ u nohou). Zdánlivě tak hlavičky nepůsobí špatně. Jakmile však v multivariabilním logistickém modelu zafixujeme vzdálenost a úhel (podmíněný pohled), model porovnává střelu nohou a hlavičku ze **stejného místa na hřišti**. A v takovém srovnání je zakončení hlavou dramaticky méně přesné a má $9{,}5\times$ nižší šanci na gól než střela nohou ($\text{OR} = 0{,}105$). Zároveň však férově uvádíme limitaci dat: hlaviček bylo ve vzorku pouze $48$ a padly z nich $2$ góly, tudíž je interval spolehlivosti širší $[0{,}022; 0{,}506]$."*

#### Otázka 5: "Proč jste pro PCA použili korelační matici a ne kovarianční?"
> **Neprůstřelná odpověď:**  
> *"Použití kovarianční matice by bylo fatální chybou, protože vstupní veličiny jsou měřeny v zcela odlišných jednotkách a mají dramaticky rozdílné rozptyly. Vzdálenost se pohybuje v desítkách metrů ($\sigma^2 \approx 47{,}8$), úhel v desítkách stupňů ($\sigma^2 \approx 140{,}1$), zatímco xG je bezrozměrná hodnota v rozmezí $0$ až $1$ ($\sigma^2 \approx 0{,}018$). Pokud bychom provedli PCA na kovarianční matici, první hlavní komponenta by byla z $90\,\%$ tvořena pouze rozptylem úhlu a xG by bylo zcela ignorováno. Analýza na korelační matici odpovídá předchozí standardizaci proměnných na jednotkový rozptyl ($Z$-skóre), což zaručuje rovnocennou váhu všech sledovaných dimenzí (VMM-7)."*

#### Otázka 6: "Proč jste zvolili počet shluků $k = 3$? Silhouette skóre vám pro $k = 2$ vycházelo vyšší!"
> **Neprůstřelná odpověď:**  
> *"Z čistě formálního hlediska má $k = 2$ mírně vyšší Silhouette skóre ($0{,}406$), které data binárně dělí na 'vápno' a 'dálku'. Z hlediska taktické interpretace a struktury Wardova dendrogramu však dělení na 3 shluky přináší zásadní expertní hodnotu: dendrogram vykazuje zřetelný stabilní horizontální řez na výšce spojení $h \approx 25$, který odděluje malé vápno ($<10\text{ m}$), velké vápno ($10$ až $20\text{ m}$) a střelbu z dálky ($>20\text{ m}$). Tato triáda přesně odpovídá oficiálnímu fotbalovému značení (brankové území, pokutové území, prostor před vápnem) a odkrývá markantní skok v gólové konverzi ($36{,}4\,\% \to 6{,}8\,\% \to 4{,}0\,\%$). Rozdělení na 3 shluky je tedy optimálním kompromisem mezi statistickou separabilitou a věcnou interpretovatelností."*

#### Otázka 7: "Jak jste ošetřili riziko přetrénování u logistické regrese vzhledem k počtu gólů?"
> **Neprůstřelná odpověď:**  
> *"Řídili jsme se pravidlem EPV (Events Per Variable). V našem vzorku střel ze hry máme $60$ pozitivních událostí (gólů) a model odhaduje 8 parametrů plus konstantu. Poměr činí cca $6{,}7$ události na prediktor, což je blízko doporučené hranice ($10$ EPV). Abychom vyloučili přetrénování (overfitting), provedli jsme stratifikovanou 5-násobnou křížovou validaci. Křížově validovaná hodnota $\text{AUC} = 0{,}724$ je velmi blízká in-sample trénovací hodnotě ($0{,}764$), což dokazuje, že model netrpí nadměrným přizpůsobením a má vysokou generalizační schopnost."*

---

## 6. Souhrnná tabulka všech 12 ověřených hypotéz projektu

Tato tabulka představuje kompletní přehled verifikovaných hypotéz prezentovaný na závěrečném slidu 15.

| # | Fáze / Doména | Metoda / Test | Nulová hypotéza ($H_0$) | Výběrová testová statistika | Výsledná $p$-hodnota | Statistické rozhodnutí ($\alpha = 0{,}05$) |
| :-: | :--- | :--- | :--- | :--- | :-: | :---: |
| **1** | Normalita 1D | Shapiro-Wilkův test (`dist_m`) | Vzdálenost pochází z normálního rozdělení | $W = 0{,}9833$ | $< 0{,}001$ | **ZAMÍTÁME $H_0$** |
| **2** | Normalita 1D | Shapiro-Wilkův test (`xG`) | Očekávané góly pochází z normálního rozdělení | $W = 0{,}5430$ | $< 0{,}001$ | **ZAMÍTÁME $H_0$** |
| **3** | Normalita MV | Henze-Zirklerův test | Vektor `[dist, angle, xG]` má multinormální rozdělení | $HZ = 68{,}28$ | $< 0{,}001$ | **ZAMÍTÁME $H_0$** |
| **4** | Homoskedasticita | Leveneho test (`dist_m`) | Rozptyly vzdálenosti jsou mezi skupinami shodné | $L = 14{,}860$ | $< 0{,}001$ | **ZAMÍTÁME $H_0$** |
| **5** | Homogenita kovariancí| Boxův M test | Kovarianční matice skupin zakončení jsou shodné | $\chi^2 = 132{,}38$ | $< 0{,}001$ | **ZAMÍTÁME $H_0$** |
| **6** | Korelace | Spearmanův test | Korelace mezi xG a vzdáleností je nulová ($r=0$) | $r_s = -0{,}740$ | $< 0{,}001$ | **ZAMÍTÁME $H_0$** |
| **7** | Parciální závislost | Parciální Spearman | Korelace xG a úhlu při fixované vzdálenosti je nulová | $r_p = +0{,}155$ | $< 0{,}001$ | **ZAMÍTÁME $H_0$** |
| **8** | Rozdíly skupin | Welchova ANOVA (`dist_m`) | Střední vzdálenosti jsou pro typy zakončení shodné | $F = 176{,}87$ | $< 0{,}001$ | **ZAMÍTÁME $H_0$** |
| **9** | Multivariátní rozdíl | Pillaiova stopa (MANOVA) | Vektory `[dist, angle]` jsou mezi skupinami shodné | $\text{Pillai} = 0{,}185$ | $< 0{,}001$ | **ZAMÍTÁME $H_0$** |
| **10** | Sférickost PCA | Bartlettův test | Korelační matice proměnných je jednotková ($\mathbf{R}=\mathbf{I}$) | $\chi^2 = 1370{,}6$ | $< 0{,}001$ | **ZAMÍTÁME $H_0$** |
| **11** | Multikolinearita | Test VIF | Prediktory netrpí škodlivou kolinearitou ($\text{VIF} < 5$) | $\max \text{VIF} = 2{,}64$ | $\text{VIF} < 5$ | **NEZAMÍTÁME $H_0$** |
| **12** | Logistická regrese | LLR test poměru věrohodností | Všechny regresní směrnice modelu jsou nulové ($\beta = 0$) | $\text{LLR }\chi^2 = 69{,}74$ | $< 0{,}001$ | **ZAMÍTÁME $H_0$** |

---

## 7. Praktická doporučení pro trenérskou praxi (Aplikovaná syntéza)

1. **Striktní zákaz ukvapené střelby z dálky ($>20\text{ m}$):**
   * Střelba ze Shluku 3 vykazuje úspěšnost pouhé $4{,}0\,\%$ (na 1 gól je potřeba 25 pokusů). Taktickým cílem tréninku musí být nahrazení ukvapené střely hledáním průnikové přihrávky.
2. **Maximalizace střeleckého zorného úhlu:**
   * Parciální korelace potvrdila, že i při shodné vzdálenosti zvyšuje větší úhel šanci na gól ($r_p = +0{,}155, p < 0{,}001$). Hráči na křídlech by neměli střílet z ostrých úhlů, ale volit zpětnou přihrávku do centrální osy malého a velkého vápna.
3. **Specifický nácvik a adresnost centrů pro zakončení hlavou:**
   * Hlavičky mají při stejné prostorové pozici $9{,}5\times$ nižší šanci na gól než střela nohou ($\text{OR} = 0{,}105$). Centry ze stran proto musí směřovat výhradně do těsné blízkosti branky ($<8\text{ m}$), kde je handicap zakončení hlavou kompenzován bezprostřední blízkostí.
4. **Individuální střelecká disciplína hráčů:**
   * Analýza hráčů odhalila propastné rozdíly: útočníci jako Watkins vybírají pozice s průměrnou vzdáleností $13\text{ m}$ a dosahují konverze $23{,}5\,\%$, zatímco záložníci pálící z dálky plýtvají držením míče s konverzí pod $6\,\%$. Videoanalýza musí vést hráče k trpělivé finální fázi.
