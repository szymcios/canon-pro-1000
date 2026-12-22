# SESSION HANDOFF — Canon PRO-1000 Print Guardian (2026-12-22, sesja wznowiona wieczór)

> Dokument przekazania dla NOWEJ SESJI. Stan po sesji wznowionej 2026-12-22 (wieczór). Wszystko śledzone wypchnięte na `origin/main` (github.com/szymcios/canon-pro-1000). Artefakty poufne/robocze w `local-data/` i `docs/servicemanual/` (gitignore — NIE w Gicie).

> **SESJA WZNOWIONA — stan subagentów** (hierarchia modeli właściciela: Flash domyślnie / qwen3.8-max trudne / qwen4-max bardzo trudne):
> - **F — firmware** (`ses_d61216a85ffe…`, qwen4-max) ✅ ZAKOŃCZONE: pełny obraz 98 MB (sha256 MATCH), segmentacja rozwiązana (seg_type 0xf0=zlib, reszta STORED; 78DA odrzucone), słownik NVRAM + **IVEC `servicetype="counter"` @0x805e31** + nowe liczniki (PlatenPumpCnt/VWetLiquid/CleaningDotcntLow/Protect4/5). dump_maint.py wykonany → maintenance-dump.txt. Progi float NIEPOTWIERDZONE (do parsowania kodu).
> - **T — narzędzia bez tokenów** (`ses_d611d1accffe…`, flash) ✅ ZAKOŃCZONE: fitz 1.26.5 + Swift/Vision OCR on-device (0 tokenów, conf 1.00); 471/471 stron tekstowych; fulltext-search/ (pages, matrix, supported-functions, tools/ocr.swift, report.md, search-results.md). Glossary PC/CT definitywnie BRAK; progi 720/96h NIE w manualu.
> - **M — transkrypcje** (`ses_d61216a84ffe…`, qwen3.8-max) ✅ ZAKOŃCZONE: docs/servicemanual/12–15 + appendix 09 (EEPROM s.416–419, Initial Fill s.426–427, Wetting s.440–441, Platen Pump s.442–443, s.414 kolumna PRO 100%). cleaning-parameters.md/.json uzupełnione. Nic nie czeka na vision.
> - **ST — Service Tool dostępność** (`ses_d611d1acdffe…`, flash) ✅ ZAKOŃCZONE: tylko nieautoryzowane kopie; v4718 gratis (shpgn/easyFIXS), v6310/v5610 eBay ~$6; malware fakt (datvietcomputer VT36/69); brak read-only alternatywy dla liczników. Raport: service-tool-availability-report.md.
> - **N — głęboki rekonesans sieciowy** (`ses_d6118cac9ffe…`, qwen4-max) ✅ ZAKOŃCZONE: kompletna mapa read-only + testy kontroli dostępu well-formed. 🔥 SNMP UDP 161 otwarty (korekta E1) + cache IVEC XML bez auth; 🔥 IVEC `counter` = **skumulowane zużycie** (12 kanałów + A4=70 + m²), NIE liczniki czyszczenia; **liczniki czyszczenia tylko EEPROM/service mode**; BJNP/PIPS joblog 1:47 bez auth (schema 26 pól, ml×1000/m²×10000); eksport joblog.open 47/47; sesja RUI bez hasła (`g_password_enable=0`). Wynik: local-data/network-deep/ (report.md, data-map.md, candidates-pending.md, probes/). Zero anomalii urządzenia.
> - **Wyjątek właściciela (jawny, 2026-12-22):** N upoważniony do testów kontroli dostępu well-formed (GET endpointów bez logowania, BJNP/PIPS bez auth, IPP vendor, IVEC GetStatus/counter). NADAL ZAKAZANE: exploity/fuzzing/malformed, brute-force/zgadywanie poświadczeń, zmiany konfiguracji/zadań druku/czyszczeń/SETINFO/zapisy EEPROM/firmware. Warunek: bez awarii i bez trwałej zmiany firmware. Auth = kandydaci do decyzji (poświadczenia tylko z ręki właściciela).
> - **CMD-001 (`docs/OWNER-INBOX.md`, ACK w commicie `2836415`):** eksperymentalny zdalny kanał poleceń właściciela. Priorytet po N: **offline ustalenie rzeczywistych warunków/progów auto-konserwacji z kodu firmware** (dowody z kodu, FAKTY vs HIPOTEZY). Subagent **F2** (`ses_d60f7381cffe…`, qwen4-max) ✅ ZAKOŃCZONE: **format NVRAM rozwiązany** (name\0+pad+u16 id+tag 0x3d22, stride 28; konstruktor @0x74e25d), mapa id kompletna (AutoCleaningInterval=0xb28c), fałszywe tropy wykluczone (720h/6500=tabela lookup co 250); **słownik NIE zawiera wartości progów**; wartości liczbowe ZABLOKOWANE (stripped Thumb, brak xrefów absolutnych). Raport: `lz/thresholds-report.md` (zapisany przez rodzica). Subagent **F3** (`ses_d60ea1d34ffe…`, qwen4-max) ✅ ZAKOŃCZONE: **dowodowy wynik negatywny** — wartości progów NIE ekstrahowalne offline statycznie (0 immediate id w skanie MOVW/MOVT obu parzystości; defaulty runtime przez RAM vtable 0x7edaed=vtable+0x40; mixed alignment +1 B psuje xrefy). Potwierdzone ids EEPROM-print: **SYS_CLN_FRQ=NVRAM id 0x588** (1 bajt), TPAGE(TTL)=u16(0x604)+u16(0x642). Fałszywe tropy wykluczone (900/3600=mDNS retry, 1800/10800=BJNP setup). `thresholds.json` BLOCKED, confirmed_threshold_values=[]. **2 strategie offline wyczerpane → decyzja właściciela: ścieżka do wartości (RE factory-init / żywy EEPROM / E4).** OWNER-INBOX.md sprawdzać read-only przy naturalnych checkpointach (bez wymuszania pull/rebase, bez nadpisywania lokalnych zmian); nie edytować wiadomości.

