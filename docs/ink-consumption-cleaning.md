# Zużycie tuszu w procesach czyszczenia — wiedza zebrana (baza robocza)

Data: 2026-12-22<br>
Status: **ZNALEZISKO — niezweryfikowane na naszym egzemplarzu PRO-1000 (firmware 3.010).** Do czasu weryfikacji na sprzęcie bazujemy na tym dokumencie. Wartości z oficjalnego serwisu **iPF750 (rodzina imagePROGRAF)** są przenaszalnymi hipotezami, NIE danymi serwisowymi PRO-1000; pomiary społecznościowe to obserwacje użytkowników, nie Canon. Nie traktować jako reguł produkcyjnych przed walidacją.
Dokumenty powiązane: [plan badań nad czyszczeniami](plan-cleaning-research.md) · [E2 firmware](e2-firmware-analysis.md) · [inwentaryzacja E1](inventory-e1.md) · raporty lokalne: `local-data/service-guides/report.md`, `local-data/utility-analysis/report.md`, `local-data/accounting-analysis/report.md`.

## 1. Typy czyszczeń i masy tuszu (iPF750 SM, tab. 2-24/2-25, PDF s.90–91; pozycyjnie zweryfikowane, rodzina imagePROGRAF)

| Typ | Nazwa/rola (menu service mode) | Masa tuszu |
|---|---|---|
| CLN1 | Normal cleaning (Head Cleaning A) | **1 g** |
| CLN2 | Ink level adjustment (regulacja ssaniem + normal) | brak osobnej masy |
| CLN3 | Initial filling (napełnienie rurek przy instalacji) | **50 g** |
| CLN4 | Ink drainage for head replacement (CLN-M-4, Replace P.head) | **20 g** (+ niepewne „+") |
| CLN5 | Ink drainage for secondary transport (CLN-M-5, Move Printer) | **10 g** |
| CLN6 | Strong (Head Cleaning B) | **5 g** |
| CLN7 | Aging (idle ejection po wymianie heada) | brak wiersza masy |
| CLN8 | Automatic cleaning 8 (flashing) — tylko PRINT INF, poza tab. | — |
| CLN10 | Ink filling after secondary transport (Move Printer) | **60 g** |
| CLN11 | Ink filling after head replacement | **10 g** |
| CLN15 | Dot count suction (przy prescribed dots) | brak (doty niejawne) |
| CLN16 | Precipitated ink agitation (zawór, bez ssania) | **0 g** |
| CLN17 | Weak | brak wiersza masy |
| wiping+idle | — | **0,013 g** |
| idle MBK | — | 0,5 g (X2) |

Uwaga: **CLN8/9/12/13/14 nie istnieją w tabeli** (numeracja przeskakuje); CLN8 „flashing" tylko w PRINT INF. Masy CLN2/7/15/17 niepodane. **Replace Printhead = CLN4 (20 g) + CLN11 (10 g) = 30 g** (zweryfikowane pozycyjnie s.91: token „+" y311 x470 łączy CLN4 i CLN11; CLN11 ma własną masę 10 g, y504). 1 g ≈ 1 ml (gęstość ~1,0–1,1 g/ml; kalibracja wymagana). Szczegóły: `local-data/service-guides/deep-extraction.md`, `masses-verify.md`.

## 2. Timingi / wyzwalacze (iPF750 SM, tab. 2-25, PDF s.91; zweryfikowane współrzędnymi)
- **Standby:** ≥720 h (kolor) / ≥3120–9360 h (czerń) od CLN2/3/6/10 → CLN6 (5 g); ≥96 h od CLN16 → CLN16 (0); ≥1 h capped + specified dots/chip po wiping → Wiping+Idle (0,013 g).
- **Power-on:** initial install → CLN3 (50 g); both heads+inks → warunki standby; abort uncapped **z CR error** ≤72 h → CLN1 (1 g), >72 h → CLN6 (5 g); abort uncapped **bez CR error** → CLN11 (10 g); no heads → CLN10 (60 g).
- **Power off:** specified dots/chip po wiping → Wiping+Idle (0,013 g).
- **Przed drukiem:** <168 h capped → Idle (0,013 g); po błędzie → CLN1 (1 g).
- **Po druku:** specified dots/chip od CLN2/3/6/1 → CLN6 (5 g); 3 min po cappowaniu → Wiping+Idle; 0,5–3 h uncapped od CLN1/2/3/6/10 → Idle MBK 0,5 g (X2).
- **Menu:** Head Cleaning A→CLN1 (1 g); B→CLN6 (5 g); Replace Printhead→CLN4+CLN11 (20 g+10 g); Move Printer→CLN5 (10 g), power-on po wtórnej instalacji→CLN10 (60 g).
- **„Prescribed number of dots/chip" NIEujawnione w SM** — oznaczyć jako niejawne.
- MC-20: waste liczony dotami — ostrzeżenie ~80%, blokada ~100%.

