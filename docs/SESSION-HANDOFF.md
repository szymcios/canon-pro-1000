# SESSION HANDOFF — Canon PRO-1000 Print Guardian (2026-12-22)

> Dokument przekazania dla NOWEJ SESJI. Stan na koniec sesji 2026-12-22. Wszystko śledzone wypchnięte na `origin/main` (github.com/szymcios/canon-pro-1000). Artefakty poufne/robocze w `local-data/` i `docs/servicemanual/` (gitignore — NIE w Gicie).

> **WZNOWIENIE (2026-12-22, wieczór):** sesja wznowiona; uruchomiono 2 subagentów równolegle (hierarchia modeli właściciela: Flash domyślnie / qwen3.8-max trudne / qwen4-max bardzo trudne):
> - **Tor F** (`ses_d61216a85ffeGlj1Kg2uQpl4n9`, qwen4-max): segmentacja zlib → pełny firmware_image.bin → tabele/stringi konserwacji. Trop: `78 da` = poprawny nagłówek zlib (FLEVEL=3), 544 „fałszywe" trafienia poprzednika mogą być prawdziwymi segmentami. Wyniki: `local-data/firmware/lz/` (decode_segments3.py, maintenance-strings.md, report.md).
> - **Tor M** (`ses_d61216a84ffelBx3dAUtWJ8AG3`, qwen3.8-max): transkrypcje s.418 (glossary EEPROM PC/CT), s.426 (Initial Ink Filling), s.440 (Wetting Liquid Counter), s.442 (Platen Pump Counter), s.414–415 hi-res. Wyniki: `docs/servicemanual/09–13*.md` + `local-data/servicemanual-analysis/cleaning-parameters.md`.
> - Korekta listy pending: **s.405–413 (Auto/Pro tab) JUŻ transkrybowane** w plikach 07/08. Poprzedni subagent LZ zakończył częściowo (firmware_image.bin 4,4 MB; brak decode_segments3.py/maintenance-strings.md).
> - **Decyzja właściciela (cd.):** zamiast wybór technik/eBay — najpierw dokładny research dostępności Service Tool. Subagent **ST** (`ses_d611d1acdffeFdvaGhH6DmCh96`, qwen3.8-flash, web read-only): czy Service Tool v4.718/v5610 lub równoważny jest publicznie/darmowo dostępny; weryfikacja tropów GitHub shpgn/easyFIXS KelvenBox/eBay + alternatywy read-only EEPROM. Wynik: `local-data/servicemanual-analysis/service-tool-availability-report.md`.
> - Subagent **T** (`ses_d611d1accffeh4S3pZk3G9OfEM`, qwen3.8-flash, local): inwentaryzacja narzędzi bez tokenów (pdftotext/pdfgrep/tesseract/PDFKit JXA/**macOS Vision OCR on-device**) → jeśli są: pełnotekstowe przeszukanie manuala (PC/CT glossary, wetting s.440, platen pump s.442, initial fill s.426, progi). Wynik: `local-data/servicemanual-analysis/fulltext-search/` (nie koliduje z M).
> - Subagent **N** (`ses_d6118cac9ffeIWfFcP7J5265pw`, qwen4-max, sieć READ-ONLY): bardzo głęboki rekonesans interfejsu sieciowego — mapa wszystkich odczytowych dróg do danych wewnętrznych (Remote UI gettery, IPP vendor, BJNP/PIPS, IVEC GetStatus, mDNS, porty). Ma prawo delegować ≤2 własnych subagentów (Flash/3.8-max). Granice twarde: bez exploitów/fuzzingu/brute-force/auth bez poświadczeń właściciela, bez zmian konfiguracji/zadań druku/czyszczeń; kanały auth = kandydaci do decyzji. Wynik: `local-data/network-deep/` (report.md, data-map.md, candidates-pending.md, probes/). Zgoda właściciela na głęboki rekonesans read-only udzielona w tej sesji.

## 0. Cel i granice (trwałe)
- **Cel:** zmniejszyć zużycie tuszu LUCIA PRO przy konserwacji, zachowując drożność głowicy PF-10 i jakość; zrozumieć procesy czyszczenia i to, czego producent nie ujawnia.
- **Granice:** dostęp sieciowy do drukarki WYŁĄCZNIE odczytowy; bez flashowania/modyfikacji firmware, bez inicjowania czyszczeń/wydruków, bez SNMP SET/zmian ustawień bez zgody, bez exploitów/obchodzenia zabezpieczeń. Binaria firmware/IP/MAC/serial/nazwy dokumentów/manual Canon — poza repo.
- **Zasada sesji (wygasła z końcem tamtej sesji, do ewentualnego wznowienia):** „informuj przed każdą zmianą na komputerze i wysyłką na zewnątrz". Właściciel może ją wznowić.
- **Standing instructions właściciela:** zapisuj wnioski z badań na bieżąco w plikach + pushuj na GitHub; subagenty domyślnie model Flash (`alibaba-token-plan/qwen3.8-flash`), dla trudnych zadań mocniejszy (`alibaba-token-plan/qwen4-max`); confidential manual zostaje lokalnie.

## 1. Stan torów (plan: `docs/plan-cleaning-research.md`)
| Tor | Stan |
|---|---|
| **F — firmware offline** | **PEŁNY OBRAZ ZŁOŻONY (98 MB)**; codebook złamany, LZ=zlib/deflate; **słownik NVRAM konserwacji ZNALEZIONY** (AutoCleaningInterval/LastClnTime/ChokeCleaning/CapOpenTime/DotCountKAdj 12 kanałów/parametry silnika); next: ekstrakcja wartości progów/objętości z kodu |
| **D — sterownik lokalny** | WYKONANE: IVEC potwierdzony (regular/deep/choke, grupy→kolory, SystemCleaning=choke); kody błędów/mediów; GetStatus bez liczników czyszczenia |
| **S — sieć read-only** | IPP/Remote UI zinwentaryzowane (E1); IVEC GetStatus kandydat (zgoda); BJNP/PIPS = transport Accounting (SNMP niewymagany); brak liczników czyszczenia w utility |
| **M — service mode/manual** | manual QY8-13EZ-000 POBRANY lokalnie; combo s.405 zweryfikowane; EEPROM counters (PC/CT/CHOKE); Service Tool research; **transkrypcje właściciela w docs/servicemanual/** |
| **B — pomiary E4/E5** | framework klasyfikacji gotowy; adapter Shelly+IPP prototyp (56 testów OK); Shelly instalacja 2026-12-23; E4 nieuruchomione |
| **R — research** | WYKONANE: GitHub RE, fora, manual sourcing, Service Tool, firmware versions |

## 2. Kluczowe ustalenia (VERIFIED)
- **Protokół IVEC PRO-1000:** `Cleaning type=regular/deep/choke`, `inkgroup group1=PM/R/C/PGY, group2=PBK/MBK/CO/GY, group3=B/Y/M/PC`; SystemCleaning=choke; filtr Command2CanonIJ2; model 462.
- **Masa regular Cleaning = 0.70 ± 0.21 g** (manual s.449, vision: tabela jednowierszowa, PASS ≥0.49 g). Deep/system/initial: BRAK mas w manualu.
- **Czasy:** user cleaning 4 min, deep 5 min, initial filling 22 min; s.458 „Cleaning" = fizyczne wacikiem (NIE ink-purge).
- **Service-mode combo (s.405):** [Stop]+[ON]→5×Stop; wymaga PC+Service Tool v.4.718 (s.414); liczniki przez EEPROM Save/Dump (NIE panel COUNTER).
- **EEPROM sample (s.419/462):** PC(N,R,S,H,T,C,I,LT), CT(12 tuszów), CHOKE1–3(daty), IL(tusz), ER(błędy), TPAGE; semantyka PC/CT ❓ → diff.
- **Hardware:** choke motor (system cleaning), mixing motor (agitacja), purge unit (pompy/caps/blade), buffer case, ink absorber (manual s.184/257).
- **Firmware:** dekoder printer-side (instruktażowo); codebook 16 tabel; LZ=zlib; segmenty 1 MiB z 7-B deskryptorem; head ARM wektory e59ff018.
- **iPF750 (rodzina, hipotezy):** CLN1=1g/CLN6=5g/CLN3=50g/CLN4=20g/CLN5=10g/CLN10=60g/CLN11=10g/CLN16=0g; timingi 720h/3120–9360h/96h.
- **Społecznościowe:** init ~480 ml, >24h ~3 ml, >6h ~2 g, 43h 4.3 ml, ~3mo ~50 ml, power-off tydzień 50–60 ml, MC-20 ~250 ml.
- **Negatywne:** brak liczników w IPP/RemoteUI/IVEC/utility; USB PID nieekstrahowalny offline; PIXMA XOR-16/LZ-nibble odrzucone; „Ian"=Real3D arcade (pomyłka); brak darmowego pełnego manuala.

## 3. OSTRZEŻENIA bezpieczeństwa
- **Błędna/mieszana wersja Service Tool TRWALE blokuje service mode** (wymiana EEPROM/PCB). 1 wersja=1 sesja, abort po 2 porażkach, VM bez internetu, VirusTotal/hash przed rozruchem, EEPROM Save backup first.
- **EEPROM print poprzedza auto-cleaning** (flaga poz.5) → używać EEPROM Save (.txt, zero tuszu).
- **Upgrade FW 4.000 zmienia auth/Remote UI** (przed 4.000 hasło=serial) → ryzyko dla kolektora; WSTRZYMAĆ upgrade; publiczny max FW=3.010.
- Service Tool: Canon nie dystrybuuje publicznie; opcje technik (najbezpieczniej) / v5610 eBay (udokumentowany EEPROM Save PRO-300) / v4718 community (GitHub shpgn/service_tool_canon hasło „1", easyFIXS KelvenBox). UNIKAć printerguider/wicreset/resetter.net/samehfix/resetmayin (scam/malware).

## 4. Lokalizacje plików
- **Wiedza (pushowane):** `docs/plan-cleaning-research.md` (główny plan, §10.1–10.11 ustalenia), `docs/ink-consumption-cleaning.md` (baza zużycia §1–8c), `docs/inventory-e1.md`, `docs/e2-firmware-analysis.md`, `docs/e3-prototype.md`.
- **Manual (gitignore):** `docs/servicemanual/` — PDF 289 MB + transkrypcje właściciela (00-index, 01-service-mode-head, 02-adjustment, 03-cleaning, 04-user-mode, 05-purge-unit, 06-ink-supply).
- **Analiza manuala (gitignore):** `local-data/servicemanual-analysis/` — cleaning-parameters.md/.json, service-mode-protocol.md, cleaning-extraction-template.md, error-map.md/.json (119 kodów), service-tool-research.md, vision-report.md.
- **Firmware (gitignore):** `local-data/firmware/` — DATA000.bin (290 MB), report-f1f2.md, report-f3.md, scan-pe/, f3-verify/, regionb/ (codebook), decoder/ (szkielet), versions/ (OTA/PID), **lz/** (head_image.bin, decode_full.py, decode_segments2.py, payload_stream.bin 96,6 MB, firmware_image.bin CZĘŚCIOWY 4,4 MB, report.md).
- **iPF (gitignore):** `local-data/service-guides/` — report.md, deep-extraction.md, error-codes.md/.json, masses-verify.md.
- **Utility/Accounting (gitignore):** `local-data/utility-analysis/` (report.md, deep-report.md), `local-data/accounting-analysis/report.md`.
- **E4 (gitignore):** `local-data/e4-classification/` (framework.md, signatures.json), `local-data/e4-adapter/` (adapter.py, 56 testów, fixtures).
- **Skrypty (pushowane):** `scripts/read_printer.py`, `scripts/collector.py`, `firmware/firmware_probe.py`.

## 5. SUBAGENCY — wszystkie zakończone
- **LZ segmentacja ZAKOŃCZONA (qwen4-max):** pełny obraz ZŁOŻONY `local-data/firmware/lz/firmware_image.bin` (98 159 568 B, sha256 e83d962e…); **słownik konserwacji ZNALEZIONY** `lz/maintenance-strings.md` (185 linii: NVRAM AutoCleaningInterval/LastClnTime/ChokeCleaning/CapOpenTime/DotCountKAdj 12 kanałów; parametry silnika suction/pump/wipe; IVEC typy). Segmentacja: 5 seg zlib (4×1 MiB+202272, adler OK) + ~93,76 MB nieskompresowane (kod/PNG/UI); „fałszywe nagłówki"=PNG IDAT. `lz/report.md` finalny.
- **Nowa sesja:** przeczytać maintenance-strings.md; wyekstrahować konkretne wartości progów czasowych/objętości + tabelę dispatch IVEC z kodu (progi 720h/96h nie zlokalizowane jako wartości); skorelować NVRAM z EEPROM sample (PC/CT/CHOKE).
- Pozostałe subagenty zakończone (wyniki w local-data + zintegrowane w planie).

## 6. DECYZJE PENDING (właściciel)
1. **Service Tool:** technik (preferowane, sam EEPROM Save/Dump) vs v5610 eBay (VM/hash) — do odczytu liczników czyszczenia.
2. **Transkrypcja kluczowych stron manuala:** s.405–413 (w tym Auto/Pro tab) ✅ w plikach 07/08; **pozostałe: s.414–415 Supported functions (hi-res) / s.418 EEPROM Information (glossary PC/CT!) / s.426 Initial Ink Filling / s.440 Wetting Liquid Counter / s.442 Platen Pump Counter** — w realizacji przez subagenta M (patrz WZNOWIENIE).
3. **E4 Shelly:** instalacja 2026-12-23; review adaptera (allowlista/kształt zdarzeń) → integracja z collector.py → Faza 0 (bez sterowania przekaźnikiem).
4. **A5 cykliczny polling:** nieuruchomione (decyzja właściciela).
5. **Upgrade FW 4.000:** wstrzymany (ryzyko auth).

## 7. NEXT STEPS (najwyższa wartość)
1. Przejąć wyniki LZ (pełny firmware) → tabele parametrów konserwacji (tor F).
2. Transkrypcja s.409/418/426/440/442 → parametry auto-konserwacji + glossary EEPROM (tor M).
3. Service-mode EEPROM Save diff (PC/CT/CHOKE) za zgodą → realne liczniki (tor M).
4. E4 Shelly baseline → realne zużycie (tor B).
5. Synteza: kiedy/ile tuszu na czyszczenia, progi, optymalizacja (cel projektu).

## 8. Git
- Branch `main`, remote `origin` = github.com/szymcios/canon-pro-1000. Ostatni commit przed handoff: `85deeae`. Wszystkie zmiany śledzone wypchnięte. `local-data/` + `docs/servicemanual/` gitignore.
- Commity sesji: plan+RE findings → ink-consumption basis → F3 verdict → manual sourcing → Service Tool safety → PRO-1000 params → vision OCR → transkrypcje → LZ partial+adapter.
