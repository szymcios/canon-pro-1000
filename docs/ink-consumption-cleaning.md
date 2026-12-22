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

### 8e. Manual — przeszukanie wyczerpujące + transkrypcje 12–15 (subagenci T+M, 2026-12-22; `local-data/servicemanual-analysis/fulltext-search/`, `docs/servicemanual/12–15`)
- **Glossary PC/CT/CHOKE DEFINITYWNIE NIE ISTNIEJE** (sweep 471 stron: tokeny pól EEPROM tylko s.419; „glossary"/„abbreviation" = 0 trafień; s.418 = Purpose + 4 kroki). Semantyka liczników rozstrzygalna wyłącznie: diff EEPROM na żywo / firmware NVRAM / IVEC counter.
- **Progi czasowe 720h/96h/3120h NIE występują w manualu PRO-1000** (to rodzina iPF750, niepotwierdzona). Jedyne: Set Time = PC+2 mies. (s.403/428); System cleaning frequency = menu + opcja „Short" (s.34), wartości domyślne ❓.
- **Platen Pump Counter (s.442–443):** licznik = **obroty platen pump roller**; reset TYLKO po wymianie roller unit; próg „6500" nieujawniony; **UI NIE ma odczytu wartości (tylko Set/clear)** → monitorowanie wyłącznie EEPROM dump+diff. Błąd 6500 „life reached" (s.145, 23 bliknięcia).
- **Wetting Liquid Counter (s.440–441):** licznik = ilość zużytego wetting liquid w EEPROM; **% co 10%**; reset 0 po wymianie blade cleaner unit; migracja po main PCB; **>100% → Error 5250** (s.54). Fizyczna definicja płynu BRAK (związek z cyklem blade cleaner). ⚠️ sprzeczność bliknięć: s.8/54 „7×" vs s.144 „8×".
- **Initial Ink Filling (s.426–427):** ~20 min vs 22 min (s.403) = sprzeczność; **8 bliknięć = MC, 16 = tusz**; drenuje istniejący tusz przy próbie na napełnionym układzie; zużycie = identyczne jak on-arrival purging (relacyjnie, brak g/ml); 2 metody.
- **s.454: 250±20 / 150±15 to SMAR, nie tusz** (korekta). MC/buffer room: brak ml/g w całym manualu.
- **Warunki service-mode (s.397):** ink level 00–07 = ≥30%, MC ≤55% (poszlaka skali IL: 08/09 = <30%).
- **s.419 rozstrzygnięcia znakowe (Vision confidence 1.00):** `D=021.6` (nie 0=), `OHSN=00000B2A` (nie 82A), `Matto=00001` *(sic)*, `LF(025 0 6 174)` = 4 tokeny, klucze `PBK/MBK/CO/B`, `EROM CLR=01`, `PC(...I=0000)` = litera I.
- **s.414 kolumna PRO-1000/500 zweryfikowana 100%** (warstwa x=547 + vision 6×); **Head Temp Sensor s.415 Y = błąd druku** (konsensus 3:1 = N); Data Save s.415 = Y tylko 1000/500.
- **Narzędzia bez tokenów:** PyMuPDF `fitz` 1.26.5 + **Swift/Vision OCR on-device (0 tokenów, confidence 1.00)**; 471/471 stron ma warstwę tekstową; komendy reuse w `fulltext-search/report.md` + `tools/ocr.swift`. Nic nie czeka na vision.