## 0. Cel i granice (trwałe)
- **Cel:** zmniejszyć zużycie tuszu LUCIA PRO przy konserwacji, zachowując drożność głowicy PF-10 i jakość; zrozumieć procesy czyszczenia i to, czego producent nie ujawnia.
- **Granice:** dostęp sieciowy do drukarki WYŁĄCZNIE odczytowy; bez flashowania/modyfikacji firmware, bez inicjowania czyszczeń/wydruków, bez SNMP SET/zmian ustawień bez zgody, bez exploitów/obchodzenia zabezpieczeń (wyjątek: testy kontroli dostępu well-formed dla N, patrz wyżej). Binaria firmware/IP/MAC/serial/nazwy dokumentów/manual Canon — poza repo.
- **Zasada sesji (wygasła z końcem tamtej sesji, do ewentualnego wznowienia):** „informuj przed każdą zmianą na komputerze i wysyłką na zewnątrz". Właściciel może ją wznowić.
- **Standing instructions właściciela:** zapisuj wnioski z badań na bieżąco w plikach + pushuj na GitHub; subagenty domyślnie Flash (`alibaba-token-plan/qwen3.8-flash`), trudne → `qwen3.8-max`, bardzo trudne → `qwen4-max`; confidential manual zostaje lokalnie.