## 3. Mapowanie na PRO-1000 — protokół IVEC (potwierdzone offline ze sterownika)
- `Cleaning/type` ∈ {`regular`, `deep`, **`choke`**}; `inkgroup` ∈ {`group1`, `group2`, `group3`}.
- **System Cleaning = `Cleaning type=choke`** (inferencja 3:3 + BJL `SystemCleaning=@CLEANING=4ALL/4K/4CMY`).
- Grupy atramentu (DOWIEDZIONE, `CIJLocalizeCleaningInfo.plist` klucz 462):
  - **group1 = PM, R, C, PGY**
  - **group2 = PBK, MBK, CO, GY**
  - **group3 = B, Y, M, PC**
- Hipoteza mapowania CLN (iPF) ↔ IVEC: regular≈CLN1, deep≈CLN6, choke/system≈CLN3/4/5 — **do weryfikacji**.
- `GetStatus` czyta stan/ustawienia (w tym `auto-ink-maintenance`), ale **NIE liczniki czyszczenia** (brak purge/cleaning count w parserze). Liczniki: service mode/EEPROM (`PURGE CLN-A-*/CLN-M-*`, `INK-USE`) lub firmware.

## 4. Pomiary społecznościowe (PRO-1000/1100; NIE dane Canon)

| Zdarzenie | Zużycie | Wiarygodność |
|---|---|---|
| Initial fill/prime | ~480 ml (~50% zestawu 12×80 ml) | potwierdzone niezależnie (northlight) |
| Pierwszy druk po >24 h | ~3 ml łącznie | wysoka (Keith Cooper, Accounting) |
| Przerwa >6 h | ~2 g purge w MC | średnia (fredmiranda/Luminous) |
| Przerwa 43 h | 4,3 ml | średnia (Luminous, ±10%) |
| Cykl ~co 3 mies. (always-on) | ~50 ml | średnio-wysoka (Keith Cooper) |
| Wyłączenie na ~tydzień → włączenie | 50–60 ml („mother-of-all dumps") | potwierdzone wielogłosowo (DPReview) |
| Ekstremalny dump | 60–92 ml | sporne/outlier |
| Total druk+konserwacja | ~1,85 ml/ft² | średnia |
| Udział konserwacji | „half the ink usage" | sporne/opinia |

Źródła: DPReview 4789971/4779644/4779207/4720923, Luminous 123022, fredmiranda 1954432, northlight-images review, YouTube Keith Cooper `s-kUCUh57wY`.

## 5. Oficjalne stanowisko Canon (bez liczb)
- „System cleaning **consumes a great amount of ink**. Frequent system cleaning can rapidly consume ink" (bg-045).
- Czyszczenie może zużywać wszystkie kolory, również Chroma Optimizer.
- Przy niskim tuszu (kod 1640 w rodzinie PIXMA): drukarka „may consume a certain amount of ink to return to printable status".
- Canon zaleca regularne mieszanie pigmentu (~raz w tygodniu) i pozostawianie standby (canon.fi „how not to waste ink") — standby ogranicza wielkie dumpy po wyłączeniu.
- Accounting Manager: szacunek zużycia ±15%; **wymuszone odprowadzenia przy czyszczeniu NIE są księgowane** w logu zadań.

## 6. Kaseta konserwacyjna MC-20
- Pojemność ~250 ml (~230 g) — 3 zgodne szacunki społecznościowe; Canon nie podaje oficjalnie.
- Numer części 0628C002A*; user-replaceable; PRO-1000 i PRO-1100.
- Poziom raportowany 0–80 (80 = ostrzeżenie o zapełnieniu); waste liczony dotami (iPF: ~80% warn, ~100% block).

## 7. Jak zweryfikować na naszym sprzęcie (plan)
1. **Service mode (tor M):** po zakupie manuala QY8-13EZ-000 → combo PRO-1000 → odczyt COUNTER/PRINT INF (`PURGE CLN-A-*/CLN-M-*`, `INK-USE1/2`, `W-INK`, `CARRIAGE`) — read-only, bez INITIALIZE, właściciel obecny.
2. **Pomiary energii (tor B):** Shelly Plug PM Gen3 (instalacja 2026-12-23) → sygnatury zdarzeń konserwacji; korelacja z historią zadań i przerwami (E4/E5).
3. **Ważenie (E4.1):** MC-20 nowa/przy wymianie; PFI-1000 przy normalnych wymianach; kalibracja gęstości g↔ml.
4. **Firmware (tor F):** dekodowanie DATA000 (codebook per-kolumnowy + ramka [hdr4][body12]; region B known-plaintext + MI) → progi/objętości z tabel firmware.
5. **IVEC GetStatus (tor S, za zgodą):** odczyt `auto-ink-maintenance` i stanu konserwacji (bidi/USB).

Bramka jakości: brak wzrostu defektów dysz/awaryjnych czyszczeń, brak pogorszenia wydruków kontrolnych; nie wymuszać czyszczeń ani długich przerw kosztem głowicy.

## 8. PRO-1000 — ustalenia z manuala serwisowego (lokalnie, DO WERYFIKACJI na sprzęcie)

Źródło: PDF QY8-13EZ-000 lokalnie (`docs/servicemanual/`, gitignore — Canon Confidential, nie publikować). Analiza: `local-data/servicemanual-analysis/` (service-mode-protocol.md, cleaning-extraction-template.md, error-map.md). Synteza faktów; szczegółowa transkrypcja pozostaje lokalnie.

- **Spec masy czyszczenia (s.449): 0.70 ± 0.21 g/Cleaning** — parametr modelowy PRO-1000 (vs iPF750 CLN1=1 g). Pełna tabela mas w ekstrakcji (w toku).
- **Service-mode (s.405):** combo [Stop]+[ON] → 5×[Stop]; **wymaga PC + Service Tool v.4.718** (s.414). Liczniki odczytywalne przez **EEPROM print/Save/Dump Save** (s.419), nie panel COUNTER.
- **Liczniki czyszczeń (kandydaci, EEPROM s.419):** `PC`, `CT` (per 12 tuszów) — semantyka do potwierdzenia (diff dwóch odczytów); `CHOKE1–3` (daty choke/system cleaning), `TPAGE`, `P_ON`.
- **Parametry ink-purge:** s.403–413, 426–427; s.458 = czyszczenie fizyczne.
- ⚠️ **Nie wykonywać:** Ink Filling (drenuje układ), Clear Platen Pump, Set Time, INITIALIZE/Set/Reset/Clear — w sesji wyłącznie read-only (EEPROM Save/Dump).
- **Kody błędów konserwacji:** 1340 choke valve ↔ SystemCleaning=choke; B507 ink filling ↔ CLN3/10/11; 5250 no wetting liquid ↔ wiper; 5C14/1491 non-ejection ↔ nozzle check; 6500 platen pump life; 1720/1721/1722 MC ↔ W-INK (~80% warn/~100% block).
- Status: **hipotezy modelowe do weryfikacji** odczytem EEPROM (service mode, za zgodą, read-only) + pomiarami E4/E5. Nie przenosić 1:1 z iPF.

### 8a. Parametry PRO-1000 zweryfikowane z manuala (subagent ekstrakcja; `local-data/servicemanual-analysis/cleaning-parameters.md`)
- **Masa regular Cleaning (s.449): 0.70 ± 0.21 g** (PRO-1000/PRO-500, pomiar tool-head); PASS = średnia z 5 cykli ≥ 0.49 g (0.91 tylko referencja). **Deep/system/initial-fill/power-on: BRAK mas w manualu** (null).
- **Czasy (s.403/404/426):** user-mode cleaning 4 min, deep 5 min; service-mode initial ink filling 22 min (s.426 ~20 min ❓); ink system check 1.5; LF corr 2.5; alignments 3.5/4/4.
- ⚠️ **EEPROM/Nozzle-Check print poprzedza auto-cleaning** (flaga poz.5, s.411) → w sesji read-only używać **EEPROM Save (.txt, zero tuszu)**, nie EEPROM print.
- **Brak drainowania heada przy wymianie w service-mode** (inaczej niż iPF CLN4/CLN11); **buffer room** unikalny dla PRO (s.449).
- **Menu „System cleaning frequency → Short"** (s.34, wysokość ≥2000 m); **5250 = wetting counter >100%** (s.54); head-replacement gate: ink ≥30%/level 00–07 + **MC ≤55%** (s.397); 2500 → „Cleaning 2× lub Deep" (s.136).
- **EEPROM (s.419):** brak glossary w manualu; `PC(N,R,S,H,T,C,I,LT)`, `CT(12 tuszów)`, `CHOKE1–3` (daty), `CH=`/`H-VH=` osobne pola (nie TPAGE), MM, INK_OFF, EROM CLR; semantyka ❓ → diff-plan 5-krokowy (regular→deep→system→kontrola negatywna, EEPROM Save).
- **vs iPF750:** regular ~30% niżej (0.70 vs 1 g); PRO = flagi + menu frequency, iPF = tabela timingów + 11 CLN z gramami; liczniki tylko EEPROM print (brak panelu COUNTER); Set Time = PC+2 mies.
- **Do vision:** 11 PNG (priorytet 449/419/415/458); 9 niepewności (semantyka pól, brak mas deep/system, 22/20 min, sprzeczność 415 Head Temp Sensor, CLN↔IVEC hipoteza).

### 8b. Vision OCR — rozstrzygnięcia (subagent vision; `local-data/servicemanual-analysis/vision-report.md`)
- **s.449 tabela JEDNOWIERSZOWA potwierdzona:** jedyna kolumna PRO-1000/PRO-500, jedyny wiersz „Average amount of ink purged (g) = 0.70 ± 0.21"; PASS = średnia ≥ 0.49 g (dolna granica), 0.91 g referencyjnie. Brak wierszy deep/system/initial/power-on.
- **s.419 EEPROM sample (transkrypcja):** `PC(N=0003 R=0000 S=0001 H=0002 T=0 C=0 I=0 LT=0)`; `CT` 12 kluczy=000 (PBK/MBK/CO/B…); `CHOKE1–3=2015/06/11` (daty); `CH=00001`, `H-VH=0000` (osobne pola); `MM(NZ=002 MN=001 MR=0 MS=0)`; `TPAGE(TTL=00009)`; `LF(025 0 6 174)`; `INK_OFF(00×12)`; `EROM CLR=01`; `IL(PM=09 R=07 C=07 PGY=09 PBK=09 MBK=08 CO=09 GY=09 B=08 Y=09 M=09 PC=09)` (poziomy tuszu); `ER(ER0=1250 ER1=1270 ER2=1250 ER3=1000 ER4=1720)` = historia błędów; `OHSN/NHSN` serial head; `P_ON(S=00001)`; `A_REG=1 M_REG=0`; „D=021.6/W=000.0" (glif D/0 niepewny).
- **s.462 Area 4 = druga próbka EEPROM** (FW V0.600: TPAGE TTL=00005, CHOKE=2015/06/17, PC(N=0001 S=0003 H=0001)) — poszerza diff-plan.
- **Head Temp Sensor PRO-1000 = N** (s.410 N + s.412 „Not used in PRO-1000/500" vs s.415 Y = błąd macierzy; konsensus 3:1).
- **s.458 „Timing slit strip film" = osobny wiersz** („Where to clean"); czasy czyszczenia 3/5/2/2/1 min potwierdzone.
- Nadal nieczytelne: glif D/0 (419), ER1 1270/127D, OHSN B/8, pojedyncze komórki macierzy 414/415 (~5 px), liczba powtórzeń dźwigni 455–457.

### 8c. Transkrypcje manuala (właściciel, `docs/servicemanual/`) — wnioski
- **s.458 „Cleaning" = czyszczenie FIZYCZNE wacikiem** (platen protrusions 3 min, platen valve 5 min, paper feed roller 2 min, exterior 2 min, timing slit strip film 1 min) — **NIE ink-purge głowicy**. Pomiar ink-purge = s.449 (0.70 g).
- **User-mode (s.404):** nozzle check 1 min, cleaning 4 min, deep 5 min („consumes more ink than regular"), auto alignment 12 min, manual 4 min, color calibration 6 min, paper feed roller cleaning 4 min („rollers wear out"), bottom plate cleaning 1 min.
- **Hardware (s.184/257):** Purge Unit = head management sensor, blade cleaner, purge unit, buffer case, mist fan; 6 ink tubes + left waste tube. Ink Supply = **choke motor** (zawór system-cleaningu), **mixing motor** (agitacja), choke valve release SW, choke/mixing cam sensors, ink absorber, MC relay PCB/door switch. → fizyczny mechanizm czyszczenia/agitacji zidentyfikowany.
- **Head replacement service-mode (s.397):** gate ink level 00–07 (≥30%) + MC ≤55%; carriage moves instantly **WITHOUT ink draining** (ink not drained — leakage caution).
- **Adjustment/Settings (s.403):** initial ink filling 22 min, ink system check 1.5, LF corr 2.5, auto alignment 3.5, dynamic 4, multi-sensor 4; time setting = PC+2 mies.; wetting liquid counter setting; platen pump counter resetting.
- **Kluczowe strony DO TRANSKRYPCJI (z TOC s.401):** Service Tool Functions **Auto s.406 / Pro s.409 / Supported by model s.414**; **EEPROM Information s.418** (glossary PC/CT?); Initial Ink Filling s.426; EEPROM Saving s.429 / Head EEPROM Dump s.431 / EEPROM Dump Saving s.437; **Wetting Liquid Counter s.440**; **Platen Pump Counter s.442**; Measurement Ink Purged s.449 (mam); What to Do after PH Replacement s.450.

### 8d. Słownik parametrów konserwacji z FIRMWARE (subagent LZ; `local-data/firmware/lz/maintenance-strings.md`)
- **Pełny firmware złożony (98 MB).** Słownik NVRAM @0x008db000 — nazwy parametrów konserwacji producenta: `AutoCleaningInterval`, `LastClnTimeA/B/C`, `LastChokeClnTimeHbA/B/C`, `LastAgitateTime`, `CapOpenTimeA/B/C`, `CapCloseTime1–5`, `ChokeCleaningHbA/B/C`, `CleaningTypeA/B/C`, `ServiceAutoCleaningOffFlag`, `WearingTankAgitateFlag`, `InkConsumpNg/Mg`, `PvCntA/B`, `HardOnTime`, `WastInkClearFlag`.
- **12 kanałów:** DotCountKAdj{Pm,R,C,Pgy,Mbk,Pbk,B,Co,Gy,Y,M,Pc}.
- **Silnik pompy/ssania @0x02a11e00:** suction_N_ka_*, move_pump_spd_*, move_wipe_spd_*, tear_off_cap_nmv_*, RemoveInkHeadChangeSuction_N_ex*, DetectTimes/Limit{CA…LA}, ChokeSuction_HB_A.
- **IVEC typy:** regular.deep/agitation/choke/flashing/RollerCleaning/nozzle_check.
- Żywe wartości liczników w EEPROM; firmware = słownik + domyślne. **Progi czasowe/objętości do ekstrakcji z kodu** (następny krok). Korelacja z EEPROM sample (manual s.419: PC/CT/CHOKE).

## Źródła
- Oficjalny serwis iPF750 Rev.2 (2017) + iPF785/780 SG — `local-data/service-guides/` (downloads.canon.com, HTTP 200).
- [Canon bg-045 System Cleaning](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/BG/bg-045.html) · [bg-037 ink/cleaning](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/BG/bg-037.html)
- [DivinePictures badanie zużycia](https://divinepictures.eu/2020/10/06/canon-imageprograf-pro-1000-maintenance-ink-wastage/)
- [DPReview cleaning ink use](https://www.dpreview.com/forums/threads/some-pro-1000-1100-cleaning-ink-use-info-fyi.4789971) · [Luminous 123022](https://forum.luminous-landscape.com/index.php?topic=123022.0)
- Sterownik PRO-1000 offline: `local-data/utility-analysis/report.md`, `local-data/accounting-analysis/report.md`.