### 8f. Firmware — ekstrakcja tabel parametrów (subagent F + dump_maint.py; `local-data/firmware/lz/maintenance-dump.txt`, `maintenance-strings.md §6`)
- **Segmentacja rozwiązana:** dyskryminator M bajt5 `seg_type`; `0xf0` → zlib (5 rekordów, adler OK), pozostałe → STORED surowe. Hipoteza „78DA = segmenty" ODRZUCONA (4909 kandydatów, żaden eof poza f0; non-f0 = surowy firmware/PNG IDAT). `firmware_image.bin` 98 159 568 B, sha256 MATCH.
- **NOWE liczniki NVRAM:** `PlatenPumpCnt` (↔s.442), `VWetLiquid` (↔s.440), `CleaningDotcntLow`, `HkTotalAveDotcnt`, `Protect4IllegalCount/RetryFlag`, `Protect5IllegalCount/RetryFlag`, `PliCapCloseTime1–5`, `NChokeCleaningHbB/C`, `LastAgitateTime`, `LastCapOpenTime`, `CapOpenTimeA/B/C`, `SecondTransportFshipmentFlag`.
- 🔥 **IVEC `servicetype="counter"` @0x805e31 i `"pli"` @0x8068c9** — kandydat odczytu liczników konserwacji przez sieć (GetStatus/GetCapability); weryfikuje agent N (read-only).
- **Remote UI JS:** `special_gett_agitation()` = GETINFO=0 (getter); `special_sett_agitation()` = SETINFO=0 + OnOffSW00/Screen_5680 (SETTER — nie wysyłać).
- **Szablon EEPROM print:** `SYS_CLN_FRQ=#` @0x515499 + `TPAGE(TTL=#####)`; menu testów `PURGE RUN/CAPRUN/Cap Endurance/Wiping Endurance/P GAP RUN/CS Run` @0x4e83cd.
- **Interpretacja wartości float/progów NIEPOTWIERDZONA** (tag 0x3d22, u32 przy nazwach) — progi czasowe/objętości do parsowania z kodu ARM/Thumb; nie podawać liczb bez walidacji.
- **F2 korekta/format (✅ dowody):** rekord NVRAM = `name\0 + pad + u16 id + u16 tag 0x3d22` (stride 28); „u32" to dwa u16 (id + tag). Konstruktor @0x74e25d (id→obj+0x18). **Słownik definiuje pozycje, NIE zawiera wartości progów** (AutoCleaningInterval id=0xb28c, puste extra). Mapa id kompletna (thresholds-report.md §2). **Fałszywe tropy wykluczone:** „720h"/„6500" = tabela lookup rosnąca co 250 (nie progi); tabela silnika = same nazwy. **Wartości liczbowe progów ZABLOKOWANE** (stripped 93 MB Thumb, brak xrefów absolutnych — kod ADR/MOVW+MOVT); next: skan par MOVW/MOVT budujących id → callerzy → CMP/stałe czasowe. Hipoteza `00 00 3f f0`→0x3FF00000 (1.875/double 1.0) bez dowodu z kodu.
- **F3 (✅ dowodowy negatyw): wartości liczbowe progów NIE ekstrahowalne offline statycznie** — 0 immediate id (skan MOVW/MOVT obu parzystości, 26 id), 0 par stałych czasowych; defaulty inicjalizowane runtime przez **RAM vtable** (rdzeń NVRAM read 0x7edaed=vtable+0x40, wrapper 0x83aa0d, remap 0x7d6f11); **mixed alignment** (+1 B w regionach 0x74e/0x8d9/0x515/0x7d6/0x7ed) psuje cross-region xrefy. **Potwierdzone ids EEPROM-print:** SYS_CLN_FRQ = **NVRAM id 0x588** (1 bajt, print @0x515469, default nie w funkcji); TPAGE(TTL)=u16(id 0x604)+u16(id 0x642). Fałszywe tropy wykluczone: 900/3600=mDNS/LLQ retry, 1800/10800=BJNP network setup. **Ścieżki do wartości:** żywy EEPROM/service mode (ids znane) lub RE factory-init z kalibracją alignmentu lub behawioralny E4. `thresholds.json`: BLOCKED, confirmed_threshold_values=[].