## 1. Stan torów (plan: `docs/plan-cleaning-research.md`)
| Tor | Stan |
|---|---|
| **F — firmware offline** | ✅ **PEŁNY OBRAZ 98 MB**; segmentacja + format NVRAM (u16 id stride 28, konstruktor 0x74e25d) + mapa id + API read (0x7edaed vtable+0x40) rozwiązane; **SYS_CLN_FRQ=id 0x588, TPAGE=u16(0x604)+u16(0x642)**. ⚠️ **Wartości liczbowe progów ZABLOKOWANE offline** (F2+F3 dowodowy negatyw: defaulty runtime RAM vtable, 0 immediate id, mixed alignment). Next: decyzja ścieżki (RE factory-init / żywy EEPROM / E4) |
| **D — sterownik lokalny** | ✅ WYKONANE: IVEC (regular/deep/choke, grupy→kolory, SystemCleaning=choke); kody błędów/mediów; GetStatus bez liczników czyszczenia |
| **S — sieć read-only** | ✅ **N ZAKOŃCZONE:** SNMP UDP 161 otwarty (korekta E1) + OID 1602.1.5.1.6.* cache IVEC bez auth; **IVEC counter = skumulowane zużycie** (12 kanałów, A4=70, m²) bez auth; BJNP/PIPS joblog 1:47 bez auth (26 pól, ml×1000/m²×10000); RUI sesja bez hasła + joblog.open 47/47; **liczniki czyszczenia NIEDOSTĘPNE sieciowo → tylko EEPROM/service mode**; kandydaci WSD/CHMP/Accounting |
| **M — service mode/manual** | ✅ transkrypcje 00–15 + appendix 09; **glossary PC/CT definitywnie BRAK**; combo s.405; EEPROM counters (PC/CT/CHOKE) semantyka ❓→diff; Service Tool dostępność rozstrzygnięta (ST) |
| **B — pomiary E4/E5** | framework + adapter Shelly/IPP (56 testów OK); Shelly instalacja **2026-12-23**; E4 nieuruchomione; MC-20 nowa dostawa 2026-12-23 (zważyć) |
| **R — research** | ✅ WYKONANE: GitHub RE, fora, manual sourcing, Service Tool, firmware versions |

