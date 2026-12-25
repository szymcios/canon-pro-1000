# Plan badań nad czyszczeniami — pełna wiedza o konserwacji PRO-1000

Data: 2026-12-22<br>
Status: **research wykonany (2026-12-22, subagenci #1 GitHub RE / #2 sterownik lokalny / #3 fora); protokół IVEC PRO-1000 potwierdzony offline (System Cleaning = `Cleaning type=choke`, inferencja); F1+F2 (ekstrakcja/triage DATA000, Qwen Flash) w toku; tory S/M/B do decyzji właściciela; nic nie uruchomiono na drukarce. Aktualizacja 2026-12-25: Shelly Plug PM Gen3 podłączony do sieci i zweryfikowany lokalnym odczytem read-only PM1 (bez chmury, bez przekaźnika); E4/Faza 0 i A5 nieuruchomione**
Dokumenty nadrzędne: [README](../README.md) · [plan E0–E1](plan-e0-e1.md) · [E2 firmware](e2-firmware-analysis.md) · [inwentaryzacja E1](inventory-e1.md) · [prototyp E3](e3-prototype.md) · [audyt E0–E1](audit-e0-e1-2026-12-22.md).

**Cel:** ustalić, *kiedy*, *jak* i *ile* tuszu zużywają czyszczenia i automatyczna konserwacja PRO-1000 oraz jakie progi/parametry/ liczniki producent pomija w dokumentacji. Wyłącznie obserwacja, odczyt i analiza offline; bez modyfikacji firmware, bez wymuszania czyszczeń, bez pogorszenia jakości/drożności głowicy PF-10.

## 0. Zasada nadrzędna sesji i granice

- **Zasada właściciela (nadrzędna, niemodyfikowalna do końca sesji):** przed każdą zmianą na komputerze (zapis/edycja pliku, instalacja, konfiguracja) oraz przed wysłaniem czegokolwiek na zewnątrz — poinformować właściciela beforehand. Read-only research publicznych stron na polecenie właściciela jest objęty tym poleceniem.
- Granice projektu: dostęp sieciowy do drukarki **wyłącznie odczytowy**; bez flashowania/modyfikacji firmware, bez uruchamiania aktualizatora na produkcyjnym sprzęcie, bez zadań druku, bez inicjowania czyszczeń, bez SNMP SET i zmian ustawień bez zgody, bez obchodzenia zabezpieczeń i bez exploitów. Surowe dane/binaria/IP/MAC/numery seryjne/nazwy dokumentów — poza repozytorium.
- **Nowo znalezione narzędzia RE (`canon-ij-maint`, `canon-megatank-reset`) wysyłają komendy konserwacji i zapisy do EEPROM drukarki. NIE uruchamiamy ich na PRO-1000.** Czytamy wyłącznie ich kod i dokumentację offline, dla wiedzy o protokole. Każde wejście w service mode / odczyt EEPROM na urządzeniu — osobna zgoda właściciela, read-only, bez zapisów/resetów.
- **Wyjątek właściciela (2026-12-22, jawny, sesja wznowiona):** agent **N** (głęboki rekonesans sieciowy) upoważniony do **testów kontroli dostępu well-formed** — bezpośrednie GET odkrytych z HTML/JS endpointów read-only bez logowania, BJNP/PIPS bez auth, IPP atrybuty vendorowe, IVEC GetStatus/GetCapability (w tym `servicetype="counter"`). **Nadal ZAKAZANE:** exploity/fuzzing/malformed packets, brute-force/zgadywanie poświadczeń (w tym „domyślnych"), zmiany konfiguracji/SNMP SET/zadań druku/czyszczeń/TestPrint/SETINFO/zapisów EEPROM/operacji firmware. Warunek właściciela: **bez awarii i bez trwałej zmiany firmware** (dlatego exploity/fuzzing wykluczone — nie gwarantują tego). Kanały wymagające auth = kandydaci do decyzji właściciela (poświadczenia tylko z jego ręki). Abort po 2 porażkach/anomalii.

## 1. Stan wiedzy (co już mamy)

- E0–E1 wykonane: IPP `Get-Printer-Attributes` i gettery Remote UI (`GETINFO=0`), 47 zadań (37 OK / 10 CANCEL, 27,046 ml, 12 kolorów), poziomy 12 tuszy + MC-20 (80/80), historia błędów `2114, 1250, 1270, 2114, 1000`. **Brak licznika czyszczeń w IPP i Remote UI.** `ut_get_use_record` niespójny. SNMP zamknięty/filtrowany. Firmware **3.010**.
- **Nowa obserwacja:** `printer-up-time` ≈ 14,78 mln s ≈ **171 dni nieprzerwanej pracy** (od ~początku lipca 2026). Skoro drukarka nie była restartowana, w tym oknie nie wystąpiły zdarzenia „startup cleaning” — cały odpad konserwacyjny to idle/prep/okresowe. To zawęża analizę i jest mocnym punktem zaczepienia dla E4/E5.
- Błędy z historii to zdarzenia **papier/klapa** (1000 = brak papieru, 1270 = otwarta klapa podajnika, 2114 = niezgodność ustawień papieru), **nie awarie czyszczenia** — negatywny, ale użyteczny wynik.
- E2 metadane: `DATA000` 290 319 204 B = 4 B + 18 144 950 bloków po 16 B; hipoteza **transpozycji nibbli** (16 kolumn × ~16 wartości, >99,98%); aktualizator `RomVUp` przez USB; `.text` = 1,2 MB; format-stringi `DATA%03d`/`LMD5%03d`/`VER%03d` (UTF-16, `.rdata` od `0x14e148`); brak zewnętrznej biblioteki kompresji/szyfrowania (poza MD5 CryptoAPI).
- E3 prototyp offline (21 testów OK). Shelly Plug PM Gen3 zainstalowany i podłączony do sieci **2026-12-25** (lokalny odczyt PM1 zweryfikowany; tylko monitoring, bez przekaźnika).
- **Sterownik PRO-1000 zainstalowany lokalnie:** `/Library/Printers/PPDs/Contents/Resources/CanonIJPRO1000series.ppd.gz` oraz `/Library/Printers/Canon/BJPrinter/Resources/Database/CIJPRO1000series.db` (jest też `CIJPRO1v11series.db`).

## 2. Nowe źródła i ustalenia z researchu (2026-12-22)

| Źródło | Co daje | Przenaszalność na PRO-1000 | Uwaga |
|---|---|---|---|
| **taktekhq/canon-ij-maint** (MIT, Go) | Protokół konserwacji **IVEC XML** na kanale druku: `StartJob servicetype="maintenance"` → tyle samo bajtów zer → `Cleaning` (`inkgroup`=all/black/color, `type`=regular/deep) lub `TestPrint` (`type=nozzle_check`) → `EndJob`. Filtr Canona `cmdtocanonij3` hardcoduje `regular`; `deep` = deep cleaning. **System cleaning / ink flush: komenda NIEZNANA.** Odczyt poziomów/statusu wymaga połączenia dwukierunkowego. | Struktura komend prawdopodobnie współdzielona w rodzinie Canon IJ; PRO-1000 używa `cmdtocanonij2` (do weryfikacji w torze D). Testowane tylko na PIXMA G3010. | Czytamy kod/testdata offline; **nie wysyłamy komend do PRO-1000**. |
| **Jesssullivan/canon-megatank-reset** (zlib/CC-BY-4.0, 12★, 74 commity, walidacja na G6020) | Pełne RE protokołu konserwacji: transport vendorowy usbprint, sesja/handshake, szyfr zapisu (23/23 byte-exact), liczniki EEPROM, commit-on-power-button. **Model-agnostic „Canon service-mode RE field guide”** (`docs/research/canon-service-mode-field-guide.md`): wejście w service mode, control-transfery, handshake, EEPROM, szyfr, metoda usbmon↔Frida↔Ghidra. Skrypty Ghidra headless, harness usbmon, formalny model protokołu, praca naukowa. | **Metodologia** przenaszalna; PRO-1000 (imagePROGRAF) ≠ G6020 (PIXMA) — wejście/protokół mogą się różnić, wymaga adaptacji i weryfikacji. | Narzędzie **zapisuje** do EEPROM (reset 5B00). Dla nas interesuje **read-only** (pre-flight EEPROM dump, liczniki). Nie uruchamiamy zapisów. |
| **leecher1337/pixma** + **jesssullivan/pixma** | Linia „doomed encryption” firmware Canon — RE/odszyfrowanie firmware PIXMA. | Potencjalny trop do **dekodowania `DATA000`**, jeśli szyfrowanie/kodowanie jest wspólne dla linii Canon. Niepotwierdzone dla imagePROGRAF. | Sprawdzić w torze F5. |
| **pdrgds/pixma-rs** (Rust, 33★, active) | RE sterownika macOS PIXMA G3010 (print/scan). | Wzorzec RE sterownika Canon macOS; pomocniczy dla toru D. | Inny model. |
| **alexgaoth/awesome-reverse-engineered** (CC0, `data/entries.json`, 17 609 projektów) | Indeks projektów RE; strona Canon = 25 projektów. Camera: `magiclantern_simplified`, `CHDK-PTP-Java`, `chdkptp.py`, `mlinstall`, `ARM-console` (konsola RE firmware ML). | **Wyszukiwalny indeks** pod `imageprograf`/`pro-1000`/`canon printer`; potwierdza analogię CHDK/ML (kod ładowany do RAM aparatów). | Tor R1. |
| **Pwn2Own 2021 Canon MF644Cdw** (doar-e.github.io) | Writeup RE firmware Canon (laser) — metoda, „firmware RE is rather straightforward”. | Metodologia RE firmware Canon; kontekst bezpieczeństwa. | Inna linia (laser); tylko wiedza, bez exploitów. |
| **rizinorg/cutter** | Darmowa platforma RE (rizin) — alternatywa dla Ghidra/radare2. | Narzędzie do disassembly `.text` aktualizatora / obrazu firmware. | Instalacja tylko za zgodą. |
| **Service manual QY8-13EZ-000** (PRO-1000/PRO-500, 471 s., PDF, ~$9.95 sdott-parts) | Spis: **Service Mode s. 397**, **Cleaning s. 458**, Error List s. 144, Purge Unit s. 184/366, Ink Supply Unit s. 257/273, Disassembly/Assembly. | **Modelowo właściwy** opis konserwacji, purge, trybu serwisowego i błędów. | Płatny; zakup ręczny właściciela. Nie publikować. |
| **Wejście w service mode** (FB grupa 449458522354654; DPReview 4711050) | Snippet: przy wyłączonej drukarce przytrzymaj przycisk podajnika arkusza/rolki + przycisk informacji. DPReview: „need the service software as well”. | Kandydat na metodę wejścia; **niezweryfikowane** dla PRO-1000. | YouTube: „Canon IPF ImagePrograf Service Mode Menu Choices”, „PRO-521/541/561 service mode”. |
| **Canon oficjalne** | ART168115 (ustawienia panelu, w tym Maintenance/Management), ART164218 (aktualizacja firmware z panelu), canon.fi „how not to waste ink” (standby ogranicza czyszczenia), canon.co.uk news (4.000: panoramic, Baryta). | Potwierdzenie menu konserwacji i aktualizacji sieciowej; oficjalna porada standby (H-PWR). | canon.fi/canon.co.uk/canon-cna = **403 dla agenta** → odczyt ręczny. |
| **PPD G1000** (droidzone) | Słownik `cupsIPPReason com.canon-XXXX` → Support Code; przy `1640` (niski tusz) Canon: „may consume a certain amount of ink to return to printable status”; kanał `cmdtocanonij2`; opcje CNIJ; ścieżka bazy macOS. | Częściowo przenaszalny słownik błędów; **oficjalne potwierdzenie, że odzysk drożności zużywa tusz**; trop do bazy sterownika PRO-1000. | Inny model (PIXMA G1000). |
| **REA case** (songshikang0111/awesome-REA-cases) | Niezweryfikowana, „w toku” próba emulacji firmware PRO-1000 przez Claude; źródło: post X `2110028302215999825`; wcześniejsze prace przypisane „Ianowi”. | Trop społecznościowy („Ian”, autor X). **Zero kodu/wyników.** | Injection: brak. |

## 3. Pytanie o RAM — „wgrać instrukcje, wyciągnąć dane, bez modyfikacji oprogramowania"

**Aparaty (CHDK / Magic Lantern):** ładują kod do **RAM** przy rozruchu z karty / przez PTP, bez zmiany flasha. Potwierdzają to repozytoria (`CHDK-PTP-Java`, `chdkptp.py`, `mlinstall`, `magiclantern_simplified`, `ARM-console`). To możliwe, bo aparaty mają udokumentowany boot z karty i otwartą społeczność RE.

**PRO-1000: brak znanego odpowiednika.** Drukarka nie ma boot-from-card ani publicznej ścieżki ładowania kodu do RAM. Realne analogi (od najbezpieczniejszej):

1. **Service mode + odczyt EEPROM/liczników** — ukryte menu serwisowe (kombinacja przycisków lub oprogramowanie serwisowe) udostępnia liczniki konserwacji, purge, waste. To **odczyt ukrytych danych, nie ładowanie kodu**. Wymaga zgody, obecności właściciela, read-only (bez resetów/zapisów). Metoda: field guide z `canon-megatank-reset` (adaptacja, bo imagePROGRAF ≠ PIXMA). DPReview sugeruje, że PRO-1000 może wymagać **oprogramowania serwisowego**.
2. **RE protokołu konserwacji (IVEC / `cmdtocanonij`)** — zrozumienie komend i struktury; odczyt statusu wymaga kanału dwukierunkowego. Wiedza offline; **nie inicjujemy czyszczeń**.
3. **Dekodowanie firmware offline (E2)** — parametry/logika czyszczeń z obrazu; bez dotykania urządzenia.
4. **Eksploatacja (PRET / Pwn2Own)** — dostęp do pamięci przez luki parserów. PRO-1000 jest **rastrowy** (`document-format-supported`: octet-stream/jpeg/urf/pwg-raster, **brak PostScript**), więc PRET w dużej mierze nie dotyczy. Eksploatacja = atak na urządzenie, ryzyko i **poza zakresem** (nie obchodzimy zabezpieczeń).

**Wniosek:** nie ma bezpiecznej, znanej metody „wgrania instrukcji do RAM” PRO-1000 jak CHDK. Ukryte dane osiągalne przez: service-mode/EEPROM (read), RE protokołu, dekodowanie firmware oraz pomiary behawioralne. Ładowanie dowolnego kodu wymagałoby exploita (poza zakresem) lub modyfikacji firmware (STOP).

## 4. Tory działań

### Tor F — firmware offline (rozszerzenie E2) · bez zgody · offline
| ID | Zadanie | Kryterium ukończenia |
|---|---|---|
| F1 | Ekstrakcja `DATA000` z zasobów PE → `local-data/firmware/DATA000.bin`; weryfikacja MD5 `95003f95…` | Plik + skrót zgodny |
| F2 | Triage `firmware/firmware_probe.py` (entropia, okresowość, XOR, stringi ASCII/UTF-16/Shift-JIS) + **test hipotezy transpozycji nibbli** | Raport; go/no-go dekodowania; przy trafieniu zdekodowany obraz |
| F3 | Śledzenie `DATA000` w `Printer Update.exe` (`objdump`, `.text` 1,2 MB; xrefy `DATA%03d`/`LMD5%03d`/`VER%03d`, `FindResourceW`→`LoadResource`→`LockResource`→`WriteFile`/`DeviceIoControl`) | Wniosek: dekoder w aktualizatorze / w bootloaderze / brak transformacji |
| F4 | `--scan-pe`: odciski AES/TEA/CRC/kompresji | Wskazówki do dekodowania |
| F5 | Cross-check `leecher1337/pixma` („doomed encryption”) + skrypty Ghidra z `canon-megatank-reset` | Czy kodowanie/szyfr Canon jest odtwarzalny i pasuje do `DATA000` |
| F6 | Statyczna analiza protokołu USB aktualizatora (komendy/statusy odczytowe, liczniki konserwacji) | Mapa komend read-only |
| F7 | Porównanie wersji: updater **2.2** (optymalizacja CO), ewentualnie 4.000 jeśli legalnie dostępny | Diff metadanych/stringów dot. konserwacji |
| F8 | Po dekodowaniu: stringi/tabele konserwacji (cleaning/purge/agitation/System Cleaning), progi czasowe, objętości per kanał, liczniki | Raport parametrów z dowodami i niepewnością |

### Tor D — sterownik PRO-1000 lokalnie · bez zgody · offline read-only
| ID | Zadanie | Kryterium |
|---|---|---|
| D1 | `gunzip -c` PPD `CanonIJPRO1000series.ppd.gz` → opcje, kody mediów/jakości, **`cupsIPPReason` (modelowe kody błędów)**, `cupsCommands` | Słownik opcji i błędów PRO-1000 |
| D2 | `ls`/`strings` bazy `CIJPRO1000series.db` | Kody modelowe, media, parametry konserwacji |
| D3 | Lokalizacja + `strings` filtra **`cmdtocanonij2`** → słownik komend IVEC dla PRO-1000 (typy czyszczenia, `inkgroup`, **wartość komendy system cleaning?**) | Modelowy słownik komend konserwacji |
| D4 | Porównanie z `canon-ij-maint`/`pixma-rs` | Czy PRO-1000 używa IVEC; jakie typy czyszczenia obsługuje |

### Tor S — sieć read-only (bez modyfikacji firmware) · zgoda na nowe odczyty
| ID | Zadanie | Kryterium |
|---|---|---|
| S1 | IPP `Get-Jobs`/`Get-Job-Attributes` + atrybuty vendorowe (read-only) | Mapa pól zadań/statusu |
| S2 | Weryfikacja semantyki `ut_get_use_record` (czy to liczniki serwisowe/konserwacji) | Potwierdzenie lub wykluczenie |
| S3 | Enumeracja endpointów Remote UI z HTML/JS (offline analiza pobranych stron) → ukryte gettery konserwacji | Lista kandydatów; testy tylko read-only + zgoda |
| S4 | **BJNP** (UDP 8611/8612) — status/discovery Canon; referencja `sane` pixma_bjnp | Czy zwraca liczniki/status konserwacji |
| S5 | mDNS/Bonjour TXT — dodatkowe metadane | Lista pól |
| S6 | Protokół sieciowy Accounting Manager (jak pobiera logi; SNMP zamknięty → proprietary?) | Czy daje pełny log + konserwację |
| S7 | Sprawdzenie ustawienia SNMP (LCD/Remote UI: czy wyłączone; włączenie = zmiana konfiguracji, osobna zgoda) | Stan SNMP bez zmian |
| S8 | Interpretacja kodów błędów PRO-1000 (1250 itd.) przez Canon ErrorCode manual | Znaczenie 5 wpisów historii |

### Tor M — service mode / manual / EEPROM · zgoda + ostrożność · interakcja z urządzeniem
| ID | Zadanie | Kryterium |
|---|---|---|
| M1 | Pozyskanie service manuala QY8-13EZ-000 (zakup ręczny) → Service Mode s.397, Cleaning s.458, Error List s.144, Purge/Ink Supply | Opis konserwacji i trybu serwisowego |
| M2 | Adaptacja metody z field guide `canon-megatank-reset` do PRO-1000 (wejście, transport, EEPROM read) | Procedura read-only dla imagePROGRAF |
| M3 | Weryfikacja wejścia w service mode (kombinacja przycisków / software serwisowy), właściciel obecny, **bez zapisów/resetów** | Potwierdzone wejście lub blokada |
| M4 | **Odczyt** liczników serwisowych/EEPROM (czyszczenia, purge, waste) — read-only | Ukryte liczniki konserwacji lub udokumentowany brak dostępu |

### Tor B — behawioralny / pomiary (E4/E5) · Shelly w sieci od 2026-12-25
| ID | Zadanie | Kryterium |
|---|---|---|
| B1 | Instalacja Shelly + odczyt energii (bez przekaźnika), próbkowanie 1–5 s | ✅ 2026-12-25: gniazdko w sieci (mDNS `_shelly._tcp`), odczyt lokalny PM1 read-only działa (`apower` 9–13 W z drukarką w spoczynku, bez chmury, bez przekaźnika); próbkowanie ciągłe/Faza 0 — do decyzji właściciela |
| B2 | E4 baseline 14–30 dni naturalnego użytkowania; korelacja energia + markery + MC-20 + historia | Zsynchronizowany zbiór zdarzeń |
| B3 | E5 klasyfikacja sygnatur: idle/startup/prep/cleaning/agitation; niepewność | Macierz sygnatur |
| B4 | Ważenie MC-20 przy naturalnej wymianie (E4.1) | Masa odpadu + kalibracja |

### Tor R — research społecznościowy / publiczne · bez zgody · web read
| ID | Zadanie | Kryterium |
|---|---|---|
| R1 | `awesome-reverse-engineered` `entries.json` (CC0) — szukaj `imageprograf`/`pro-1000`/`canon printer` | Lista projektów dot. PRO-1000 |
| R2 | DPReview/Reddit/FB grupa 449458522354654 — wątki service manual, 4.000, cleaning waste, service mode | Zebrane doniesienia + wiarygodność |
| R3 | Identyfikacja „Ian” (wcześniejsze prace PRO-1000) + autor posta X | Trop do kodu/wątków |
| R4 | Canon 4.000 notes + canon.fi standby (ręczny odczyt przy 403) | Oficjalne zmiany/porady |
| R5 | Przegląd metodologii Pwn2Own/PRET (wiedza, bez exploitów) | Ocena przenaszalności |

## 5. Priorytety i kolejność (rekomendacja)

1. **F1–F3 + D1–D3** (offline, zero ryzyka, najszybsze go/no-go + modelowy słownik komend) — równolegle.
2. **R1–R3** (research, równolegle, agenci).
3. **S1–S8** (sieć read-only, po zgodzie właściciela).
4. **B1–B4** (Shelly w sieci od 2026-12-25; B1 zweryfikowane read-only, Faza 0/E4 do decyzji).
5. **M1–M4** (service manual/mode, po zgodzie i pozyskaniu manuala).
6. **F5–F8** (głębokie dekodowanie, zależne od F3/F5).

## 6. Agenci — propozycja (≤2 równolegle, 1 poziom)

- **SCOUT/explore #1 → Tor R**: research GitHub/fora/`entries.json`/„Ian”; read-only; raport z linkami i oceną wiarygodności.
- **WORKER/general #2 → Tor D** (analiza sterownika lokalnego, read-only) **lub Tor F** (triage firmware offline); ograniczony zakres, testy.
- **EXPERT (wf-expert)**: trudna diagnostyka dekodowania `DATA000` / adaptacji service-mode do imagePROGRAF.
- **REVIEWER (wf-reviewer)**: niezależna kontrola wyników/diffu/kryteriów.
- Koszty: opłacona pula z limitem; free tylko trywialne; bez płatnego fallbacku; **uruchomienie za zgodą właściciela**. Main agent: koordynacja + F3 + plan.

## 7. Czego szukać ręcznie (właściciel; mój dostęp ograniczony)

- **Service manual PDF QY8-13EZ-000** (płatny ~$9.95 sdott-parts; też manualslib/eBay/serwis Canon).
- **Oprogramowanie serwisowe / adjustment program imagePROGRAF** (technician-only; DPReview: „need service software”).
- **Facebook grupa 449458522354654** (Canon PRO-1000) — posty o service mode/czyszczeniach (wymaga logowania).
- **YouTube**: „Canon IPF ImagePrograf Service Mode Menu Choices”, „PRO-521/541/561 service mode entry”, „Certify your CANON IPF PRO 1000”.
- **Post X `2110028302215999825`** (autor REA) + wątki „Ian”.
- **canon.fi „how not to waste ink”** i **canon.co.uk PRO-1000 firmware update (4.000)** — 403 dla agenta.
- **Lokalny serwis Canon** — zapytanie o odczyt liczników konserwacji / service mode.
- **Panel drukarki**: sprawdzenie dostępności aktualizacji (4.000?) **bez instalacji**; odczyt ustawień konserwacji.
- **DPReview** (wątki 4711050, 4760066, 4559246, 4179701) — przeglądarka człowieka przechodzi weryfikację.

## 8. Granice i bezpieczeństwo (重申)

- Bez flashowania/modyfikacji firmware, bez uruchamiania `.exe` na produkcyjnym sprzęcie, bez zadań druku i inicjowania czyszczeń, bez SNMP SET/zmian ustawień bez zgody, bez exploitów/obchodzenia zabezpieczeń, bez publikacji binariów i danych prywatnych.
- Narzędzia RE (`canon-ij-maint`, `canon-megatank-reset`) — **tylko czytanie kodu/docs**; nie wysyłać komend/zapisów do PRO-1000.
- Service mode/EEPROM — read-only, właściciel obecny, bez zapisów/resetów, przerwać przy anomalii.
- Zasada nadrzędna sesji: informować przed każdą zmianą/wysyłką.

## 9. Kryterium sukcesu

Wiarygodny bilans: kiedy czyszczenia się wyzwalają, ile tuszu zużywają (per kanał), jakie progi/parametry/liczniki — potwierdzone dowodami (firmware / protokół / liczniki serwisowe / pomiary), z niepewnością i liczbą próbek. Bramka jakości: brak wzrostu defektów dysz i awaryjnych czyszczeń, brak pogorszenia wydruków kontrolnych, brak wymuszonych czyszczeń.

## 10. Ustalenia zweryfikowane z researchu (2026-12-22, subagenci #1/#2/#3)

Wiarygodność oznaczona: **potwierdzone** (dowód offline/oficjalny/wielokrotny), **inferencja** (mocno ugruntowana, nie wprost), **społecznościowe** (pomiary/opinie użytkowników, nie dane serwisowe Canon), **sporne/niezweryfikowane**.

### 10.1 Protokół konserwacji PRO-1000 = IVEC (potwierdzone offline, #2)
- Filtr komend: `/Library/Printers/Canon/BJPrinter/Filters/Command2CanonIJ2.bundle/…/Command2CanonIJ2` (odpowiednik `cmdtocanonij2`); namespace `ivec="http://www.canon.com/ns/cmd/2008/07/common/"`, `vcn`, `cijn`. Model **462 = PRO-1000** w `CIJIVECPrinterInfo.ucmd` (`SetJobConfig => "462,463"`). PRO-1000 **nie** używa starego BJL (`Command1`).
- Ramka: `StartJob servicetype="maintenance"` → (blok zer) → operacja → `EndJob`. `servicetype` ∈ {maintenance, print, media, device}. Operacje: `Cleaning`, `TestPrint`, `RollerCleaning`, `GetStatus`, `GetCapability`, `ReceiveData`, `StartResource/EndResource`, `CancelJob`, `PowerOn/PowerOff` (device), `VendorCmd/ModeShift`.
- **`Cleaning/type` ∈ {`regular`, `deep`, `choke`}**; **`Cleaning/inkgroup` ∈ {`group1`, `group2`, `group3`}** (All = grupa domyślna z `462CIJPrinterInfo.plist`). `TestPrint/type` ∈ {`nozzle_check`, `lf_adjust`}.
- **System Cleaning = `Cleaning` + `type=choke`** (inferencja: UI ma 3 funkcje [Cleaning/DeepCleaning/SystemCleaning], tabela typów ma 3 wartości [regular/deep/choke]; string UI: „System cleaning consumes a lot of ink… for Group 1?"). `Agitation` = mieszanie atramentu; `ResetInkCounter`, `SetInkDetection`, `SetAutoPowerSettings`, `PlatenCleaning`, `SheetCleaning` obecne w selektorach.
- **Odczyt statusu:** `GetStatus`/`GetCapability` + `maintenanceSettingInfo`, `ivec:maintenance_operation`, `Maintenance State`, `CheckIVECResponse`, flaga `bidi`. Poziomy tuszu **nie** przez SNMP/IPP (`cupsSNMPSupplies=False`, `cupsIPPSupplies=False`), lecz przez IVEC `GetStatus`. Pełna konserwacja: `CanonIJPrinterUtility2.app` → `CIJUtilityControl2/Command2` → XPC → USB/backend `canonijnetwork`; kanał CUPS zamknięty (`cupsCommands` tylko `PrintSelfTestPage ReportLevels`).
- **Wniosek:** read-only `GetStatus`/`GetCapability` to kandydat na odczyt stanu/liczników konserwacji (tor S, za zgodą; bez wyzwalania czyszczeń). Analiza `CanonIJPrinterUtility2.app`/`CIJUtilityControl2` offline → mapa pól.

### 10.1a Uzupełnienie utility (subagent utility, read-only; raport: `local-data/utility-analysis/report.md`)
- **Mapowanie grup atramentu DOWIEDZIONE** (`CIJLocalizeCleaningInfo.plist`, klucz 462): **group1 = PM,R,C,PGY** (34,16,15,55); **group2 = PBK,MBK,CO,GY** (51,52,60,18); **group3 = B,Y,M,PC** (56,13,14,35). 12/12 rozłącznie.
- **System Cleaning = `choke` — dodatkowy dowód:** legacy BJL `SystemCleaning=@CLEANING=4ALL/4K/4CMY` (poziom 4 = system).
- **GetStatus/GetCapability odczytuje:** poziomy 12 tuszy (`marker_info/ink`: color+level+capacity), MC-20 (`wasteink`), `maintenance_operation`, sekcje stanu (Head/Ink/EID/**Maintenance**/PrintNumber/AlignmentType/Battery/Media), błędy/papier/inputbin oraz **ustawienia: `auto-ink-maintenance`, `dry-wait-level`, `inkdetection`, `silent`(+start/end), `alignment`, `autopoweron/off`, `prevent-paper-abrasion`, `detect-paper-width`, `prevent-double-feed`**.
- **Ograniczenie kluczowe: IVEC GetStatus NIE ma liczników czyszczenia** (brak `purge count`/`cleaning count`/`total pages`/`ink usage history` w parserze `CIJStatus.framework`; tylko `PrintNumber State`, nieweryfikowany). → **liczniki konserwacji przez service mode/EEPROM (M) lub firmware (F), nie GetStatus.**
- 462 nie ma RollerCleaning/Agitation w UI (Agitation w binarkach dla innych modeli: `CIJUtilitySetAutoAgitation`). Parser: `CIJStatus.framework`; transport `canonijnetwork` (0 IVEC). Ciała Agitation/ResetInkCounter/SetInkDetection dynamiczne → `otool -tV`.
- Ścieżki: `CanonIJPrinterUtility2.app`, `CIJUtilityControl2.bundle`, `CIJUtilityCommand2.bundle`, `Command2CanonIJ2.bundle`, XPC `CanonIJPrinterUtility2.xpc`.
- **Read-only GetStatus (propozycja, bez wysyłania):** `<cmd xmlns:ivec="…/2008/07/common/"><ivec:contents><ivec:operation>GetStatus</ivec:operation><ivec:param_set servicetype="print|maintenance|device"/></ivec:contents></cmd>`; kanał bidi (StartJob z `<ivec:bidi>`), korelacja `ivec:response`/`response_detail`.

- **Pogłębiona analiza utility (subagent F; `local-data/utility-analysis/deep-report.md`):** ciała Agitation/ResetInkCounter/SetInkDetection dynamiczne (szablon `<ivec:operation>%s</>`), brak statycznych `<ivec:agitation>`. **Model 462 (PRO-1000) NIE ma paneli Agitation/InkUsageControl/RemainingInkLevelSetting** (SupportPanel: Cleaning/TestPrint/PowerSetting/SilentMode/CustomSetting/ICCProfileDL/MediaSetting/AccountSetting/InkLevel); moduły InkUsageControl tylko dla innych modeli (np. 486). ResetInkCounter/SetInkDetection = komendy zapisu/konfiguracji, nie countery. **Potwierdzone: jedyne odczytywalne pola zużycia = GetStatus (12 tuszy + wasteink MC-20) + ustawienia; liczniki czyszczenia tylko service mode/firmware.** Nowe fragmenty: `<ivec:dryingtime_between_pages|scans>` (Raster2CanonIJ2S), autopoweroff mode/time, silentmode start/end.

### 10.1b Accounting Manager / BJNP / PIPS (tor S6, wykonane; raport: `local-data/accounting-analysis/report.md`)
- App: `/Applications/Canon Utilities/Accounting Manager/cnwaam.app` v1.6.7. **Transport akwizycji = PIPS / IEEE 1284.4 CMD XML (namespace `ivec`) po BJNP nad TCP** (`*BJNP*`/`*BJNP2*`, `BJNP_Session_Start/Get_Device_ID`, `pipsJoblogGetRange/GetRecords/TestAuthentication/Unobfuscate`, `ivec:joblog_range`). Porty **8610–8612** (wnioskowane, brak literalnych w binarce; do weryfikacji `lsof`).
- **SNMP NIE wymagany** (tylko opcjonalna metoda wyszukiwania „Search by SNMP Community"); zamknięty SNMP nie blokuje akwizycji. Rejestracja: Bonjour `_printer._tcp` / IP / USB. Wymagania: hasło admina (gdy job history ukryty), weryfikacja MAC, drukarka włączona, macOS 15+ „Local Network".
- **Pełna historia sieciowo bez USB: TAK** (Scheduled Acquisition; 47 pozycji dostępne tym kanałem). **Log = tylko zadania druku; ZERO zdarzeń czyszczenia** (14 USB + 47 Remote UI). Kategoria „Maintenance print" (`IDS_CM247`) istnieje, ale Canon nie księguje wymuszonych odprowadzeń przy czyszczeniu (±15%). → Accounting do korelacji E4, nie liczniki czyszczeń.
- BJNP/PIPS przenosi też operacje konserwacji (`Cleaning/RollerCleaning/TestPrint/PowerOnOff` w `cnwbclpicott`/`cnwbclMaintenance`) — nie uruchamiamy. Canon Security Guide 1.1 nie wymienia 8610–8612 → kanał prawdopodobnie bez przełącznika OFF.
- Następny krok (za zgodą): rejestracja Bonjour/IP + hasło admina + Auth. Test + jedna Scheduled Acquisition + `lsof -i -a -p $(pgrep cnwaamDetch)` → potwierdzenie portu TCP.

### 10.2 Kody błędów PRO-1000 (potwierdzone z PPD, #2; inne niż PIXMA)
- Papier/taca/klapa: `1000`/`1006` brak papieru; `1250` „paper output tray is closed"; `1270` „feed slot cover of the top feed is open"; `2114`/`2115` niezgodność ustawień papieru; `1300` zacięcie.
- **Nasze 5 wpisów historii (2114,1250,1270,2114,1000) = zdarzenia papier/taca/klapa, NIE czyszczenia.**
- Kaseta MC-20 (ściek): `1720` pełna („Replace the maintenance cartridge"), `1721` brak, `1722` użyta w innej drukarce, `1493` problem; raport `ink3250` „almost full" (odpowiednik PIXMA 5B00/1700).
- Głowica/dysze: `1491` „nozzles are clogged. Execute Cleaning"; `5C14` zatkane dysze (off-line recovery); `1401/140B/140D/1466` brak/niekompatybilna głowica; `3000` wymaga alignmentu.
- Atrament: `1600cNN` „ink may run out"; `1751/1752` wyczerpany; `1753` nie wykrywa poziomu; `1730/1731` nieoryginalny; `4100` nie uznany jako oryginał.
- ID kolorów (suffix `cNN`): 13=Y,14=M,15=C,16=R,18=GY,34=PM,35=PC,51=PBK,52=MBK,55=PGY,56=B,60=CO; ściek `SupportWasteInk: MC-20`.
- Media: Matte=28, Pro Luster=63, Pro Platinum=51 (default), Baryta=17448, Fine Art/Canvas=78/Washi=77; `CNIJMediaSupply` 7=Top Feed, 38=Manual. `CNIJISaveMode/LongLifeMode/EmergencyMode` = stuby (sterowane z panelu). Baza `CIJPRO1000series.db`: `pop-header.pop` (GetCapabilityResponse, `product_id 10ED`, 35 mediów) + `.hmi/.hmn`.

### 10.3 Metoda dekodowania DATA000 (#1; F1+F2 w toku)
- PIXMA („Doomed Encryption", Context IS + `leecher1337/pixma`): **powtarzający się XOR z kluczem 16 B**, odzysk known-plaintext (SREC ASCII) + walidacja sumami kontrolnymi linii; po odszyfrowaniu **własny LZ z nibble-pakowanymi bajtami sterującymi** (sygnatura Thumb `70 B5 05 4C 05 48 06 49 45 1A…`, metadane `[offset:4][end:4][start:4]`). Firmware bez podpisu (MD5 tylko integralność).
- **Przenaszalność:** kontener PIXMA (SREC XOR-16) prawdopodobnie NIE dotyczy DATA000 (surowy bin, nie SREC-ASCII), ale **metoda w 100% przenaszalna**: autokorelacja okresu 16/32 B; known-plaintext + checksum jeśli znany magic; szukanie sygnatury decompressora w `.text` RomVUp. **Hipoteza transpozycji nibbli i LZ-nibbli mogą być tym samym mechanizmem** (kolumny nibbli = pola length/distance). 4-bajtowy prefix = kandydat na metadane bloków.
- Endpoint aktualizacji PIXMA: `gdlp01.c-wss.com/rmds/ij/ijd/ijdupdate/<USBPID>.xml` — sprawdzić analogiczny XML dla imagePROGRAF (potencjalne źródło nowszych FW, np. 4.000).

### 10.3a Wynik F1+F2 (wykonane, Qwen Flash; raport: `local-data/firmware/report-f1f2.md`)
- **F1 OK:** `DATA000.bin` 290 319 204 B, MD5 `95003f95…` i SHA-256 zgodne. Parser PE: bit31 na każdym `OffsetTo*`, offsety od początku .rsrc. Wydobyte wszystkie zasoby BINARY (VER000=3.010, MD5000=MD5(DATA000), UPTIME=0x258, COPYRIGHT plaintext).
- **Triage:** entropia śr. 6.326 (5.29–6.8), zero stringów/magiców/zlib/xz/bzip2 → nie klasyczny kompresor/szyfr blokowy.
- **Struktura POTWIERDZONA:** `[4B global] + 18 144 950 × [hdr4][body12]`; 16 kolumn × 16–18 wartości (top-16=100% dla 13/16, 98–99.98% col4–6); entropia/kolumna 2.9–3.7 bit → **plik 2× ekspandowany (~145 MB po dekompresji symbolowej)**. Regiony A/B = tablice/stoły (naprzemienne typy ramek + licznik col0), nie osobne kodowanie.
- **ODRZUCONE:** (1) **XOR-16 PIXMA nie dotyczy DATA000** — brak powtarzalnych bloków 16B; autokorelacja p=16/32/64/256 identyczna → lokalność kolumn, nie keystream. (2) **Sort-map transpozycja zawodzi** — entropia rośnie 7.50–7.75, brak magiców; kolejność symboli codebooku per kolumna nieznana. (3) Standardowe kompresory — brak.
- **Brak tabel codebook w PE** (.text/.rdata/.data, też permutacje alfabetów) → mapowanie algorytmiczne lub **po stronie drukarki** (dekoder prawdopodobnie w firmware drukarki, nie w aktualizatorze).
- **GO warunkowe.** Algorytm do odtworzenia: per-kolumnowy codebook 4-bit→bajt + ramka [hdr4][body12]. **Następny krok:** known-plaintext na regionie B (~141.9–142.0 MB) — col0 monotoniczny licznik 8 stanów → naturalna kolejność symboli col0/col2; MI par kolumn (niezmiennicze względem permutacji codebooku) → sparowanie hi/lo; złożenie 16 tabel. Uzupełniająco: Ghidra/objdump pętli wysyłkowej `Printer Update.exe`.
- **scan-pe (F4, wykonane; `local-data/firmware/scan-pe/report.md`):** zero sygnatur krypto (AES/SHA/MD5-init/CRC32/TEA/Blowfish/ChaCha/DES) w całym exe; 3 trafienia „zlib window” = fałszywe (tabele codepage CRT). Importy: brak crypt32/libcrypto/zlib; CryptoAPI tylko MD5 (hash). W `.text` ~0x115930 ręczny **Adler-32** (`div 65521`) → możliwe sumy adler w nagłówkach kontenera (kotwica walidacji dekodowania; `zlib.adler32`). DATA000 ≡ wnętrze .rsrc (@0x16FD1C), MD5000=MD5(DATA000). Potwierdza: dekoder po stronie drukarki, własny format (transpose/LZ-nibble + XOR/delta), nie szyfr blokowy. Sygnatura Thumb-decompressora dotyczy strony drukarki (ARM), nie exe x86.
- Uwaga: szkielet dekodera z toru F5 (PIXMA XOR-16) wymaga adaptacji — część XOR-16 odrzucona; istotna jest struktura ramki i codebook nibble.

### 10.3b F3 — ścieżka wysyłkowa aktualizatora (wf-expert; raport: `local-data/firmware/report-f3.md`)
- **Werdykt: dekoder po stronie DRUKARKI, nie w exe (wysoka pewność).** PC = „pipeta" z MD5: zero silników krypto/kompresji, brak tabel codebook, DATA000 ≡ .rsrc bajt-w-bajt, wysyłka = surowa pakietaryzacja.
- Transport USB: SetupDi→CreateFileW→WriteFile/DeviceIoControl (nie spooler, nie WinUSB); koperta **BJLSTART/BJLEND** + binarne bloki; negocjacja IEEE-1284 `CMD:PLI/IVEC/IVECPLI`; `MpUsbMon`.
- **Adler-32 (KOREKTA po objdump):** = **hash nazwy ścieżki do mutexów Canon CNM** (`CNMSHARE_MUTEX`, `Global\objectfilemutex_cnmshare-%s-%08x`; funkcja 0x5164F0, 1 call z 0x5166C0), **NIE suma payloadu/bloków BJL**. Hipoteza „hdr4=adler32(body)" odrzucona.
- **Weryfikacja objdump WYKONANA (subagent C; `local-data/firmware/f3-verify/report.md`): PC-side transformacja WYKLUCZONA instruktażowo.** Jedyne WriteFile 0x515830 = memcpy verbatim (1 caller); zero opcode transformacji (xor/shift/rotate) w send/transport/uplink; loader 0x402090→0x401df0 zwraca ptr prosto do .rsrc. Framing inline 0x406940: `ESC[K\x02\x00\x00\x1fBJLSTART\n` + ciało verbatim + `BJLEND\n`, chunk 2000/5000. Szablony BJL w .data („ControlMode=Driver/$JobType=Mnt") = martwe statyki (0 referencji).
- Strategia: kontynuować region B known-plaintext + MI (dekoder printer-side → kodowanie odwracamy z payloadu). Walidacja zdekodowanego: ARM/Thumb + PIXMA_SIG + entropia (MD5000 waliduje zakodowany, nie zdekodowany).

### 10.3c Region B — warstwa codebooku ZŁAMANA (subagent region B; `local-data/firmware/regionb/report.md`)
- **Struktura (korekta F2):** superramki okresu 3 [M, D1, D2]; M marker col4–7=`7a b8 9f 74`; 6 040 863 markerów = 1/3 ramek; 4 anomalie. Strefy bez markerów: head (0–53 KB bootstrap), A (8,7–9,0 MB), B1 (141,76 MB), B2 (141,95 MB). Dup-zony D1≡D2 75% (ślad LZ).
- **Col0 known-plaintext SOLVED:** cykl 16-stanowy (nie 8), +1 mod 16 na 6 040 862 przejściach, 3 przerwy. Tabela symbol→nibble 16/16: n<10→0x10|(n^2), n≥10→0x60|((n−9)^2).
- **Parowanie:** col 2j=hi nibble, 2j+1=lo → ramka 8 B. MI≈0 w ciele (skompresowane); sygnał ze stref.
- **16 codebooków kolumn dopasowanych** (n<10→Bd|(n^k), n≥10→Bl|((n−9)^k)); census 20k ramek: tylko markery M nieznane; 0x7a/b8/9f/74 = typ ramki.
- 🔥 **Walidacja: head (52 KB) dekoduje się do bootstrapu ARM** (nagłówek BE 0x41/„10ED"/0x903/0x2f0; 1110 rekordów [15 f0 06 addr16 b5 b6 b7]+16 B; adres=index×16, 0 rozbieżności; gęstość ARM 0xE 37.8/50.1%, e59f0408 LDR). Adler-32 odrzucony dla pól head; możliwy dla segmentów „15 f0".
- **GO warunkowe: codebook złamany; pełny obraz ~145 MB wymaga warstwy LZ/delta** (ciało entropia ~6.3, skompresowane).
- Następny krok: dekodowanie strumienia do nibli + atak LZ (tokeny 6-B body dup-zona, deskryptor „15 f0 <t> <sig>" w M, pola b5/b6/b7 head 165 distinct = słownik offset/długość?, adler32 per segment 768 B/strona 0x1000). **Subagent LZ (mocniejszy model) w toku.**

### 10.3d LZ/delta — częściowy postęp (subagent LZ qwen4-max; `local-data/firmware/lz/report.md`)
- **Codebook+framing potwierdzony numerycznie; head → ARM bootstrap** (17,7 KB, 1109 rekordów adres=index×16, 0 rozbieżności, cond-E LE 0.611; e59f0408 LDR/MSR cpsr/MOV sp/MRC SCTLR). `head_image.bin`+.asm.
- **Korekta:** head superramka [5B hdr 15 f0 06 addr16][16B payload][3B tail]; payload=M[5:8]+D1[0:8]+D2[0:5] (LE ARM); b5/b6/b7 = pierwsze 3 B payloadu (kod ARM), NIE słownik offset/długość (odrzucone).
- **Segmentacja:** M bytes4–7=15 seg_type seg_param counter; segment≈4096 superramek=64 KB; byte7 licznik podbloku, 1 tick=16 superramek=256 B. Ciało skompresowane (entropia early/control 7.96, dup 5.02, late 1.69).
- **PIXMA LZ-nibble ODRZUCONY numerycznie** (dist≫produced). Dup-zona=akumulatory/delta (D1 byte1+=0x7c/superramkę, D2=D1+0x3e, M byte1 countdown Bresenham) — strumień bitowy/delta z licznikiem pozycji, nie klasyczny back-ref LZ.
- **Pełny obraz NIE złożony; tabele konserwacji niedostępne** (w skompresowanym ciele).
- 🔥 **Najsilniejszy trop: dekompresor w head ARM bootstrap** (zdekodowany). `arm_disasm.py` (ARMv7 LE, COND naprawiony). Kontynuacja: disasembluj head → pętla dekompresji → format tokenu → dekoder Canon LZ/delta → ciało segment po segmencie → obraz + walidacja (cond-E/magics/entropia/MD5). **Subagent LZ kontynuacja (qwen4-max) w toku.**

### 10.3e LZ ZŁAMANA + PEŁNY OBRAZ + słownik konserwacji (subagent LZ qwen4-max; `local-data/firmware/lz/`)
- **Segmentacja:** payload = [ff tag][seg0–4 zlib, size32 LE, rekordy 4-B wyrównane] + ~93,76 MB NIESKOMPRESOWANE (kod ARM/Thumb, 41 PNG, UI/XML/XMP). 5 seg zlib = 4×1 MiB+202272 = 4 396 576 B (adler OK). „544 fałszywe nagłówki" = PNG IDAT (78 da) + Thumb.
- **Pełny obraz ZŁOŻONY: firmware_image.bin = 98 159 568 B (98,16 MB)**, sha256 e83d962e…, wektory ARM, 41 PNG, entropia 6.386. (~145 MB szacunek = codebook+overhead; realny 98 MB.)
- 🔥 **Słownik NVRAM konserwacji @0x008db000–0x008dc400:** `AutoCleaningInterval`, `LastClnTimeA/B/C`, `LastChokeClnTimeHbA/B/C`, `LastAgitateTime`, `LastCapOpenTime/LastCapTime`, `CapOpenTimeA/B/C`, `CapCloseTime1–5`, `ChokeCleaningHbA/B/C`, `CleaningTypeA/B/C`, `ServiceAutoCleaningOffFlag`, `WearingTankAgitateFlag`, `InkConsumpNg/Mg`, `InkLevel/InkStatus`, `PvCntA/B`, `HardOnTime`, `WastInkClearFlag`, `DotCountKAdj{12 kanałów}`.
- **Parametry silnika @0x02a11e00–0x02a12600:** suction_N_ka_*, move_wipe_spd/slt_*, move_pump_spd_*, tear_off_cap_nmv_*, RemoveInkHeadChangeSuction_N_ex*, DetectTimes/Limit{CA,DA,FA,GA,HA,IA,KA,LA}, ChokeSuction_HB_A.
- **IVEC typy @0x0080a525/0x009941dd:** regular.deep/agitation/choke/flashing/RollerCleaning(roller,platen)/TestPrint(nozzle_check,auto_registration…); cmd set CA_IVEC1TYPE5_IJP.BJL,BJRaster3,BSCCe,NCCe,IVEC,IVECPLI.
- **Żywe wartości liczników w EEPROM drukarki**; firmware = słownik pozycji + domyślne; progi 720h/96h nie zlokalizowane jako wartości (do ekstrakcji z kodu).
- Uczciwość: adler potwierdzony dla 5 seg compressed; nieskompresowane walidowane stringami/kodem/PNG. Następny krok: ekstrakcja wartości progów/objętości + tabela dispatch IVEC z kodu; korelacja NVRAM z EEPROM sample (PC/CT/CHOKE).

### 10.4 Service mode / EEPROM (#1 metodologia + #3 fora)
- **Wejście = sekwencja przycisków panelu, NIE komenda USB** (lekcja G6020). Po wejściu USB re-enumeruje (normal PID → service PID); transport = **vendor control EP0 `0x41`/`0xC1`, ramka `[cmd][arg_hi][arg_lo][payload]` VERBATIM**; sesja z keyword; **commit liczników EEPROM przy czystym wyłączeniu przyciskiem Power** („accepted ≠ committed"). Konkretne bajty/PID/SR5 trzeba wywieść dla PRO-1000 (imagePROGRAF ≠ PIXMA); kształt protokołu prawdopodobnie wspólny.
- **PRO-1000 combo nieopublikowane publicznie** — tylko płatny serwis QY8-13EZ-000 (Service Mode s.397, Cleaning s.458, Error List s.144). Społecznościowe kombinacje PIXMA niezweryfikowane (PRO-1000 nie ma Stop/Reset).
- **PRO-4100 (potwierdzone, sibling):** OFF→Power→po logo 4 rogi ekranu→SERVICE: `SERVICE MODE / PRINTER STATUS / OTHER CONSUMABLES USAGE LOG / MAINTENANCE CARTRIDGE USAGE→RESET` — reset odpadu bez software'u. Architektura menu rodziny PRO.
- **Service Tool v4718 (tabele) / v5610 (lista eBay zawiera Pro1000; działanie potwierdzone na PRO-300 z odczytem EEPROM)** — Windows+USB, jeden printer. ⚠️ Błędna wersja może **trwale zablokować service mode**; „nie aktualizuj FW, jeśli możesz wejść w service mode".
- **B204 mechanicznie (potwierdzone wielokrotnie, 2026):** prawa osłona (2 wkręty z tyłu) → zębatka **CCW** → odblokowanie karetki.
- Oficjalne serwisówki iPF publicznie na downloads.canon.com (HTTP 200 zweryfikowany): [iPF750 SM 11,5 MB](https://downloads.canon.com/bisg2017/manuals/ipf/imagePROGRAF_iPF750_SM_rev2_022717.pdf), [iPF785/780 Enhanced Service Mode 1,5 MB](https://downloads.canon.com/isg_guides/imagePROGRAF_iPF785_780_Service_Guide_SG00.pdf) — rodzinna procedura wejścia (power-on + 2 przyciski → „S" → SERVICE MODE) i testy (Purge/PG Check, Nozzle Check, CR Unlock, EEPROM/Memory CHK). Combo PRO-1000 do potwierdzenia.

### 10.4a Wynik iPF service guide (🔥1, wykonane; raport: `local-data/service-guides/report.md`)
- Pobrane oficjalne PDF (HTTP 200): `imagePROGRAF_iPF785_780_Service_Guide_SG00.pdf` (42 s.) + `imagePROGRAF_iPF750_SM_rev2_022717.pdf` (330 s., rodzina iPF650/655/750/755/760/765) → `local-data/service-guides/`. Tekst przez macOS PDFKit/JXA (model Flash nie czyta PDF bezpośrednio).
- **Combo service-mode (iPF650/750/760, zweryfikowane w manualu, rozdz. 7.1.1):** Power OFF → włącz trzymając **[Load]+[Navigate]** do „Initializing" → **„S"** w rogu → **[Set./Adj. Menu]→OK→SERVICE MODE**. Exit=power off. Download mode=[Stop]+[Navigate]. Counter display (S/N+CNT) przez [Printer Info]→[System Info].
- 🔥 **Liczniki COUNTER (odczyt):** **`PURGE CLN-A-1/2/3/6/7/10/11/15/16/17/TTL` + `CLN-M-1/4/5/6/TTL`** (auto/manual); `W-INK` (MC %); `INK-USE1/2`+`INK-EXC` (ml); `CARRIAGE` (PRINT/DRIVE h, CR COUNT/DIST kroki 210 mm, PRINT COUNT=kapowanie); `HEAD DOT CNT` (×10⁶); `PARTS CNT` (OK/W1≥90%/W2≥100% druk dalej/E≥100% stop); `EXCHANGE`/`CLEAR`. **PRINT INF** = log consumables (instalacje heada, CLN_A/B auto/manual, Recovery suction, refill log per chip, niedrożne dysze per wiersz, FW×3).
- 🔥 **Typy czyszczeń (tab. 2-25, masy przybliżone):** CLN1 normal (~1 g), CLN2 ink-level, CLN3 initial filling (~50 g), CLN4/5 odpompowanie (~10–60 g), CLN6 strong (~5 g), CLN7 aging, CLN10/11 napełnienia, CLN15 dot-count suction, CLN16 agitacja osadu, CLN17 weak; wiping/idle ~0,013 g; MBK 0,5 g (X2).
- 🔥 **Timingi (2-25):** kolor ≥720 h, czarny ≥3120–9360 h od CLN2/3/6/10; **agitacja co 96 h**; cap ≥1 h po specified dots; abort ≤72 h vs >72 h; przed drukiem <168 h capped; 3 min od cappowania, 0,5–3 h uncapped. MC waste liczony dotami: ostrzeżenie ~80%, blokada ~100%.
- **Kody błędów (rozdz. 8):** Warning/Error/Service Call (service call przeżywa power-cycle, czyści się tylko startem w service mode); podsystem 84=MC, 80=head, 81/83=inktank, 01 jam, 03 cover, 06/32 media.
- **Oficjalny serwis PRO-1000 NIE publiczny** (NDA w serwisach; płatne kopie nieoficjalne, odrzucone). Struktura PRO (Recovery Mode, Log Mode, Service Tool) potwierdzona w spisach qmanual. **Przenaszalność na PRO-1000 prawdopodobna, niepotwierdzona** (nowszy panel); combo/wartości do weryfikacji na żywym panelu. ⚠️ NIE wykonywać INITIALIZE (resetowalne: W-INK/PURGE/INK-USE CNT etc.) na PRO-1000 bez potwierdzenia.
- Mapowanie CLN1–17 (iPF) ↔ IVEC regular/deep/choke (PRO-1000) — hipoteza do weryfikacji.

### 10.4b Manual sourcing + iPF deep (subagenci A/iPF-deep; raporty: `local-data/manual-sourcing/report.md`, `local-data/service-guides/deep-extraction.md`)
- **Zakup manuala QY8-13EZ-000 (~$9.95):** sdott-parts.com (jedyny wprost podający Parts Code QY8-13EZ-000) lub qmanual.com (= manuals.center, ten sam operator). PayPal Goods & Services; weryfikacja po pobraniu: strona tytułowa QY8-13EZ-000 + Cleaning s.458. printcopy.info NIE ma PRO-1000/PRO-500.
- **Darmowe pełne źródło NIE istnieje** (archive.org/device.report/ManualsLib = brak; Canon tylko user manual). Darmowe częściowe: online manual Canon + ManualsLib 2-s. karta wymiany głowicy.
- **Unikać (scam/bait/malware):** printerguider, printersmaster, wicreset, samehfix, resetmayin, ecrater, onlymanuals.com, repairmanuals.co, manualshelp.com, viczone.hk.
- **iPF deep (pozycyjnie zweryfikowane):** masy CLN1=1 g, CLN3=50 g, CLN4=20 g, CLN5=10 g, CLN6=5 g, CLN10=60 g, CLN11=10 g, CLN16=0 g, wiping+idle=0,013 g; CLN8/9/12/13/14 nie istnieją w tabeli (CLN8 flashing tylko PRINT INF). Timingi i liczniki szczegółowo w `ink-consumption-cleaning.md` §1–2 i deep-extraction.md. Niedokończone: pełna tabela kodów błędów (PDF 296–302/314–320) + weryfikacja „20 g +" (vision) — subagent D.

### 10.4c Service-mode PRO-1000 ZWERYFIKOWANY z manuala (subagent service-mode-protocol; `local-data/servicemanual-analysis/`)
- **PDF manuala QY8-13EZ-000 lokalnie** (`docs/servicemanual/`, gitignore, 471 s., tekst ~95%). Protokół udokumentowany z faktów manuala, nie rodzinnych hipotez.
- **Combo wejścia (s.405, inne niż iPF):** power-off (kabel wpięty) → trzymaj [Stop] + naciśnij/trzymaj [ON] → przy Power LED puść [Stop] → trzymając [ON] naciśnij [Stop] 5× (Alarm/Power migają naprzemiennie) → puść [ON]. **Wymaga PC + Service Tool v.4.718** (s.414). Exit: soft-off [ON]. LCD milczy; błędy = mignięcia Alarm (8× MC, 16× tank). s.397 = wymiana heada (odesłanie do 405).
- **Liczniki NIE przez panel COUNTER — tylko EEPROM print/Save/Dump Save** (s.419): `PC`, `CT` (per 12 tuszów) = kandydaci liczników czyszczeń (semantyka ❓, diff dwóch odczytów), `CHOKE1–3` (daty), `IL`/`INK_OFF`, `TPAGE`, `P_ON`, historia headów `OHST/OHSN×4`, `EROM CLR`.
- 🔥 **Spec masy czyszczenia PRO-1000: s.449 = 0.70 ± 0.21 g/Cleaning.** Parametry ink-purge: s.403–413, 426–427; s.458 = czyszczenie fizyczne.
- ⚠️ **Blacklista (nie wykonywać w read-only):** Ink Filling (drenuje napełniony układ — najgroźniejsze), Clear Platen Pump („DO NOT" bez wymiany), Set Time (psuje daty logów), User Cleaning OFF (flaga soft-off), INITIALIZE-equivalenty (Set/Reset/Clear). W service mode limit czasu sesji, brak agitacji/pump purging. Biała lista: EEPROM Save/Dump Save, Head/ColorCalib/Media Save.
- **Ryzyka:** Service Tool nieoficjalny → izolowane środowisko, bez „resetterów"; upgrade 4.000 zmienia auth (❓); dokumentacja timestamp+UTC/FW/wersja toola/surowe pliki/niepewność per pole.
- 10 luk do transkrypcji wizyjnej (matryce Y/N s.410/414–415, glossary EEPROM, tabela mas s.449–450); s.455–457/462 obrazkowe → vision. Ekstrakcja parametrów w toku (subagent).
- error-map: 119 kodów PRO-1000 (63 Service Call + 56 Operator Call), 65 konserwacyjnych, cross-ref A–I (`local-data/servicemanual-analysis/error-map.md`).

### 10.4d Service Tool — pozyskanie i bezpieczeństwo (subagent H; `local-data/servicemanual-analysis/service-tool-research.md`)
- **Canon NIE dystrybuuje Toola publicznie** (confidential, Canon Service Centers; eService tylko autoryzowani). Opcje: **(1) technik LFP z oficjalnym narzędziem — najbezpieczniejsze** (zlecić wyłącznie Save/Dump, zero Set/Clear); **(2) v5610 z eBay** — udokumentowany EEPROM Save na PRO-300 (BottleImp PK 15653), lista v5610 zawiera Pro1000 (PeterBJ PK 15660); ryzyko repackage/malware, sprzeczne listy sprzedawców; (3) v4718 (SM s.414, ery 2015) — GitHub `shpgn/service_tool_canon` (hasło „1") / easyFIXS „KelvenBox" (AV clean wg testerów PK, autentyczność nieudowodniona, możliwe brak wsparcia nowszego FW).
- ⚠️ **Trwała blokada service mode potwierdzona wielokrotnie** (PK 15147: „wrong Service Tool can forever shut entry into Service Mode"; Pro-10s po v5103 PK 15653): mechanizm = **mieszanie wersji Toola w jednej sesji**; konsekwencja = wymiana EEPROM/main PCB. **1 wersja = 1 sesja; abort po 2 porażkach.**
- **Procedura read-only EEPROM dump:** Windows-only, USB, jeden printer; combo s.405; weryfikator wejścia = zmiana PID USB; kolejność **EEPROM Save (.txt, zero tuszu) → Dump Save (.bin)** → opcj. Head/ColorCalib/Media Save → EEPROM print (A4, zużywa tusz, ryzyko blank przy zatkanych dyszach); jedna funkcja naraz do „A function was finished"; exit **soft-off [ON], nigdy kabel** (komit przy czystym zamknięciu). Semantyka PC/CT/CHOKE ❓ → diff dwóch odczytów.
- **Mitigacje:** VM/maszyna testowa bez internetu; VirusTotal/hash PRZED rozruchem; EEPROM Save backup przed czymkolwiek; brak resetterów + czarna lista protokołu; dumpy poufne.
- **Rekomendacja:** technik (preferowane) lub v5610 eBay (żądać hasza, skan w VM, jednorazowa próba); v4718 backup; NIE multi-wersje na żywym sprzęcie/cracki/płatne klucze/flashowanie FW. Niewiadoma: komunikacja v4718 z FW 3.010 (❓) → argument za v5610-first.
- Publiczny max FW PRO-1000 = **3.010**; „4.000 zmienia auth" ❓ niepotwierdzone (brak publicznych śladów 4.000). UNIKAć: printerguider, wicreset/resetter.net/chiplessprinter, samehfix/resetmayin (płatne klucje/malware).

### 10.5 Ilościowe zużycie konserwacji (społecznościowe, NIE dane serwisowe Canon; #3)
| Zdarzenie | Zużycie | Wiarygodność |
|---|---|---|
| Initial fill/prime | ~480 ml (~50% zestawu 12×80 ml) | potwierdzone niezależnie (northlight) |
| Pierwszy druk po >24 h | ~3 ml łącznie | wysoka (Keith Cooper, DPReview 4789971 / YouTube s-kUCUh57wY) |
| Przerwa >6 h | ~2 g purge w MC | średnia (fredmiranda/Luminous 123022) |
| Przerwa 43 h | 4,3 ml | średnia (Luminous MabeHall, Accounting ±10%) |
| Cykl ~co 3 mies. (always-on) | ~50 ml | średnio-wysoka (Keith Cooper) |
| Wyłączenie na ~tydzień → włączenie | 50–60 ml „mother-of-all dumps" | potwierdzone wielogłosowo (DPReview 4779644/4779207) |
| MC-20 pojemność | ~250 ml (~230 g) | 3 zgodne szacunki |
| Ekstremalny dump | 60–92 ml | sporne/outlier |
| Udział konserwacji | „half the ink usage" | sporne/opinia |
| Total druk+konserwacja | ~1,85 ml/ft² | średnia |

Oficjalnie Canon: „System cleaning consumes a great amount of ink" (bg-045), bez liczb. Uwaga: „power clean ~100 ml" z northlight to historia Epson 4000, NIE PRO-1000. Wniosek dla H-PWR: wyłączenie na tydzień → duży dump; standby ogranicza dumpy (zgodne z canon.fi).

### 10.6 Wersje firmware (#3)
- **3.010** (oficjalnie, ~XII 2019, updater v2.5): limit długości 647,7→1200 mm, panoramic 21×59,4 cm, kategoria Baryta, No Colour Correction, rejestracje 25→35, wzmocnione security. Wysoka wiarygodność.
- **3.020**: brak publicznych release notes; OTA/powiadomienie w drukarce; instalacje fabryczne.
- **4.000**: OTA od ~2024; brak publicznych notes; część funkcji sieciowych wymaga „4.000 or later" (ART163414); instrukcje LCD dla „4.00 and later" (ART163261); urządzenia raportują 4.000 (SNMP). Panel update ART164218; drukarka 1 GB RAM, weryfikuje obraz FW.
- palombian: FW update zniósł 30 mm marginesy Fine Art (pk 16743 post 143608) — niezweryfikowane co do wersji.

### 10.6a F7 — endpoint OTA + wersje (subagent F7; raport: `local-data/firmware/versions/report.md`)
- **Endpoint OTA:** PIXMA `gdlp01.c-wss.com/rmds/ij/ijd/ijdupdate/<USBPID>.xml` (Synacktiv THCon 2021); ten sam CDN `gds/6/…` dla imagePROGRAF (manual PRO-1000 tam). FUT Ver.24.00+ pobiera online; endpoint w binarce. **USB PID PRO-1000 nieustalony z sieci** (PRO-100=04a9:10de, PRO-300=04a9:189f) → ekstrakcja z exe/ioreg (subagent E).
- **3.020/4.000: brak publicznego pobrania, tylko OTA.** Updater 2.5/2.6 → 3.010.
- **Zmiany konserwacji (canon.jp changelog, oficjalne):** Ver.2.2 = **optymalizacja tuszu CO w auto konserwacji** (potwierdza trop zużycia); Ver.2.0 = menu wymiany głowicy; Ver.1.0 = metoda kosztów Accounting. 3.010 bez zmian konserwacji. 3.020 security+minor PQ (phone, średnia).
- ⚠️ **4.000 = przebudowa uwierzytelniania/Remote UI + panel UI** (ART163414/163261/163240: przed 4.000 hasło admina=serial; po — nowe logowanie). Brak dowodów zmiany zużycia tuszu. **RYZYKO: kolektor Remote UI/HTTP może wymagać nowego logowania → testować PRZED upgrade; WSTRZYMAĆ decyzję upgrade.**
- Historyczne: fw 2.050 ~58 g MC po wymianie/utracie zasilania (Luminous 2017). Diff binarny 2.2 vs 2.5 bezwartościowy (własne kodowanie) — changelog już daje info.
- **PID USB PRO-1000 NIEekstrahowalny offline (subagent E, dowód negatywny pełny; `local-data/firmware/versions/pid-report.md`):** 0 trafień VID_04A9/PID_/0x000004A9 w exe; aktualizator czyta VID:PID z rejestru Windows (MpUsbMon+SetupAPI), identyfikuje model przez IEEE-1284 `MDL:PRO-1000 series` + `CMD:PLI/IVEC/IVECPLI`; sieć = tryb `FRomUpMode` (IVEC LAN). **Wniosek: identyfikatorem PRO-1000 jest IEEE-1284 MDL + IVEC/BJNP, nie USB PID; LAN wystarczy do aktualizacji.** PID tylko przez `ioreg -p IOUSB` przy kablu USB (read-only, za zgodą). 3.010 w DATA000 (MD5 95003f95); 4.000 nie. **F7 zamknięte.**

### 10.7 Trop „Ian" — rozwiązany (potwierdzone, #3)
Post X `2110028302215999825` = Bart Trzynadlowski (Supermodel) o **Real3D Pro-1000** (karta arcade Sega Model 3), „Ian" = **Ian Curtis (dukeeeey)**, współautor Supermodel (PR trzy/Supermodel #343, `Src/Pro1000/Pro1000.cpp`). Wpis awesome-REA „canon-pro-1000-firmware-emulation" cytujący ten tweet jako drukarkę Canon jest **błędnie osadzonym duplikatem/konflacją**. **Brak dowodów na RE Canon PRO-1000 przez „Iana"**; nisza imagePROGRAF-RE publicznie pusta (#1: zero projektów w awesome-reverse-engineered).

### 10.8 Bariery dostępu i bezpieczeństwo (#3)
- Czytelne: printerknowledge (wątki; wyszukiwarka forum 403 bez logowania → `site:`), Luminous Landscape, easyfixs, ij.manual.canon, canon.co.uk (Wayback), GitHub, fxtwitter (X), YouTube oEmbed.
- Zablokowane: DPReview (browser challenge, wszystkie wątki; Wayback brak snapshotów), Facebook grupa 449458522354654 (login), Reddit (pusty shell/403), X direct/syndication (403; fxtwitter OK), canon-europe/ie/cna/support.usa/community.usa (401/403/JS), northlight (401), fredmiranda (403).
- ⚠️ **Download-bait / potencjalnie złośliwe:** printerguider, printersmaster, wicreset, samehfix, resetmayin, ecrater („darmowy Service Tool/manual"). Nie pobierać plików z tych stron (PeterBJ: „Beware of malicious websites that claim to have the manual").

### 10.9 Status torów po researchu
- **D (sterownik lokalny): wykonane** (#2) — IVEC potwierdzony, słownik komend/kodów błędów/mediów wydobyty.
- **R (research): wykonane** (#1/#3) — metoda dekodowania, service-mode, liczby zużycia, wersje FW, debunk „Ian".
- **F (firmware offline): F1+F2 w toku** (Qwen Flash); F3–F8 zależne od wyniku.
- **S (sieć read-only): do decyzji** — nowy kandydat: IVEC `GetStatus`/`GetCapability` (zgoda, bez wyzwalania czyszczeń).
- **M (service mode): doprecyzowane** — combo PRO-1000 tylko w płatnym manualu; service tool ryzyko blokady; B204 mechanicznie; iPF guide publiczny.
- **B (pomiary): Shelly w sieci od 2026-12-25, odczyt lokalny PM1 działa; Faza 0/E4 nieuruchomione.**

### 10.10 Framework klasyfikacji E4/E5 (subagent G; `local-data/e4-classification/framework.md` + `signatures.json`)
- 13 sygnatur (idle/startup×5/prep/print/finished/cleaning regular/deep/choke/agitation/consumable/power_loss/error/unknown), 9 progów T1–T9 (z timingów iPF), pipeline 10-krokowy; nowa warstwa `classified.jsonl` (collector.py bez zmian, append-only, rule_version).
- Dowodność: POTW/HIP/SPOŁ/INF/SPOR; **energia nigdy nie wystarcza do confirmed**. `confirmed_cleaning = E∧(M∨W)∨O∨(E∧N)`; ΔMC≥1 j./24h (≥10→choke); rezyduum Accounting ±15% (Canon nie księguje odprowadzeń); min n≥3/n≥5 per klasa.
- Kalibracja g↔ml↔% przy naturalnych ważeniach (MC Δmasa = dolne ograniczenie przez odparowanie; marker 10%≠masa). Shelly ∫P vs aenergy. Halt: błędy głowicy↑/degradacja dysz/MC>2× predykcji. Zero wymuszania.
- E4: Faza 0 (24–48 h stabilność 1–5 s, baseline idle floor/p95/σ), Faza 1 (14–30 dni pasywnie); metryki ml/ft² (ref społ. 1,85), zł (2,9375 zł/ml), Wh/d; H-PWR 3 stany tylko naturalne; FW 3.010 stały (4.000 wstrzymany).
- Otwarte: rzeczywiste czasy/poziomy burstów PRO-1000 (brak danych → HIP), „specified dots" ukryty, cena kWh/MC, kadencja A5, dokładność Shelly przy małych mocach.

### 10.11 Adapter live E4 — prototyp (subagent I; `local-data/e4-adapter/`)
- `adapter.py`: ShellyReadClient (stdlib urllib GET, allowlista `Get*`), IppReadClient (RFC 8010, bez ipptool), EventStore (append-only, idempotencja, konflikt, odzysk urwanej linii, rotacja/retencja, atomowy summary.json), CLI `--dry-run`/`--fixtures`. **56 testów offline OK** (zero gniazd; blokada Switch.Set/On/Off/PM1.SetConfig/ResetCounters/Reboot; AST allowlist; redakcja hosta/IP; null≠zero; luki wyłączone z całki).
- Shelly Plug PM Gen3 = **S3PL-30116EU**, komponent **PM1** (brak Switch); `GET /rpc/PM1.GetStatus?id=0` → apower[W]/voltage/current/aenergy.total[Wh]/by_minute[mWh]/minute_ts; próbkowanie 1–5 s (domyślnie 2 s); webhook apower_change próg „≥1W i 5%".
- IPP: tagi RFC 8010 zweryfikowane co do bajta, operacja 0x000B, allowlista 21 atrybutów, identyfikatory odrzucane przed zapisem.
- **Test krzyżowy z `scripts/collector.py`: load_events OK** (koperta/event_id zgodne, energy_total_wh, latest_snapshot firmware 3.010).
- Status: prototyp gotowy do integracji **PO REVIEW** (allowlista + kształt zdarzeń) → integracja collector.append_events → Faza 0 na żywym Shelly **bez sterowania przekaźnikiem** (pomiar realnego interwału apower, NTP minute_ts, Digest-auth?). A5 nieuruchomione (decyzja właściciela); Remote UI/ipps poza adapterem.
- **Weryfikacja live 2026-12-25 (wyłącznie GET, bez zmian konfiguracji):** Shelly Plug PM Gen3 widoczny w LAN przez mDNS `_shelly._tcp`; `S3PL-30116EU`, gen 3, fw `1.7.99-plugpmg3prod1` (dostępna stabilna `2.1.1`), `auth_en=false`, chmura rozłączona, Matter nieskonfigurowany (0 fabrics), RSSI ok. -64 dBm. Po podłączeniu drukarki w spoczynku: `PM1.GetStatus` → `apower` ok. 9–13 W (pierwszy odczyt 12,6 W, ponowny 9,3 W), 229,5 V, 0,086 A, 50 Hz, `aenergy.total` 1,063 Wh przy pierwszym odczycie (1,275 Wh przy ponownym). Odczyt lokalny działa bez chmury. Dowód surowy (gitignore, IP/MAC tylko lokalnie): `local-data/e4-shelly/2026-12-25-readonly-verification.json`. Faza 0/E4 i A5 nieuruchomione; brak sterowania przekaźnikiem.

## Źródła

- [taktekhq/canon-ij-maint](https://github.com/taktekhq/canon-ij-maint) · [Jesssullivan/canon-megatank-reset](https://github.com/Jesssullivan/canon-megatank-reset) · [field guide](https://github.com/Jesssullivan/canon-megatank-reset/blob/main/docs/research/canon-service-mode-field-guide.md)
- [leecher1337/pixma](https://github.com/leecher1337/pixma) · [pdrgds/pixma-rs](https://github.com/pdrgds/pixma-rs) · [alexgaoth/awesome-reverse-engineered](https://github.com/alexgaoth/awesome-reverse-engineered) · [Canon 25 projektów](https://awesome.alexgaoth.com/vendors/canon/)
- [Pwn2Own Canon MF644Cdw](https://doar-e.github.io/blog/2022/06/11/pwn2own-2021-canon-imageclass-mf644cdw-writeup/) · [rizinorg/cutter](https://github.com/rizinorg/cutter) · [RUB-NDS/PRET](https://github.com/RUB-NDS/PRET)
- [Service manual QY8-13EZ-000 (sdott-parts)](https://www.sdott-parts.com/canon-imageprograf-pro-1000-pro-500-service-and-parts-manual.html) · [DPReview service manual](https://www.dpreview.com/forums/threads/canon-imageprograf-pro-1000-service-manual-and-parts-manual.4711050/) · [Reddit service mode](https://www.reddit.com/r/printers/comments/1mncvd4/canon_pro1000_service_mode/)
- [Canon ART168115 panel](https://support.usa.canon.com/kb/s/article/ART168115) · [ART164218 firmware z panelu](https://support.usa.canon.com/kb/s/article/ART164218) · [ErrorCode PRO-1000 2114](https://ij.manual.canon/ij/webmanual/ErrorCode/PRO-1000%20series/SK/ERR/2114.html) · [1270](https://ij.manual.canon/ij/webmanual/ErrorCode/PRO-1000%20series/UK/ERR/1270.html)
- [REA case](https://github.com/songshikang0111/awesome-REA-cases/blob/main/cases/canon-pro-1000-firmware-emulation.md) · [droidzone/canong1000 PPD](https://github.com/droidzone/canong1000/blob/master/pixmag1000.ppd)

## 11. Sesja wznowiona 2026-12-22 (wieczór) — stan i nowe ustalenia

Subagenci (hierarchia modeli właściciela: Flash domyślnie / qwen3.8-max trudne / qwen4-max bardzo trudne): **F, T, M, ST zakończone; N w toku**. Szczegóły: `docs/ink-consumption-cleaning.md` §8e–8g, `docs/SESSION-HANDOFF.md`, raporty w `local-data/`.

### 11.1 Tor F — firmware (qwen4-max, ZAKOŃCZONE)
- Pełny obraz złożony i zweryfikowany: `firmware_image.bin` 98 159 568 B, sha256 MATCH; segmentacja = M bajt5 `seg_type` (`0xf0` zlib 5 rekordów adler OK, reszta STORED); hipoteza 78DA odrzucona numerycznie.
- 🔥 **IVEC `servicetype="counter"` @0x805e31 + `"pli"` @0x8068c9** — nowy kandydat odczytu liczników konserwacji przez sieć (tor S/N).
- Nowe liczniki NVRAM: `PlatenPumpCnt`↔s.442, `VWetLiquid`↔s.440, `CleaningDotcntLow`, `HkTotalAveDotcnt`, `Protect4/5IllegalCount/RetryFlag`, `PliCapCloseTime1–5`.
- Remote UI JS: `special_gett_agitation` (GETINFO=0 getter) / `special_sett_agitation` (SETINFO=0 setter). Szablon EEPROM `SYS_CLN_FRQ=#`/`TPAGE(TTL=#####)`.
- **Progi czasowe/objętości: interpretacja float NIEPOTWIERDZONA** — do parsowania z kodu ARM/Thumb (następny krok). Dowody: `lz/maintenance-dump.txt`, `maintenance-strings.md §6`, `lz/report.md (e)`.
- **F2 (qwen4-max, CMD-001):** format NVRAM ROZSTRZYGNIĘTY (name\0+pad+u16 id+tag 0x3d22, stride 28; konstruktor @0x74e25d, id→obj+0x18); **słownik bez wartości progów**; mapa id kompletna (AutoCleaningInterval=0xb28c). Fałszywe tropy wykluczone (720h/6500 = tabela lookup co 250; silnik = same nazwy). Narzędzie: LLVM objdump thr_dis.py. **Wartości liczbowe ZABLOKOWANE** (stripped Thumb, brak xrefów absolutnych ADR/MOVW+MOVT). Next: skan MOVW/MOVT → callerzy → CMP/stałe; SYS_CLN_FRQ przed 0x515499. Dowody: `lz/thresholds-report.md`, thr_nvram_recs.json, disasm-*.txt.
- **F3 (qwen4-max, ✅): wartości progów ZABLOKOWANE offline — dowodowy wynik negatywny.** Skan MOVW/MOVT całego obrazu (obie parzystości) = **0 immediate id konserwacji** (26 id) i 0 par stałych czasowych; literały u32=id tylko w strukturach danych (bez pól default). **Dostęp NVRAM zwirtualizowany** (rdzeń 0x7edaed = vtable+0x40 runtime singleton RAM; wrapper 0x83aa0d; remap 0x7d6f11 przez 3 tablice 12×u16) — defaulty inicjalizowane runtime, nie statyczne. **Mixed alignment** (regiony 0x74e/0x8d9/0x515/0x7d6/0x7ed odd-aligned +1 B po LZ; 0xa5/0x167 even) psuje cross-region xrefy. **Potwierdzone mechanizmy/ids EEPROM-print:** SYS_CLN_FRQ print @0x515469 czyta **1 bajt NVRAM id 0x588** (default nie w funkcji); TPAGE(TTL)=u16(0x604)+u16(0x642). Fałszywe tropy wykluczone: 900/3600=mDNS/LLQ retry, 1800/10800=BJNP network setup. **Wniosek: statyczne wartości progów nieosiągalne offline tą metodą (2 strategie wyczerpane); ścieżki dalej = (a) RE factory-init z kalibracją alignmentu, (b) żywy odczyt EEPROM/service mode (ids znane), (c) behawioralny E4.** Dowody: `lz/thresholds.json` (BLOCKED, confirmed_threshold_values=[]), thresholds-report.md §F3, disasm-f3-*.txt (11).
- **C1 (flash, ✅ częściowo): rdzeń ZAPISU NVRAM znaleziony = 0x7edab9** (vtable+0x44, singleton 0x20b09c00; klon read 0x7edaed). Write-wrappery 0x839a75/0x839b01/0x83a935; 6 callerów zapisu. **Skan xref (c1_xrefs.py): 🔥 klaster zapisów @0x4416fb–0x441dcf stride 0x36 = kandydat rutyny init fabrycznej**; 2076 literałów do blobA 0x554xxxx; stringi „factory" w regionie NVRAM. **Defaulty nadal NIEpotwierdzone** → C4 (flash) disasembluje klaster i ekstrahuje wartości. Dowody: thresholds-report.md §C1, disasm-c1-*.txt, c1_xrefs.json.
- **C2 (flash, ✅): precyzyjne negatywy struktur + mixed ISA.** Tabela float+id @0x1FB600 = **krzywa kalibracji f32** (monotoniczne biegi, nie pary {id,wartość}); blob 0x5548/0x5945 = **zmienne instancje flag** (A/B 66.7% zgodności, nie ROM defaultów); `00 00 3f f0`→0x3FF00000 **ODRZUCONE jako float** (647×, stałe pole maski 0xF03F0000 w rekordach descriptorowych); lista @0x2C3542D = sortowane id bez wartości. 🔥 **NOWY FAKT: obraz ma regiony ARM32-LE (mixed ISA)** obok Thumb (0xa5fc41/0xab5a80/0x707680/0x6e2930 pełne funkcje ARM shift+1) — skan F3 (Thumb-only) niepełny; xrefy u32 do 0x5945xxx = fałszywe słowa instrukcji ARM (ldreq). **Ścieżka offline-static wyczerpana (F3+C2); C4 (klaster init) = ostatni trop.** Dowody: thresholds-report.md §C2, disasm-c2-*.txt (~50).
- **C4 (flash, ✅): klaster @0x441xxx = NIE init-defaults** — seria małych funkcji „commit ustawień z payloadu" (dispatcher komend serwisowych 0x83bde1, tablica 0x10b–0x188, walidacja 0x83c1c3); **zero id konserwacji** (raw u16 LE/BE obie parzystości = 0 trafień); wartości z bufora callera (RAM 0xaexxxxxx), nie z tabeli defaultów; „factory" stringi = nazwy rekordów słownika (HeadhistoryLotnumberFactory 0x98a0 / AreaUnusedInFactoryInitializedFlag 0xb67c / HeepFactoryId 0xb890), 0 referencji z klastra. **Offline-static wyczerpane (F2/F3/C1/C2/C4).** C5 (ostatni trop): skan zapisów id słownika/factory-init flags (0xb67c/0xb644/0xb890) z kontekstem instrukcji + caller dispatchera. Dowody: thresholds-report.md §C4, disasm-c4-init.txt.
- **C5 (flash, ✅ NEGATYW zamykający): factory-init NIE zawiera defaultów.** Skan MOVW/MOVT factory-id (0xb67c/0xb644/0xb890/0x98a0) = 0; **builder schematu NVRAM 0x8d1401–0x8d5daf (849× bl 0x74e181, id 0xc–0x6c4) = rejestracja schematu BEZ wartości** (default z rekordu 0x7c1603, nie z kodu); 23 site'y movw #0x588 = 5 read/2 vtable/1 rejestracja/15 FP (0 zapisów stałej); dispatcher 0x83bde1 = router „ustawianie z hosta" (callery 0x43d0b7/0x43d109). **offline-static WYCZERPANE (F2/F3/C1/C2/C4/C5), bez C6.** Jedyna droga do wartości = ODCZYT ŻYWY. Dowody: thresholds-report.md §C5, disasm-c5-*.txt.

### 11.2 Tory T+M — manual bez tokenów + transkrypcje (ZAKOŃCZONE)
- **Narzędzia 0-tokenów:** PyMuPDF fitz 1.26.5 + Swift/Vision OCR on-device (confidence 1.00); 471/471 stron tekstowych; `fulltext-search/` (pages/, matrix-, supported-functions-, tools/ocr.swift, report.md, search-results.md).
- **Glossary PC/CT/CHOKE definitywnie NIE istnieje** (sweep 471 s.). **Progi 720h/96h/3120h NIE w manualu PRO-1000** (rodzina iPF, niepotwierdzona).
- Transkrypcje `docs/servicemanual/12–15` + appendix 09: EEPROM Information (s.416–419/429/437), Initial Ink Filling (s.426–427, ~20 vs 22 min, 8/16 blinks), Wetting Liquid Counter (s.440–441, %co 10%, >100%→5250), Platen Pump Counter (s.442–443, obroty rollera, **UI bez odczytu wartości**). s.414 kolumna PRO 100% zweryfikowana; Head Temp Sensor s.415 Y = błąd druku (3:1 N).
- Otwarte ❓ wymagają sprzętu/diffu: semantyka PC/CT/CHOKE, pole W=, skala IL, próg 6500/1720, objętość initial fill, fizyczna definicja wetting liquid.

### 11.3 Tor ST — Service Tool dostępność (qwen3.8-flash, ZAKOŃCZONE)
- **Definitywnie: tylko nieautoryzowane kopie poufnego narzędzia; brak wersji legalnej/oficjalnej/przetestowanej publicznie na PRO-1000.** Darmowo v4718 (shpgn GitHub hasło „1" + easyFIXS; od v4904 płatne); tanio eBay v6310 $6 (PRO-1000 listed)/v5610. ⚠️ Malware fakt: datvietcomputer VT 36/69; blacklista += datvietcomputer/i-downloadsoftwares/newreset; „KelvenBox"=branding printerguidera.
- **Brak read-only alternatywy dla liczników bez service mode** (sav-service-tool eeprom_save „missing"; print-lab/Pro300_tracker = MC/błędy, nie PC/CT).
- Rekomendacja: technik LFP/ASO (pewna) > eBay v6310/v5610 ~$6 (VM/hash/1 wersja=1 sesja) > gratis v4718 shpgn (nie v5103). Szczegóły: `service-tool-availability-report.md`, ink §8g.

### 11.4 Tor N — głęboki rekonesans sieciowy (qwen4-max, ✅ ZAKOŃCZONE 2026-12-22)
Mapa read-only + **testy kontroli dostępu well-formed** (wyjątek właściciela §0). Trop IVEC `servicetype="counter"` przekazany. Wyniki: `local-data/network-deep/` (probes/, fw-strings/; report.md/data-map.md/candidates-pending.md w przygotowaniu). **Brak anomalii urządzenia** (stan idle, odpowiedzi normalne).

**FAKTY zweryfikowane (dowody `probes/`):**
- 🔥 **SNMP UDP 161 OTWARTY i odpowiada** (community `public`, GET/GETNEXT) — **KOREKTA E1.3** (uznał SNMP zamknięty/filtrowany). sysUpTime ≈168 dni, hrPrinterStatus=idle; `prtMarkerLifeCount/PowerOnCount=0` (atrapy); supplies: 12 tuszy level=−2 (unknown), brak MC.
- 🔥 **OID `1.3.6.1.4.1.1602.1.5.1.6.*` = cache pełnych odpowiedzi IVEC XML BEZ auth:** GetStatusResponse `print` (12 tuszy z modelami PFI-1000, MC-20=80, kody błędów **1500 InkLow / 3250 MaintenanceCartridgeAlmostFull**, severity, `vcn:msi/hri/pdr`), GetStatusResponse `maintenance` (OK, jobinfo puste), GetCapabilityResponse `media` (product_id 10ED, 35 mediów + checksumy).
- **Remote UI:** bez sesji 14 getterów → `RW_SES_NG` (chronione); standardowa sesja SBID **BEZ hasła** → wszystkie gettery zwracają dane. **`g_password_enable=0` w publicznym `model.js`** (hasło admina nieustawione — fakt raportowany przez drukarkę, nie próba logowania).
- **Eksport pełnej historii jednym żądaniem:** `joblog_all.open` → auto-form → POST `joblog.open` z SBID → 200, 77 KB HTML.
- **Nowe gettery:** `ut_use_record_access_count.cgi` (flagi stanu), `get_job_status.cgi` (getJobState=2, getFirmUpState=1), `get_printer_status.cgi` (MFPUseState=0), `dummyGET.cgi` (RW_OK, debug istnieje); `ut_ink_long_life_info.cgi` → RW_NG (nieobsługiwany). Publiczne `/index.html` + `JS_MDL/model.js`: stan/sygnał/MC/AC bez auth.
- **`ut_get_use_record` potwierdzony bezużyteczny** (powtarzalne śmieci, PRODUCT_TOTAL=0).
- **IPP:** 106 atrybutów, **brak vendorowych liczników/czyszczeń**; Get-Jobs completed/not-completed → puste; device-id `CMD:NCCe,IVEC,URF; SOJ:BJNP2,BJNPe,CHMP; CID:CA_IVEC1TYPE5_IJP; STA:10`. **IPPS TLS fail (-9806) → abort po 2 próbach** (TCP 631 działa).
- **fw-strings (subagent flash, ✅):** 186 endpointów cgi; **IVEC-over-HTTP `/canon/ij/command2/port1`**; servicetype **`counter`/`pli`/`joblog`**; `ink_accumulated_info`/`total_sheets_a4` w GetStatus; liczniki konserwacji tylko NVRAM.
- **BJNP (częściowo zweryfikowane):** mDNS `_canon-bjnp1._tcp` → TCP 8611; **TCP 8611 otwiera się tylko po UDP discovery (~30 s)** — wyjaśnia RST; ramka 16 B, Get_Device_ID=0x30, discovery type 0x01/code 0x01.

**WYNIKI KOŃCOWE (report.md / data-map.md / candidates-pending.md gotowe; dowody probes/, rui-pages/, re-pips/, fw-strings/):**
- 🔥 **IVEC GetStatus `servicetype="counter"` → OK bez auth = SKUMULOWANE ZUŻYCIE** (NIE liczniki czyszczenia): `ink_accumulated_info` 12 kanałów (PM 68, R 69, C 70, PGY 68, MBK 75, PBK 70, B 70, CO 72, GY 70, Y 71, M 68, PC 67), `total_sheets_a4`=70, `medium_accumulated_info` area_square 21814/14329/8388. Semantyka jednostek = HIPOTEZA (ml od instalacji/resetu / ekwiwalent A4 / m²×10000), spójna z poziomami 10–20% i 47 zadaniami; walidacja przez naturalny diff.
- 🔥 **Liczniki czyszczenia (PC/CT/CHOKE/PlatenPumpCnt/CleaningDotcnt/Protect4/5/LastClnTime/AutoCleaningInterval) NIEDOSTĘPNE przez ŻADEN kanał sieciowy** (IPP/RUI/SNMP/IVEC counter/pli). Trop `counter` przetestowany → zużycie skumulowane, NIE konserwacja. → wyłącznie EEPROM/service mode (tor M).
- **BJNP/PIPS bez auth:** TCP 8611 po UDP Session_Start (zimny connect=RST); Get_Device_ID; GetStatus(joblog) range **1:47 bez TestAuthentication**; GetCapability(joblog) schema **26 pól, jednostki autorytatywne z drukarki**: `job_used_ink_*` unit=ml factor=1000, `job_used_area` unit=m2 factor=10000, width/height mm factor=100; max 10000 rekordów; auth_type=type1 (ogłaszany, niewymuszany). Rekordy PIPS: NO-GO teraz (zalew notyfikacji, abort po 2 porażkach); historia i tak z RUI.
- **Eksport historii:** `joblog.open` 47/47 wierszy (1 żądanie, 77 KB).
- **Kandydaci:** WSD GetJobHistory/GetPrinterElements (endpointy żyją, SOAP nietestowany); IVEC-over-HTTP CHMP `/canon/ij/command2/port1` (CommandType nieustalony → RE cnmpu2); Accounting Scheduled Acquisition (wysoka wartość E4); admin RUI (hasło nieustawione, nietestowano); USB; service mode EEPROM.
- **Go/no-go:** SNMP read GO (cache, nie live); BJNP counter GO warunkowe (diff semantyki); RUI session+joblog.open GO; PIPS records NO-GO teraz; WSD/CHMP KANDYDAT; IPPS NO-GO (TLS −9806); liczniki czyszczeń tylko service mode; A5 NIEURUCHOMIONE.
- **Wpływ sond:** ~600 zapytań read-only/~1 h, odstępy ≥0,5 s, stan idle, kolejka 0, brak nowych błędów; brak obserwacji fizycznej panelu (ograniczenie; przed A5 powtórzyć z obserwacją+Shelly). Subagent re-pips 2× fałszywy sukces → raport/skrypty odtworzone z evidence przez N (bez ponowień).

**⚠️ Nota bezpieczeństwa (dla właściciela):** `g_password_enable=0` = hasło admina Remote UI nieustawione; SNMP otwarty + cache IVEC bez auth = dane wewnętrzne dostępne w sieci lokalnej bez uwierzytelnienia. Rekomendacja: rozważyć ustawienie hasła admina / ograniczenie SNMP (zmiana konfiguracji = wyłączna decyzja właściciela, nie akcja agenta).

### 11.5 Następne kroki (priorytet; stan 2026-12-23)
1. ✅ N zakończone (mapa sieci; IVEC counter = zużycie skumulowane do walidacji naturalnym diffem; liczniki czyszczenia tylko EEPROM).
2. ✅ **Firmware offline-static WYCZERPANE (F2/F3/C1/C2/C4/C5)** — wartości progów NIE są statycznymi defaultami (factory-init = schemat bez wartości; dostęp runtime RAM vtable; mixed ISA). Mechanizm/ids rozwiązane. **Bez C6.**
3. 🔶 **DECYZJA ODŁOŻONA (właściciel 2026-12-22, „zastanowimy się później"): żywa sesja service-mode + nagranie USB** — jedyna potwierdzona droga do liczników czyszczenia (PC/CT/CHOKE) + progów. Native v4718 (Jotti-clean) w VM Win offline + kabel USB + USBPcap/usbmon → trwały open-source odczyt. ⚠️ Ryzyko niezerowej TRWAŁEJ blokady SD na FW 3.010 (reguła PeterBJ „stary tool→blokada"); mitigacje: 1 wersja=1 sesja, EEPROM Save pierwszy klik, abort 002/005/006, backup. **NIE uruchamiać bez jawnej decyzji właściciela.** Alternatywy: głębszy RE codec EncComm (niepewne, offline) lub E4 behawioralny (zero ryzyka, bez liczników). Szczegóły: §11.8, service-tool/protocol-re-report.md.
4. **E4 Shelly — stan 2026-12-25:** gniazdko podłączone do sieci i odczyt lokalny PM1 zweryfikowany read-only (patrz §10.11); do wykonania: review adaptera → integracja collector.append_events → Faza 0 24–48 h (obserwacja, bez przekaźnika, po decyzji właściciela); nowa MC-20 → zważyć bez opakowania; Accounting Scheduled Acquisition (47 rekordów, korelacja). A5 nieuruchomione.
5. **Bezpieczeństwo (decyzja właściciela):** hasło admina / ACL SNMP po badaniach (drukarka czytelna dla LAN).
6. **Synteza:** kiedy/ile tuszu na czyszczenia, progi, optymalizacja (cel projektu).

### 11.6 C3 — Service Tool: wersje, publiczny RE, DIY EEPROM, źródła (✅ zakończone; `service-tool-inspection-research.md`)
- **Tabela wersji Canon (dumpcraft/easyFIXS/SM):** v4.718 wprowadził Pro tab; **v4.720 USUNĄŁ Dump Save/Head Dump Save** (SM pinuje 4718); **v4.906 (09-2016, natywny 619 KB, darmowy) dodał ekskluzywne funkcje PRO-1000/500**. Wsparcie **MODELOWE** (błąd 005), nie firmware-oparte. v4718×FW 3.010: zero publicznych raportów (negatyw). Najlepszy darmowy kandydat = **natywny v4906** (SHA-256 `ff3314ed…`, publiczny Hybrid-Analysis scan); SM-canonic = v4718-native (MD5 `f7f02a18`, 615 936 B, Jotti clean).
- ⚠️ „v6310" z rynku = **v5302 + DRM DynSmartKey**; darmowe rary v6310 = świeże wirusy (2026) + „wyłącz AV" → blacklist +pangestupercetakan. Unikać repaków (Manalyzer v5306 Enigma Protector VT 17/67).
- **Publiczny PEŁNY RE Service Tool:** `Jesssullivan/canon-megatank-reset` ADR-0007 (v5103 MFC `CEEPROMDumpSave`/`CEEPROMHeadDumpSave`/`CEEPROMInfoDlg`), TOOLS.md + ~25 skryptów Ghidra do `TOOL0006V****.exe` (parse_dialogs→find_msgmap→decompile). Artefakty PE: Hybrid-Analysis (v4906), ProcessChecker (v4718 native).
- **DIY EEPROM read: dziś NIE publicznie.** megatank `eeprom.py` `EEPROM_READ_CMD=None` (issue #39); sav-service-tool `eeprom_save: missing`. Przenaszalne: EP0 **0x41/0xC1** (usbprint.sys, model-agnostyczny), **PID serwisowy 04a9:12fe** (HIPOTEZA, G6020/TS3340), handshake **0x81/0x82/0x85/0x86**, commit przy power-off. Do RE: service-PID+descriptory → operandy Save poz.15/19 → codec. **Strategia: nagrać USBPcap/usbmon podczas JEDNEJ sesji read-only → trwały open-source odczyt** (sesja service-mode = decyzja właściciela później).
- **Nowe źródła progów:** argyllcms II-2023 (Panagiotis Markolefas, PRO-1000 FW 3.010): 4,5 roku ≈ 3200 ml / 5,5 MC-20 ⇒ ~50/50 druk:konserwacja, duży cykl co 5–8 mies. (20–40 min), MC-20 300–350 ml. Luminous 117644 (waste-vs-pauza: 6h→0,9 g, ≥3d→3,17 g; rekord 90 ml; parowanie MC ~32 g/5 mies.).
- **Publiczny dump EEPROM PRO-1000: NIE istnieje.** Jedyne publiczne „dane pamięci" = fragmenty chipu MC-20 (CopyTechNet I2C 2 KB; fineartprinter: **WE-pin zewastrowany = zapis zablokowany sprzętowo, poziom MC liczony firmware'owo per ID chipa**). DPReview bez Wayback; vlab.su za challenge.
- D1/D2 przekierowani na natywny v4906 (preferowany) / v4718-native; metodologia canon-megatank-reset.

### 11.7 S2 + D1 — głębokie źródła, pobranie i triage Service Tool (✅; `deep-source-search.md`, `service-tool/triage-report.md`)
**S2 (źródła):**
- 🔥 **PK 17594 (PRO-10S, IV 2026, PeterBJ):** drugi udokumentowany EEPROM Save na rodzinie PRO (v6310); pełny eksport pól; mechanika blokady (znacznik „SD" w EEPROM, clip SPI S-25A320A 4 KB, dane bit-reversed); **nowa reguła: zbyt stary tool na nowszym modelu trwale blokuje service mode**; combo: puszczać [Stop] PRZED [ON].
- 🔥 **Legenda EEPROM PIXMA** (Google Doc via schematic-expert): **PC = licznik purgingów** (podliczniki M/R/T/D/C), **CT = wymiany zbiorników**, **CH = heady** → **KOREKTA hipotezy: CT ≠ liczniki czyszczeń; kandydat PC (T=timer?)**. Dla PRO-1000 HIPOTEZA do walidacji diffem.
- 🔥 **GitHub `discorev/printtally`:** odwrócony IVEC przez HTTPS (auth/deszyfrowanie/ink-status) dla imagePROGRAF (PRO-1100 testowany) — gotowy materiał do sond LAN przed zakupem toola.
- **Copytechnet 160810:** jedyne publiczne „zrzuty EEPROM PRO-1000" = hex-dumpy chipa MC-20 (I2C 2 KB, 3 stany, offsety 0x18/0x23).
- Chomikuj ×2 (v4718 wrapper hasło „easypass"; v5103 native), mediafire v6210, mega 682 KB, Telegram, easyFIXS per-wersja Drive ID, elektroda.pl. in.canon hostuje „Service tool" ale SKANERY (DR-C300/G2), nie drukarki.
- **Pełny dump service-EEPROM PRO-1000 + ramki USB: NIEpublikowane** (rzetelny negatyw, 4 metody). Blacklista += aww255/i-loadzone/softwarecrackguru/busi.net/ajapareporter/pintudasxafd/resetter.link.
**D1 (pobranie+triage, zero uruchomień):**
- Pobrane+zweryfikowane: **natywny TOOL0006V4718.exe 615 936 B, MD5 f7f02a18, Jotti 0/13 clean** (wykarwidowany z wrappera shpgn SHA-256 cd487e10); v4906 (SHA-256 ff3314ed) = **chińska nakładka SIPToolsLite** (QQ1285409208, UI pisania S/N).
- **KOREKTA C3: v4718-native JUŻ ma funkcje PRO-1000** (CEEPROMDumpSave/HeadDumpSave/InfoDlg, modele PRO-500/1000/10/1); delta v4906 = tylko +CPSHeadInfoSave. **Główny cel RE = v4718-native.**
- Wrapper = MFC6-dropper (WinExec→temp); „KelvenBox" = 19× AdjProgKelven.exe (repaki PIXMA). Natywny: Canon Inc. Service Mode Tool 4.718, VS2005 2015-07-23, PDB SrvModeCmd.
- **Transport USB = usbscan.sys (`\\.\Usbscan%d`)** przez SETUPAPI + DeviceIoControl (nie WinUSB/libusb); VID/PID = tablica binarna .rdata.
- D2 (głęboki RE) przekierowany na v4718-native: PID service-mode PRO-1000 z .rdata + handler OnBnClickedDmpSaveBtnP → ramki 0x41/0xC1; metodologia canon-megatank-reset Ghidra.

### 11.8 D2 — głęboki RE protokołu Service Tool (✅; `service-tool/protocol-re-report.md`, disasm-st-native4718.txt 142k linii)
- **Transport USB (FAKTY):** discovery GUID `{28D78FAD-5A12-11D1-AE5B-0000F803A8C2}` → **usbscan.sys** (`\\.\Usbscan%d`), overlapped I/O; identyfikacja modelu **IEEE-1284 (MDL:)**, **BRAK tabeli VID/PID** (service-PID 04a9:12fe = hipoteza megatank, tool nie używa). 3 prymitywy: IOCTL 0x0016000C (odbiór), ramka 3-B `[cmd][arg_hi][arg_lo]` (WriteFile ≥33 B), vendor EP0 IOCTL 0x80002024 bmRequestType 0xC0/0x40 (device-recipient).
- **Dispatcher komend 0x40A040 (SrvModeCmd):** przycisk → deskryptor 4-B `[b0,b1,b2,CMD]` → comm vtable[0x44=send]. **Dump Save id1123 = descr `[00 02 01 3A]`**; EEPROM Save handler 0x40BA30 (.txt).
- 🔒 **BARIERA: EncComm/EncDBCmd/EncDBFnc/Cert — szyfrowana baza komend + komunikacja (codec własny, CryptoAPI tylko MD5).** Wire-ramki EEPROM Save NIE odtworzone (nie zgadujemy). **DIY read-only zablokowane krypto.**
- **Modele/FW:** v4718-native ma PRO-1000/500/10/1; **brak bramkowania FW** (model-based, IEEE-1284); akceptacja FW 3.010 po stronie drukarki = niewiadoma (ryzyko „stary tool→blokada SD" PeterBJ).
- **Mapa read/write:** READ = EEPROM Save 1093/1036 (0x40BA30), Dump Save 1123, Head Dump 1118, Color Calib 1120, Media 1122. WRITE/RISKY = Ink Filling 1114, Set Time 1116, User Cleaning OFF 2000, User Param Reset 1086, Set-y (Wetting/Platen Pump/Absorber), Alignment, Ink Removing 1149, **Write S/N 1149 (Main tab — uwaga!)**, PRINT 1075–1084.
- **Bezpieczeństwo:** native v4718/v4906/v5103 **ZERO importów sieciowych** (brak homephone); wrapper = chiński repackage (niezaufany, używać tylko native Jotti-clean). CreateProcessA obecny (niskie ryzyko, sandbox).
- **Rekomendacja (spójna C3/S2): nie reimplementować Toola — nagrać USBPcap/usbmon podczas JEDNEJ sesji read-only z native v4718** (VM Win offline, 1 wersja=1 sesja, EEPROM Save pierwszy, abort 002/005/006) → trwały open-source odczyt. **Decyzja właściciela** (ryzyko blokada SD na FW 3.010 niezerowe). Opcjonalny głębszy RE: codec EncComm (vtable[0x44], EMBU/LCPP, tablica @0x46F8DC).