### 8g. Service Tool — dostępność (subagent ST; `local-data/servicemanual-analysis/service-tool-availability-report.md`)
- **Definitywnie: dostępny publicznie/darmowo WYŁĄCZNIE jako nieautoryzowane kopie poufnego narzędzia; NIE istnieje wersja legalna/oficjalna/przetestowana publicznie na PRO-1000.** Canon oficjalnie NIE (confidential, serwisy).
- **Darmowo:** v4718 (dokładnie wersja z SM s.414) — GitHub `shpgn/service_tool_canon` (releases v4718/v4906/v5103, hasło „1", publikowane SHA-256 + VT, 9,4k pobrań v4718) + easyFIXS (Google Drive, wrapper). easyFIXS: v4718 free + wsparcie Pro-500/Pro-1000; **od v4904 nowsze płatne**. Natywny v4718 (601 KB, MD5 f7f02a18…) Jotti 0/13 clean (2026-05-03) — najmocniejszy darmowy trop, brak znanego kanału pobrania.
- **Tani:** eBay **v6310 $6** żywa aukcja z „PRO-1000 series" (item 801019216863); „ST 6.500" (12.06.2025); v5610 $7–40 (PeterBJ PK 15660: Pro1000 listed compatible; jedyny udokumentowany teren EEPROM Save = PRO-300+v5610, PK 15653).
- ⚠️ **Malware = fakt 2026:** repo `datvietcomputer/Canon-service-tool-` (TOOL0006V6310.exe) VT **36/69** Trojan/spyware. Blacklista += datvietcomputer, i-downloadsoftwares.com, newreset.com. **„KelvenBox" = branding printerguidera** (nie easyFIXS).
- **Alternatywy read-only bez service mode: BRAK dla liczników.** `akm12-dev/sav-service-tool` pole `eeprom_save` = „missing" (ramki service-mode PRO nie są publicznie zreverse'owane). `print-lab` (macOS MIT, testowany PRO-1000) + `Pro300_tracker` (SNMP) = monitoring MC/błędów/cyklów, nie PC/CT/CHOKE.
- **Rekomendacja:** (1) technik LFP/ASO z oryginałem (jedyna pewna; zlecić tylko EEPROM Save+Dump; kontekst: naprawa headu ASO 893 €, sam odczyt ułamek). (2) DIY eBay v6310/v5610 ~$6 (żądać hashy, VM bez net, 1 wersja=1 sesja, EEPROM Save pierwszy klik, abort po 002/005/006; sesja PRO-1000 byłaby publicznie pierwszą → ryzyko akceptowalne, nie zerowe). (3) DIY gratis v4718 shpgn (NIE v5103 — przypadek trwałej blokady Pro-10s; wrapper 22 MB nieznane pochodzenie, FW 3.010 ❓). Tani krok przed zakupem: sondaż SNMP/IVEC na własnej drukarce (agent N).

### 8h. Skumulowane zużycie z sieci — IVEC counter + joblog (subagent N; `local-data/network-deep/`)
- 🔥 **NOWE dane bilansu BEZ service mode:** IVEC `GetStatus servicetype="counter"` (BJNP TCP 8611 po UDP Session_Start, **bez auth**) zwraca `ink_accumulated_info` per 12 kanałów: **PM 68, R 69, C 70, PGY 68, MBK 75, PBK 70, B 70, CO 72, GY 70, Y 71, M 68, PC 67**; `total_sheets_a4`=**70**; `medium_accumulated_info` area_square **21814/14329/8388** (3 media). Semantyka = **HIPOTEZA** (ml zużyte od instalacji/resetu kasety / ekwiwalent A4 / m²×10000); spójna z poziomami 10–20% i 47 zadaniami; walidacja przez naturalny diff (przed/po wymianie kasety lub użytecznym wydruku). **NIE zastępuje liczników czyszczeń**, ale może ograniczyć zakres EEPROM do samych PC/CT/CHOKE.
- **Joblog schema — jednostki AUTORYTATYWNE z drukarki** (GetCapability joblog format=PrintJobLog, 26 pól): `job_used_ink_{PM,R,C,PGY,MBK,PBK,B,CO,GY,Y,M,PC}` unit=**ml factor=1000**; `job_used_area` unit=**m2 factor=10000**; `job_data_size_width/height` unit=**mm factor=100**; `job_impressions_completed`; max 10000 rekordów; auth_type=type1 (ogłaszany, **niewymuszany**). GetStatus(joblog) range **1:47 bez TestAuthentication**.
- **Eksport pełnej historii:** RUI `joblog_all.open` → POST `joblog.open` (SBID, bez hasła) → **47/47 wierszy**, 1 żądanie (77 KB HTML). Najtaniej niż stronicowanie E1.4 / PIPS.
- **Liczniki czyszczenia** (PC/CT/CHOKE/PlatenPumpCnt/CleaningDotcnt/Protect4/5/LastClnTime/AutoCleaningInterval) potwierdzone **NIEDOSTĘPNE sieciowo** (IPP/RUI/SNMP/IVEC counter/pli) → tylko EEPROM/service mode (tor M).
- **SNMP UDP 161 otwarty** (korekta E1.3): OID `1.3.6.1.4.1.1602.1.5.1.6.*` = cache IVEC XML (poziomy 12 tuszy PFI-1000, MC-20=80, błędy 1500 InkLow/3250 MCAlmostFull, 35 mediów) bez auth; `prtMarkerLifeCount/PowerOnCount=0` (atrapy); supplies level=−2 (unknown). Cache = lustro ostatniego GetStatus, nie live.
- **Bezpieczeństwo:** `g_password_enable=0` (hasło admina nieustawione) + SNMP otwarty + BJNP bez auth = dane wewnętrzne czytelne dla całego LAN. Rekomendacja: hasło admina / ACL SNMP po badaniach (decyzja właściciela, zmiana konfiguracji).

### 8i. Nowe dane społecznościowe + chip MC-20 + Service Tool wersje (C3; `service-tool-inspection-research.md`)
- **argyllcms II-2023 (Panagiotis Markolefas, PRO-1000, FW 3.010):** 4,5 roku ≈ **3200 ml / 5,5 MC-20** ⇒ ~**50/50 druk:konserwacja**; duży cykl co **5–8 mies.** (20–40 min); **MC-20 300–350 ml** (vs wcześniejsze ~250 ml — rozrzut szacunków).
- **Luminous 117644** (tabela waste-vs-pauza): 6h→0,9 g, ≥3d→3,17 g; rekord 90 ml; parowanie MC ~32 g/5 mies. Uwiarygadnia DivinePictures / plan §10.5.
- **Chip MC-20 (CopyTechNet/fineartprinter):** odczyty I2C 2 KB; **WE-pin zewastrowany = zapis zablokowany sprzętowo**; poziom MC liczony **firmware'owo per ID chipa** (nie surowy zapis). Implikacja: błąd 1722 „MC użyta w innej drukarce" = tracking chip ID; ważenie MC przy naturalnej wymianie pozostaje metodą fizyczną (E4.1).
- **Service Tool wersje (Canon tabela):** v4718 Pro tab; **v4720 usunął Dump Save**; **v4906 dodał funkcje PRO-1000/500** (najlepszy darmowy, natywny 619 KB, hash `ff3314ed`); wsparcie modelowe, nie FW. „v6310"=v5302+DRM (malware repaki — unikać). Publiczny RE: `canon-megatank-reset` (skrypty Ghidra). **DIY EEPROM read niedostępne publicznie**; strategia = nagranie magistrali USB podczas jednej sesji read-only → trwały odczyt.
- **Publiczny dump EEPROM PRO-1000 nie istnieje** — liczniki czyszczenia tylko z żywego urządzenia (service mode).

### 8j. Korekta semantyki EEPROM + Service Tool zweryfikowany + printtally (S2/D1)
- 🔥 **Legenda EEPROM PIXMA (Google Doc via schematic-expert): PC = licznik purgingów (podliczniki M/R/T/D/C), CT = wymiany zbiorników, CH = heady.** → **KOREKTA hipotezy PRO-1000: CT to raczej wymiany tanków, NIE liczniki czyszczeń; licznik czyszczeń kandydat PC (T=timer?).** Dla PRO-1000 HIPOTEZA — walidacja diffem EEPROM. (Wcześniej zakładano CT=per-ink cleaning counters.)
- **Service Tool natywny v4718 zweryfikowany** (MD5 `f7f02a18`, Jotti 0/13 clean, Canon Inc., 615 936 B; wyekstrahowany z wrappera shpgn SHA-256 `cd487e10`). Ma funkcje PRO-1000 (CEEPROMDumpSave/HeadDumpSave/InfoDlg). v4906 = chińska nakładka SIPToolsLite (+CPSHeadInfoSave). **Transport USB = usbscan.sys** (`\\.\Usbscan%d`); VID/PID w `.rdata`. „KelvenBox" = repaki PIXMA AdjProgKelven.
- **printtally (discorev):** odwrócony IVEC przez HTTPS dla imagePROGRAF (PRO-1100) — czytanie historii/zużycia LAN; materiał do sond przed zakupem toola.
- **PK 17594 (PRO-10S):** eksport EEPROM Save (wzór pól PRO); reguła blokady: zbyt stary tool na nowszym modelu = trwała blokada; combo [Stop] puść przed [ON].
- **MC-20 chip dumps (Copytechnet 160810):** I2C 2 KB, 3 stany, offsety 0x18/0x23 (jedyne publiczne „dane pamięci" PRO-1000).
- **Ramki USB service-mode PRO-1000 + pełny dump EEPROM: niepublikowane** (negatyw rzetelny, 4 metody).

### 8k. Protokół Service Tool USB — RE statyczny (D2; `protocol-re-report.md`)
- **Transport:** usbscan.sys, GUID `{28D78FAD-5A12-11D1-AE5B-0000F803A8C2}`, ramka 3-B `[cmd][arg_hi][arg_lo]`, vendor EP0 0xC0/0x40 (IOCTL 0x80002024); identyfikacja modelu IEEE-1284 MDL (brak VID/PID w toolu).
- **Dispatcher SrvModeCmd 0x40A040:** Dump Save id1123 descr `[00 02 01 3A]`; EEPROM Save handler 0x40BA30 (.txt).
- 🔒 **Bariera EncComm (szyfrowana baza komend + komunikacja, codec własny) — wire-ramki EEPROM Save nieodtworzone; DIY read-only zablokowane.**
- **v4718-native:** PRO-1000/500/10/1 w tabeli; brak bramkowania FW (model-based); zero importów sieciowych (czysty). v4906/v5103 chińska nakładka.
- **Mapa read/write:** EEPROM Save/Dump/Head Dump/Color Calib/Media = read; Ink Filling/Set Time/User Cleaning OFF/Reset/Set-y/Alignment/**Write S/N**/PRINT = write/ryzykowne.
- **Ścieżka do żywych liczników:** nagranie USBPcap/usbmon podczas jednej sesji read-only z native v4718 (VM offline) → trwały odczyt; **decyzja właściciela** (ryzyko blokada SD na FW 3.010).

## Źródła
- Oficjalny serwis iPF750 Rev.2 (2017) + iPF785/780 SG — `local-data/service-guides/` (downloads.canon.com, HTTP 200).
- [Canon bg-045 System Cleaning](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/BG/bg-045.html) · [bg-037 ink/cleaning](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/BG/bg-037.html)
- [DivinePictures badanie zużycia](https://divinepictures.eu/2020/10/06/canon-imageprograf-pro-1000-maintenance-ink-wastage/)
- [DPReview cleaning ink use](https://www.dpreview.com/forums/threads/some-pro-1000-1100-cleaning-ink-use-info-fyi.4789971) · [Luminous 123022](https://forum.luminous-landscape.com/index.php?topic=123022.0)
- Sterownik PRO-1000 offline: `local-data/utility-analysis/report.md`, `local-data/accounting-analysis/report.md`.