## 2. Kluczowe ustalenia (VERIFIED)
- **Protokół IVEC PRO-1000:** `Cleaning type=regular/deep/choke`, `inkgroup group1=PM/R/C/PGY, group2=PBK/MBK/CO/GY, group3=B/Y/M/PC`; SystemCleaning=choke; filtr Command2CanonIJ2; model 462. **NOWE: `servicetype="counter"` @0x805e31, `"pli"` @0x8068c9** (kandydat odczytu liczników).
- **Dostęp sieciowy bez auth (N ✅, dowody probes/):** SNMP UDP 161 otwarty (public; korekta E1.3); OID 1.3.6.1.4.1.1602.1.5.1.6.* = cache IVEC XML (12 tuszy PFI-1000, MC-20=80, błędy 1500/3250, 35 mediów). **IVEC GetStatus counter = skumulowane zużycie**: ink_accumulated_info PM68/R69/C70/PGY68/MBK75/PBK70/B70/CO72/GY70/Y71/M68/PC67, total_sheets_a4=70, medium area 21814/14329/8388 (semantyka H: ml/A4/m²×10000, diff do walidacji). BJNP/PIPS joblog range 1:47 bez TestAuthentication, schema 26 pól (ml×1000, m²×10000, mm×100). RUI sesja SBID bez hasła (g_password_enable=0); joblog.open 47/47. **Liczniki czyszczenia (PC/CT/CHOKE/PlatenPumpCnt/CleaningDotcnt/Protect4/5) NIEDOSTĘPNE przez żaden kanał sieciowy → EEPROM/service mode.** IPP 106 atrybutów brak liczników; IPPS TLS fail; ut_get_use_record bezużyteczny.
- **Masa regular Cleaning = 0.70 ± 0.21 g** (manual s.449, tabela jednowierszowa, PASS ≥0.49 g). Deep/system/initial: BRAK mas w manualu.
- **Czasy:** user cleaning 4 min, deep 5 min, initial filling ~20 min (s.426) vs 22 (s.403) = sprzeczność; s.458 „Cleaning" = fizyczne wacikiem (NIE ink-purge).
- **Service-mode combo (s.405):** [Stop]+[ON]→5×Stop; wymaga PC+Service Tool v.4.718 (s.414); liczniki przez EEPROM Save/Dump (NIE panel COUNTER).
- **EEPROM sample (s.419):** PC(N,R,S,H,T,C,I,LT), CT(12 tuszów), CHOKE1–3(daty), IL, ER, TPAGE; **glossary NIE istnieje** (sweep 471 s.); rozstrzygnięcia znakowe: D=021.6, OHSN=00000B2A, Matto=00001(sic), LF 4 tokeny, PBK/MBK/CO/B, EROM CLR=01. Semantyka PC/CT ❓ → diff.
- **Platen Pump Counter:** obroty rollera (s.442–443), próg 6500 nieujawniony, **UI bez odczytu wartości (tylko Set/clear)** → EEPROM dump+diff. **Wetting Liquid:** %co 10% (s.441), >100%→5250, reset po blade cleaner, fizyczna definicja brak.
- **Initial Ink Filling:** 8 blinks=MC/16=tank, drenuje napełniony układ, zużycie = on-arrival purging (relacyjnie).
- **Progi 720h/96h/3120h NIE w manualu PRO-1000** (rodzina iPF750, niepotwierdzona). Set Time = PC+2 mies.
- **Hardware:** choke motor (system cleaning), mixing motor (agitacja), purge unit (pompy/caps/blade), buffer case, ink absorber.
- **Firmware:** dekoder printer-side; codebook 16 tabel; LZ=zlib (5 seg) + STORED ~93,76 MB; head ARM wektory e59ff018; NVRAM dictionary @0x008db000 (format name\0+pad+u32+tag 0x3d22); wartości float NIEPOTWIERDZONE.
- **Service Tool:** tylko nieautoryzowane kopie; v4718 gratis (shpgn hasło „1"/easyFIXS), v6310/v5610 eBay ~$6 (PRO-1000 listed); malware fakt datvietcomputer VT36/69; brak read-only alternatywy dla liczników bez service mode.
- **iPF750 (rodzina, hipotezy):** CLN1=1g/CLN6=5g/CLN3=50g/CLN4=20g/CLN5=10g/CLN10=60g/CLN11=10g/CLN16=0g; timingi 720h/3120–9360h/96h.
- **Społecznościowe:** init ~480 ml, >24h ~3 ml, >6h ~2 g, 43h 4.3 ml, ~3mo ~50 ml, power-off tydzień 50–60 ml, MC-20 ~250 ml.
- **Negatywne:** brak liczników w IPP/RemoteUI/IVEC(maintenance)/utility; glossary PC/CT brak; progi czasowe brak w manualu; USB PID nieekstrahowalny offline; PIXMA XOR-16/LZ-nibble odrzucone; „Ian"=Real3D arcade; brak darmowego pełnego manuala; brak legalnego Service Tool.

## 3. OSTRZEŻENIA bezpieczeństwa
- **Błędna/mieszana wersja Service Tool TRWALE blokuje service mode** (wymiana EEPROM/PCB). 1 wersja=1 sesja, abort po 2 porażkach (002/005/006), VM bez internetu, VirusTotal/hash przed rozruchem, EEPROM Save backup first.
- **EEPROM print poprzedza auto-cleaning** (flaga poz.5) → używać EEPROM Save (.txt, zero tuszu).
- **Upgrade FW 4.000 zmienia auth/Remote UI** (przed 4.000 hasło=serial) → ryzyko dla kolektora; WSTRZYMAĆ upgrade; publiczny max FW=3.010.
- **Service Tool (ST 2026-12-22):** Canon nie dystrybuuje publicznie. Darmowo v4718 (shpgn/service_tool_canon hasło „1", SHA-256+VT publikowane; easyFIXS Google Drive wrapper; od v4904 płatne). eBay v6310 $6 (PRO-1000 listed)/v5610 $7–40. ⚠️ **Malware fakt:** datvietcomputer/Canon-service-tool- VT 36/69 Trojan. **UNIKAć:** printerguider/wicreset/resetter.net/samehfix/resetmayin + **datvietcomputer/i-downloadsoftwares.com/newreset.com**. „KelvenBox" = branding printerguidera (nie easyFIXS). NIE brać v5103 z shpgn (przypadek trwałej blokady Pro-10s). Rekomendacja: technik LFP/ASO > eBay v6310/v5610 (VM/hash) > gratis v4718.
- **N (sieć):** tylko well-formed read-only + testy kontroli dostępu; bez exploitów/fuzzingu/brute-force; abort przy anomalii; auth tylko z poświadczeniami właściciela.
- **⚠️ Bezpieczeństwo urządzenia (N interim):** `g_password_enable=0` = hasło admina Remote UI nieustawione; SNMP otwarty + cache IVEC bez auth → dane wewnętrzne dostępne w LAN bez uwierzytelnienia. Rekomendacja dla właściciela: rozważyć ustawienie hasła admina / ograniczenie SNMP (zmiana konfiguracji = wyłączna decyzja właściciela; agent nie zmienia).

## 4. Lokalizacje plików
- **Wiedza (pushowane):** `docs/plan-cleaning-research.md` (§10.1–10.11 + §11 sesja wznowiona), `docs/ink-consumption-cleaning.md` (§1–8g), `docs/inventory-e1.md`, `docs/e2-firmware-analysis.md`, `docs/e3-prototype.md`.
- **Manual (gitignore):** `docs/servicemanual/` — PDF 289 MB + transkrypcje 00–15 + appendix 09 (00-index, 01/04 head replacement, 02 adjustment, 03 cleaning, 05 purge, 06 ink supply, 07/08 service tool Auto/Pro, 09 supported functions, 10 ink purged, 11 after head/PCB, 12 EEPROM, 13 initial fill, 14 wetting, 15 platen pump).
- **Analiza manuala (gitignore):** `local-data/servicemanual-analysis/` — cleaning-parameters.md/.json (+tor_m), service-mode-protocol.md, error-map.md/.json (119 kodów), service-tool-research.md, **service-tool-availability-report.md**, vision-report.md, keyword-sweep2.txt, **fulltext-search/** (pages/ 471, fulltext.txt, matrix-, supported-functions-, ocr-, tools/ocr.swift+ocr, report.md, search-results.md), page-*-hi.png.
- **Firmware (gitignore):** `local-data/firmware/` — DATA000.bin (290 MB), report-f1f2/f3.md, scan-pe/, f3-verify/, regionb/, versions/, **lz/** (firmware_image.bin **98 MB PEŁNY**, decode_segments3.py, dump_maint.py, **maintenance-dump.txt**, maintenance-strings.md §1–6, report.md (a)–(e), head_image.bin, payload_stream.bin 96,6 MB, segment_map*.json).
- **Sieć (gitignore):** `local-data/network-deep/` (N w toku: report.md, data-map.md, candidates-pending.md, probes/).
- **iPF (gitignore):** `local-data/service-guides/` — report.md, deep-extraction.md, error-codes.md/.json, masses-verify.md.
- **Utility/Accounting (gitignore):** `local-data/utility-analysis/` (report.md, deep-report.md), `local-data/accounting-analysis/report.md`.
- **E4 (gitignore):** `local-data/e4-classification/` (framework.md, signatures.json), `local-data/e4-adapter/` (adapter.py, 56 testów, fixtures).
- **Skrypty (pushowane):** `scripts/read_printer.py`, `scripts/collector.py`, `firmware/firmware_probe.py`.

## 5. SUBAGENCY sesji wznowionej
- **F/T/M/ST ✅ zakończone** (wyniki w local-data + zintegrowane w plan §11 / ink §8e–8g / transkrypcje 12–15). F: pełny obraz + IVEC counter + nowe NVRAM; T: narzędzia 0-tokenów + sweep glossary; M: transkrypcje 12–15; ST: Service Tool dostępność.
- **N ✅ zakończone** (qwen4-max, sieć read-only + testy dostępu well-formed, wyjątek właściciela). Wyniki: `local-data/network-deep/` (report.md, data-map.md, candidates-pending.md, probes/, rui-pages/, re-pips/, fw-strings/). Zero anomalii urządzenia.
- Poprzednia sesja: LZ segmentacja zakończona (pełny obraz), pozostałe subagenty zakończone.

## 6. DECYZJE PENDING (właściciel)
1. **Service Tool (ST rozstrzygnął dostępność):** technik LFP/ASO z oryginałem (preferowane, pewne; tylko EEPROM Save/Dump) vs eBay v6310/v5610 ~$6 (VM/hash/1 wersja=1 sesja; PRO-1000 listed, sesja publicznie pierwsza) vs gratis v4718 shpgn (nie v5103; wrapper nieznane pochodzenie, FW 3.010 ❓). Cel: odczyt liczników czyszczenia PC/CT/CHOKE (diff). Tani krok przed zakupem: wyniki N (IVEC counter / SNMP).
2. **Transkrypcje manuala:** ✅ ZAKOŃCZONE (00–15 + appendix 09; glossary definitywnie brak; nic nie czeka na vision). Otwarte ❓ wymagają sprzętu/diffu (PC/CT/CHOKE, W=, IL, 6500/1720, initial fill volume, wetting definition).
3. **E4 Shelly:** instalacja 2026-12-23; review adaptera → integracja z collector.py → Faza 0 (bez przekaźnika). Nowa MC-20 dostawa 2026-12-23 → zważyć bez opakowania.
4. **A5 cykliczny polling:** nieuruchomione (decyzja właściciela).
5. **Upgrade FW 4.000:** wstrzymany (ryzyko auth).
6. **Bezpieczeństwo urządzenia (N):** `g_password_enable=0` (hasło admina nieustawione) + SNMP otwarty + BJNP bez auth = drukarka czytelna dla całego LAN. Rekomendacja: ustawić hasło admina / ACL SNMP po zakończeniu badań (zmiana konfiguracji = wyłączna decyzja właściciela; agent nie zmienia).
7. **Accounting Manager:** przełączyć magazyn z USB (14 zadań) na sieć (Scheduled Acquisition, 47 rekordów bez auth) — wysoka wartość dla E4; rejestracja Bonjour/IP w GUI.

## 7. NEXT STEPS (najwyższa wartość)
1. **Walidacja semantyki IVEC counter** (skumulowane zużycie: ml/A4/m²) przez naturalny diff — przed/po wymianie kasety lub użytecznym wydruku; pojedyncze odczyty BJNP, nie polling. Nowy element bilansu bez service mode.
2. **F2+F3 zakończone: wartości progów ZABLOKOWANE offline** (dowodowo: defaulty runtime RAM vtable, 0 immediate id, mixed alignment). **Decyzja właściciela — ścieżka do wartości:** (a) głębszy RE factory-init z kalibracją alignmentu per-region (trudne, niepewne), (b) żywy odczyt EEPROM/service mode (ids znane: SYS_CLN_FRQ=0x588; wymaga Service Tool), (c) behawioralny E4 (Shelly + naturalny diff IVEC counter). Offline static extraction wyczerpane (2 strategie).
3. **Decyzja Service Tool** (technik/eBay/gratis) → EEPROM Save diff (PC/CT/CHOKE) za zgodą → realne liczniki czyszczeń (jedyne źródło).
4. **E4 Shelly** (2026-12-23) → baseline realne zużycie; **Accounting Scheduled Acquisition** (sieć, 47 rekordów) → korelacja zadań.
5. **Bezpieczeństwo (decyzja właściciela):** ustawić hasło admina / ograniczyć SNMP po badaniach (drukarka czytelna dla LAN).
6. **Synteza:** kiedy/ile tuszu na czyszczenia, progi, optymalizacja (cel projektu).

## 8. Git
- Branch `main`, remote `origin` = github.com/szymcios/canon-pro-1000. `local-data/` + `docs/servicemanual/` gitignore.
- Commity sesji wznowionej: handoff wznowienie → decyzja ST/T → N rekonesans → integracja F/T/M/ST (plan §11, ink §8e–8g, transkrypcje 12–15, cleaning-parameters, fulltext-search, lz dump). Wszystkie zmiany śledzone wypchnięte.