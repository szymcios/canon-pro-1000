# E1 — wstępna inwentaryzacja danych: Remote UI i IPP

Data: 2026-12-22  
Status: **E1.1 wykonane (pełne menu i odczyty Remote UI); E1.2 wykonane (pojedynczy pełny odczyt IPP); E1.4 wykonane (eksport i korelacja 14/14; magazyn Accounting Manager niekompletny); E1.3 zablokowane (SNMP niedostępny); E1.5 wykonane (obserwacja właściciela: pojedyncze zapytanie IPP nie wybudziło ekranu ani dźwięku); E1.6 wykonane**
Dokument nadrzędny: [plan projektu](../README.md) · [plan wykonawczy E0–E1](plan-e0-e1.md).

Zakres: wyłącznie odczyt z głównej sieci. Do przeglądu menu i odczytów użyto standardowej sesji Remote UI w trybie użytkownika zarządzającego, bez podawania lub zapisywania haseł; sesja została wylogowana. Nie zmieniano ustawień drukarki, nie wysłano zadania druku ani nie uruchomiono czyszczenia. Surowe odpowiedzi (zawierające adresy, nazwy dokumentów i identyfikatory) pozostały lokalnie poza repozytorium; poniżej wyłącznie zanonimizowane metadane i odczyty.

## E1.1 — Remote UI

### Dostępność

- `http://<adres>/` przekierowuje na `index.html`; publiczny ekran statusu odpowiada `HTTP 200 OK` (serwer `KS_HTTP/1.0`, nagłówek Canona).
- Brama logowania (`rui/logon_manager.html`) działa przez HTTPS i przekierowuje do standardowej sesji Remote UI. Menu i ekrany po zalogowaniu zidentyfikowano statycznie oraz odczytano wyłącznie getterami `GETINFO=0`; nie wywoływano setterów ani akcji zadaniowych.
- Wersja zasobów Remote UI w adresach skryptów: `3.010-10ED-016` (spójna z firmware `3.010` z IPP).

### Wykryte ekrany publiczne

| Ekran / element | Dostępność | Pola i przyciski | Stan obecny |
|---|---|---|---|
| Printer status (ekran główny, `Screen_1000`) | Publiczny | Stan drukarki, szacunkowe poziomy 12 tuszy, użycie kasety konserwacyjnej MC, siła sygnału, jakość łącza, przyciski: `Ink number`, `Order my ink now`, `Details...`, `Manual (Online)`, `Log on` | Odczytany |
| Ekran logowania / Menu (`Screen_1020`, logon_manager) | Sesja HTTPS | `Menu`, `Standard user mode`, `Administrator mode`, ewentualne hasło, `Log on`, `Manual (Online)`, ekran certyfikatu | Odczytany i użyty do przeglądu menu |
| Szczegóły błędu (`Screen_4011`) | Tylko przy błędzie | `Details`, `Support Code`, `Troubleshooting`, `Support` | Nieaktywny (brak błędu) |
| Ekran certyfikatu (`Screen_1100` / `PAGE_CERT`) | Warunkowy | Informacje o certyfikacie i przycisk pobrania | Nie wywoływany |

### Odczyt ekranu statusu (publiczny)

| Pole | Odczyt |
|---|---|
| Komunikat stanu | `Ready to print.` |
| Interfejs | Wireless LAN (`LAN_IF_WIRELESS`) |
| Siła sygnału | 60% |
| Jakość łącza | 70% |
| Zasilanie | AC (`AC_ON`; brak pola baterii) |
| Błąd / Support Code | Brak aktywnego błędu (`g_bst_st = 0`, `g_prndoc = 0`) |
| Poziom tuszu | Patrz tabela poniżej |
| Użycie kasety MC | 80%, oznaczone ostrzeżeniem (`Lv080`, `CartridgeMess LwInk`) |

Poziomy 12 tuszy z Remote UI (mapowanie kanałów wg skryptu modelu; poziomy szacunkowe, zaokrąglone do 10%):

| Kanał | Poziom | Ostrzeżenie UI |
|---|---:|---|
| PM | 10% | tak |
| R | 10% | tak |
| C | 10% | tak |
| PGY | 10% | tak |
| MBK | 10% | tak |
| PBK | 10% | tak |
| B | 10% | tak |
| CO | 10% | tak |
| GY | 10% | tak |
| Y | 10% | tak |
| M | 10% | tak |
| PC | 20% | nie |

Uwaga: ekran statusu prezentuje poziomy zgrubnie (klasy 10%); nie są to wartości ml ani dokładne pomiary. Alert „low ink” dla 11 kanałów oraz ostrzeżenie MC są zgodne z `printer-state-reasons` z IPP.

### Menu po zalogowaniu — struktura ekranów

| Menu główne | Ekrany potomne i pola |
|---|---|
| Printer status | Publiczny ekran statusu (powyżej) oraz ekran szczegółów błędu |
| Utilities | Print nozzle check pattern; Cleaning; Deep cleaning; System cleaning; Auto head alignment — zidentyfikowane jako akcje, żadna nie została uruchomiona |
| Device settings | Quiet setting; Energy saving settings; Print settings (`Prevent paper abrasion`, `Magnification level for borderless`, `Cassette 1`/`Cassette 2` offset); Custom settings (`Detect paper setting mismatch`, `URL for [Order my ink now]`); Print advanced paper settings |
| AirPrint settings | Bonjour service name, Printer location, Location information, latitude/longitude/altitude, Enable AirPrint |
| Web service connection setup | Google Cloud Print setup; IJ Cloud Printing Center setup |
| Job management | Display job history (lista i szczegóły zadania); Print job history (akcja; nie uruchamiana) |
| Security | Administrator password setting; Standard user mode settings; Operation restrictions; SSL/TLS settings; IEEE802.1X settings |
| System info and LAN settings | Confirm system information; LAN settings → Change LAN, Direct connection settings, Confirm LAN settings (`Display LAN details`, `Print LAN details`), Other settings (printer name, IPv4, DNS, proxy/user authentication, IPv6, IPsec, WSD, Bonjour, SNMPv1/v3, print protocols, intermittent reception, reset LAN settings); Error history |
| Firmware update | Sprawdzenie/aktualizacja firmware — zidentyfikowane, nie uruchamiane |
| Language selection | Lista języków interfejsu |

### Odczyt wybranych ekranów (tylko odczyt)

Wszystkie poniższe wartości pochodzą z getterów `GETINFO=0` wywołanych w ramach standardowej sesji Remote UI; identyfikatory (numery seryjne, adresy MAC, adresy IP, nazwa SSID, nazwy dokumentów i użytkowników) zostały celowo pominięte.

| Ekran / źródło | Pola i zaobserwowane wartości |
|---|---|
| Confirm system information (`sysinfo_data.cgi`) | `ROM_VER = 3.010`; pola `PRINTER_NAME`, `SERIAL_NUM`, `MAC_ADD_WIRELESS`, `MAC_ADD_WIRED` obecne (wartości pominięte); `BST_STATE = 0`, `WARNING_ID = NO_ERR` |
| Confirm LAN settings (`get_lan_setting_info.cgi`) | `CONNECT_TYPE = WIRELESS_IPV4V6`, `COM_MODE = INFRA`, `LAN_SECURITY = WPA2_AES`, `IPSEC = INACTIVE`, `SIGNAL_STRENGTH = 59`, `LINK_QUALITY = 66`, `TRANSMISSION = 58.5` Mbps; pola IPv4/IPv6/MAC/SSID obecne (wartości pominięte) |
| Job history, strona 1 (`job_log_data.cgi`, `JOB_LOG_NUM=0`) | `JOBLOG_TOAL = 47`, `JOBLOG_GET_NUM = 10`, `JOBLOG_START_NUM = 0`; 10 widocznych zadań ma `STATUS = OK`; zakres dat 23/09/2026–24/11/2026; media `Matte` (A3) i `Pro Luster` (A5); `TOTAL_INK` 0.386–1.605 ml; obecne pola 12 kolorów (`InkPmz`, `InkRed`, `InkCia`, `InkPgy`, `InkMbk`, `InkPbk`, `InkBlu`, `InkCop`, `InkGry`, `InkYel`, `InkMaz`, `InkPci`) oraz `USED_AREA`; pola `DOC` i `USER` obecne, wartości pominięte. Odczytano tylko pierwszą stronę; kolejne strony i pełna analiza należą do E1.4 |
| Error history (`err_log_data.cgi`) | 5 wpisów: `2114`, `1250`, `1270`, `2114`, `1000` (kody bez interpretacji; odpowiedź nie zawiera znaczników czasu) |
| Device settings (`ut_data.cgi`, `machininfo_data.cgi`) | `SILENT_MODE = OFF`; `ST_TIME = 21:00`, `END_TIME = 07:00`; `POWER_SAVE_OFF = 0`, `POWER_SAVE_TIME = 0`, `POWER_SAVE_ON = 0`; `PAPER_GAP = 0`; `AUTO_AGITATION = 0`; `DETECT_PAPER_WIDTH = 1`; `DRY_LEVEL = 3`; `LEFT_MARGIN_CA1 = 0` (wartości tylko odczytane, bez interpretacji i zmian) |
| Bonjour (`lan_bonjour_data.cgi`) | `BON_MODE = ENABLE` |
| Printer status (`prninfo_data.cgi`) | Zgodny z ekranem publicznym: `INKREST*`, `CARTRIDGE_REST = 8,1`, `INK_EMPTY_FLG = -1`, `BST_STATE = 0`, `PRNDOC = 0`, `BATTERYREST = AC_ON`, `MODE = NORMAL` |
| Use record (`ut_get_use_record.cgi`) | Zwraca pola liczników produktu/kopii/faksu/skanowania, ale wartości są niespójne (np. `PRODUCT_TOTAL = 0` przy niezerowych polach koloru i papieru; wartości rzędu 10^9) — nie traktować jako wiarygodnych liczników stron; wymaga weryfikacji w E1.4 |

Wnioski z E1.1: Remote UI udostępnia pełną strukturę menu ustawień oraz odczyt historii zadań z rozbiciem na 12 kolorów i `TOTAL_INK`; nie ma natomiast ekranu z licznikiem czyszczeń ani ustawieniem częstotliwości czyszczenia systemowego. Akcje czyszczenia i kalibracji są dostępne wyłącznie jako przyciski wykonawcze — nie były uruchamiane.

## E1.2 — IPP `Get-Printer-Attributes`

- Jedno zapytanie `Get-Printer-Attributes` (z `requested-attributes=all`) do usługi IPP drukarki zwróciło `successful-ok`; odpowiedź ok. 44 KB i 104 nazwy atrybutów (w tym nagłówki). Zadania druku nie wysłano.
- Dostępne URI usługi (bez ujawniania hosta): `ipp://<adres>/ipp/print` oraz `ipps://<adres>/ipp/print`; uwierzytelnianie `none` dla obu.
- Zidentyfikowany model i firmware: `Canon PRO-1000 series`, nazwa IPP `PRO-1000 series`, firmware `3.010` (`printer-firmware-name`, `printer-firmware-string-version`, `printer-firmware-version`, `printer-device-id`).

### Stan urządzenia

| Atrybut | Wartość |
|---|---|
| `printer-state` | `idle` |
| `printer-state-reasons` | `marker-supply-low-warning`, `marker-waste-almost-full-warning` |
| `printer-is-accepting-jobs` | `true` |
| `queued-job-count` | `0` |
| `printer-up-time` | 14 781 730 s (odczyt chwili; nie interpretować jako licznika pracy) |
| `ipp-versions-supported` | `1.1`, `2.0` |
| `ipp-features-supported` | `airprint-1.8` |
| `mopria-certified` | `2.0` |
| `color-supported` | `true` |
| `printer-resolution-supported` / default | `600dpi` |
| `sides-supported` / default | `one-sided` |
| `pages-per-minute` / kolor | `1` / `1` |
| `document-format-supported` | `application/octet-stream`, `image/jpeg`, `image/urf`, `image/pwg-raster` |
| `media-default` | `iso_a4_210x297mm` |
| `media-ready` | `iso_a4_210x297mm` (dwa wpisy) |
| `media-type-supported` | `stationery`, `photographic` |
| `media-source-supported` | `auto`, `top`, `by-pass-tray` |
| `printer-make-and-model` / `printer-info` / DNS-SD | `Canon PRO-1000 series` |

Obsługiwane operacje IPP obejmują m.in. `Get-Printer-Attributes`, `Get-Jobs`, `Get-Job-Attributes`, `Identify-Printer` (akcja `flash`), a także operacje druku. Nie wywoływano `Get-Jobs` ani innych operacji poza pojedynczym `Get-Printer-Attributes`.

### Markery (12 tuszy + kaseta MC)

| Marker | Typ | Poziom | Low | High |
|---|---|---:|---:|---:|
| PM | ink-cartridge | 10 | 15 | 100 |
| R | ink-cartridge | 10 | 15 | 100 |
| C | ink-cartridge | 10 | 15 | 100 |
| PGY | ink-cartridge | 10 | 15 | 100 |
| MBK | ink-cartridge | 10 | 15 | 100 |
| PBK | ink-cartridge | 10 | 15 | 100 |
| B | ink-cartridge | 10 | 15 | 100 |
| CO | ink-cartridge | 10 | 15 | 100 |
| GY | ink-cartridge | 10 | 15 | 100 |
| Y | ink-cartridge | 10 | 15 | 100 |
| M | ink-cartridge | 10 | 15 | 100 |
| PC | ink-cartridge | 20 | 15 | 100 |
| MC | waste-ink | 80 | 0 | 80 |

Wartości `marker-levels` są spójne z Remote UI: 11 kanałów na 10% (poniżej progu 15% → ostrzeżenie), PC na 20%, MC na 80/80 → ostrzeżenie o prawie pełnej kasecie. Semantykę „poziomu” MC (zużycie vs pozostała pojemność) należy potwierdzić w E1.4/E1.5; ostrzeżenie IPP jednoznacznie wskazuje na zapełnianie.

### Czego IPP nie udostępnia

W odpowiedzi `Get-Printer-Attributes` nie ma jawnych pól dotyczących:

- liczników czyszczenia (zwykłego, deep, system cleaning) i historii konserwacji,
- ustawień automatycznej konserwacji / częstotliwości czyszczenia systemowego,
- liczników stron, wydruków lub zużycia tuszu w historii,
- numeru seryjnego ani nazwy dokumentów (celowo pomijane w repozytorium),
- statusu fizycznego zakończenia zadania (jest tylko stan kolejki/urządzenia).

Dostępne są jedynie bieżące poziomy markerów, stan urządzenia, konfiguracja mediów i możliwości druku. Historia zadań i ewentualne estymaty zużycia wymagają odrębnego źródła (Accounting Manager, Remote UI po logowaniu, dziennik lokalny/SNMP jeśli kiedyś dostępny).

## E1.4 — Historia zadań i Canon Accounting Manager

### Pełny odczyt historii zadań z Remote UI

Pobrano wszystkie strony historii przez `job_log_data.cgi` (`GETINFO=0&JOB_LOG_NUM=0,10,20,30,40`; strona 50 zwraca ponownie ostatnie 7 wpisów, co potwierdza brak dalszych danych). Łącznie: **47 unikalnych wpisów** (każdy wpis ma identyczny zestaw 25 pól). Odczyt był wyłącznie GETINFO; sesja została wylogowana.

Pola jednego wpisu: `START_TIME`, `END_TIME`, `STATUS`, `MEDIA_TYPE`, `MEDIA_TYPE_VALID`, `MEDIA_SIZE`, `MEDIA_FORM`, `QUALITY`, `COMP_IMPRESSION`, `USED_AREA`, `TOTAL_INK` oraz 12 pól kolorów (`InkPmz`, `InkRed`, `InkCia`, `InkPgy`, `InkMbk`, `InkPbk`, `InkBlu`, `InkCop`, `InkGry`, `InkYel`, `InkMaz`, `InkPci`); ponadto `DOC` i `USER` (wartości pominięte w repozytorium).

| Miara | Wartość |
|---|---|
| Liczba wpisów | 47 (37 `OK`, 10 `CANCEL`) |
| Zakres czasu | 01/07/2026 16:06:26 – 24/11/2026 22:12:17 |
| Statusy anulowane | 10 wpisów z `TOTAL_INK = 0`; `USED_AREA` łącznie 2492 (max 623) — nie zakładać braku zużycia papieru/przygotowania |
| Statusy OK | 37 wpisów; `TOTAL_INK` łącznie 27,046 ml; min 0,161 ml, max 2,658 ml, średnio 0,731 ml |
| Media × rozmiar | Matte A4 17, Pro Luster A5 15, Pro Luster A4 7, Matte A3 3, Matte A2 3, Pro Luster A2 2 |
| Jakość (kody) | `2` — 25 wpisów, `3` — 22 wpisy (znaczenie kodów do potwierdzenia) |
| Miesiące | 2026-07: 33 zadania (24 OK, 17,795 ml); 2026-08: 4 (3 OK, 2,034 ml); 2026-09: 7 (7 OK, 2,904 ml); 2026-11: 3 (3 OK, 4,313 ml) |
| `USED_AREA` dla OK | min 310, max 2494, suma 27 087 |
| Anulowane daty | 01/07/2026–21/08/2026 |

Sumy zużycia kolorów w 47 wpisach (`TOTAL_INK` = suma pól kolorów dla każdego wpisu; maks. różnica 0,000):

| Pole | Suma [ml] | Pole | Suma [ml] |
|---|---:|---|---:|
| `InkPmz` (PM) | 1,412 | `InkPbk` (PBK) | 1,752 |
| `InkRed` (R) | 1,196 | `InkBlu` (B) | 1,743 |
| `InkCia` (C) | 1,995 | `InkCop` (CO) | 3,969 |
| `InkPgy` (PGY) | 1,640 | `InkGry` (GY) | 2,709 |
| `InkMbk` (MBK) | 5,570 | `InkYel` (Y) | 3,251 |
| `InkPci` (PC) | 0,849 | `InkMaz` (M) | 0,960 |

Retencja: zaobserwowano 47 wpisów od 01/07/2026 do 24/11/2026; brak dowodu na automatyczne usuwanie starszych wpisów ani na limit pojemności. Pełna historia jest dostępna w Remote UI po zalogowaniu; nie ma osobnego ekranu czyszczeń.

### Canon Accounting Manager

- Aplikacja jest zainstalowana lokalnie (Canon Utilities → Accounting Manager, wersja `1.6.7`); posiada istniejący lokalny magazyn job log (`joblog/*.jld`, `fieldSetList`, `joblogDbSet`) oraz plik ustawień użytkownika z konfiguracją kolumn. Nie uruchamiano aplikacji, nie eksportowano danych i nie zmieniano konfiguracji.
- Funkcje potwierdzone w zasobach aplikacji: `Export…`, `Import…`, `Job Log Management` (eksport/import/przenoszenie/usuwanie), filtrowanie job logów, `Scheduled Acquisition` (zaplanowane pobieranie job logów), `Scheduled Export of Cost Data`, `CSV Settings`, `All Periods` i wybór okresu.
- Dostępne kolumny pól (z konfiguracji): Document Name, Account ID, Owner, Printer Name, Print Job Start Time, Print Time, Printing Results, Media Type, Printer Paper Size, Ink Consumed [ml], Paper Consumed [square meter], Paper Width/Height [cm], Cost, koszty jednostkowe, kolory tuszu i in.
- Możliwość korelacji: Remote UI i Accounting Manager opisują te same zadania (czas startu/końca, status, medium, rozmiar, `TOTAL_INK`/zużycie na kolory); Accounting Manager dodaje m.in. papier w m², koszty, Account ID i jednostki kosztów. Klucz korelacji: `START_TIME` + `END_TIME` + medium + `TOTAL_INK` (do potwierdzenia po eksporcie CSV przez właściciela).
- Eksport Accounting Manager (2026-12-22): po nadaniu uprawnień Accessibility wykonano eksport przez GUI (File → Job Cost → Export Job Cost Data..., wszystkie 14 zapisanych zadań zaznaczonych wielokrotnie) do lokalnego pliku `local-data/accounting-manager-export-all.csv` (43 kolumny, UTF-8 z BOM, separator przecinek; plik poza repozytorium). W oknie aplikacji i w eksporcie jest 14 zadań z 01/07/2026 (zakres czasu 15:06–23:10 wg aplikacji), podczas gdy Remote UI zawiera 47 zadań z zakresu 01/07/2026–24/11/2026.
- Porównanie 1:1: wszystkie 14 wierszy Accounting Manager pasują do wpisów Remote UI (14/14) po korekcie czasu startu o +1 h (aplikacja pokazuje czas o godzinę wcześniej niż Remote UI); statusy `Complete` ↔ `OK` (7) i `Canceled` ↔ `CANCEL` (7); media `Matte Photo Paper` ↔ `Matte` i `Photo Paper Pro Luster` ↔ `Pro Luster`; rozmiary A4/A5 zgodne; `Ink Consumed [ml]` = `TOTAL_INK` (łącznie 3,867 ml dla tych 14 zadań), koszt łączny w eksporcie 18,353 (jednostka waluty nieoznaczona). Brakuje 33 zadań z Remote UI (10 z 01–02/07/2026 i wszystkie późniejsze), ponieważ lokalny magazyn Accounting Manager jest nieaktualny, a drukarka jest w nim zarejestrowana przez USB.
- Kolumny eksportu Accounting Manager (43): `Cost`, `Printer Name`, `Account ID`, `Document Name`, `Owner`, `Print Job Start Time`, `Print Time`, `Printing Results`, `Media Type`, `Printer Paper Size`, `job_data_size_width`, `job_data_size_height`, `Pages`, `Paper Consumed [square meter]`, `Print Quality`, `Ink Consumption Details(...)` dla 12 kolorów, `Ink Consumed [ml]`, `Paper Cost`, `Total Ink Cost`, `Ink Cost Details(...)` dla 12 kolorów, `Total of Other Costs`. Wartości `Document Name`/`Owner`/`Account ID` z eksportu lokalnego nie są kopiowane do repozytorium.
- Pełny bieżący CSV z Remote UI (47 zadań) jest dostępny lokalnie z `scripts/read_printer.py` w `local-data/jobs-*.csv`. Do pełnego eksportu z Accounting Manager trzeba w aplikacji ponownie podłączyć/pobrać logi z sieciowej drukarki (poza zakresem tej próby).
- Koszt tuszu w skrypcie (od 2026-12-22): domyślnie przyjęto **235 zł brutto za 80 ml** (2,9375 zł/ml, jednolicie dla wszystkich kolorów). Skrypt dopisuje do każdego zadania kolumnę `COST_PLN_GROSS` oraz podsumowania `ok_total_cost_pln_gross`, `ok_cost_by_field_pln_gross` i koszt miesięczny. Dla 37 zadań `OK` (27,046 ml) daje to **79,4475 zł brutto** — wyłącznie tusz, bez papieru, energii i kasety MC. Wartości można nadpisać opcjami `--ink-price-gross-pln` i `--ink-tank-ml`.

## E1.5 — ocena wpływu pojedynczego zapytania (wykonane)

Data: 2026-12-22. Zakres: jedno zapytanie `Get-Printer-Attributes` przez `ipptool` (limit czasu 8 s), bez pętli, bez pełnego skryptu historii zadań i bez żadnych operacji zmieniających stan. Zanonimizowany wynik zapisano lokalnie poza repozytorium (`local-data/e1-5-single-read-*.json`).

| Miara | Wynik |
|---|---|
| Czas rozpoczęcia (UTC) | 14:16:42 (15:16:42 CET) |
| Status IPP | `successful-ok` |
| Czas odpowiedzi | 975 ms |
| Stan / przyczyny | `idle`; `marker-supply-low-warning`, `marker-waste-almost-full-warning` — bez zmian względem poprzedniego odczytu |
| Kolejka | `printer-is-accepting-jobs = true`, `queued-job-count = 0` |
| `printer-up-time` | 14 784 063 s; wzrost o 154 s od poprzedniego odczytu (14 783 909 s) |
| Czas od poprzedniego pełnego odczytu | 154 s (poprzedni odczyt: 14:14:08 UTC) |
| Firmware | `3.010` |

Interpretacja: pojedyncze zapytanie nie zmieniło raportowanego stanu IPP ani ostrzeżeń, nie trafiło do kolejki i nie zresetowało licznika `printer-up-time` (wzrost zgodny z czasem zegarowym). **Nie jest to dowód braku wybudzenia urządzenia:** IPP nie udostępnia pola stanu czuwania/uśpienia ani poboru mocy, na hoście nie skonfigurowano miernika energii ani Home Assistant, a agent nie obserwował fizycznie panelu/LED. Dodatkowo od poprzedniego pełnego odczytu (wiele żądań) minęło tylko 154 s, więc nie był to w pełni odizolowany długi okres naturalnego czuwania — mimo że ostatnie zarejestrowane zadanie wydruku pochodzi z 24/11/2026.

Status po pierwszym odczycie bez obserwacji (15:16:42 CET): **częściowy** — brakowało obiektywnego sygnału czuwania. Poniższy test z obserwacją właściciela domyka E1.5.

### Obserwacja naturalnego czuwania przy pojedynczym zapytaniu (2026-12-22, 15:46:33 CET)

Protokół z obopólnym potwierdzeniem gotowości: właściciel potwierdził gotowość i był przy drukarce w naturalnym czuwaniu; po sygnale START odczekano 75 s bez żadnych zapytań; o 15:46:33 CET wysłano z NAS dokładnie jedno zapytanie IPP `Get-Printer-Attributes` (bez pętli, bez Remote UI, bez zadania druku); właściciel obserwował panel/LED i dźwięk przez ok. 20 s.

| Miara | Wynik |
|---|---|
| Czas zapytania (UTC) | 14:46:33 (15:46:33 CET) |
| Liczba zapytań | 1 |
| Status IPP / HTTP | `successful-ok` / HTTP 200 |
| Czas odpowiedzi | 284 ms |
| Stan / przyczyny | `idle` (enum 3); `marker-supply-low-warning` |
| Kolejka | `queued-job-count = 0` |
| `printer-up-time` | 14 785 854 s |
| Firmware | `3.010` |
| Obserwacja właściciela | ekran się nie załączył; drukarka nie wydała żadnych dźwięków |

Wniosek: pojedyncze zapytanie odczytowe IPP w naturalnym czuwaniu nie spowodowało zaobserwowanego wybudzenia ekranu ani pracy słyszalnej. **E1.5 wykonane** w zakresie obserwacji wzrokowej i słuchowej. Ograniczenie: nie mierzono wtedy poboru mocy (miernik nie był jeszcze zainstalowany); ewentualna weryfikacja energetyczna po instalacji Shelly w E4, bez wymuszania cykli drukarki. A5 (cykliczne uruchamianie) nadal **nieuruchomione** — wymaga osobnej decyzji właściciela oraz wykonania poprawek A7–A9 z audytu; E1.5 nie jest automatyczną zgodą na cykliczny polling.

Zapis stanu i decyzji (2026-12-22): podczas wcześniejszej próby właściciel nie posiadał miernika energii ani Home Assistant; pasywne sprawdzenie mDNS nie wykryło HA ani typowych urządzeń pomiarowych/automacji (`_home-assistant`, `_shelly`, `_esphomelib`, `_tasmota`, `_z2m-web` — 0 trafień); na NAS działają kontenery Immich, bez HA/miernika. Następnie właściciel zakupił **Shelly Plug PM Gen3** (opis: inteligentne gniazdko pomiaru energii, Matter, Wi-Fi, 16A, 3680W). Status sprzętu: posiadany, jeszcze nieinstalowany i nieskonfigurowany; instalacja zaplanowana na 2026-12-23, do tego czasu temat miernika zamknięty (bez dalszej konfiguracji, testów i zapytań do niego); przed użyciem potwierdzić dokładny wariant i brak/ochronę funkcji przekaźnika. Zgodnie z zasadami projektu miernik służy wyłącznie do monitorowania (pomiar napięcia/mocy/energii), bez sterowania przekaźnikiem ani odcinania zasilania; wymagany lokalny odczyt, próbkowanie 1–5 s, bez konieczności chmury.

## E1.6 — macierz dostępności danych i rekomendacja minimalnego zestawu źródeł

Data: 2026-12-22. Podstawa: E1.1–E1.5, E0.3 i skrypt E1.7. Status E1: E1.1, E1.2, E1.4, E1.5, E1.6 i E1.7 wykonane; E1.3 zablokowane (SNMP niedostępny); A5 nieuruchomione (wymaga decyzji właściciela i A7–A9).

| Obszar danych | Źródło | Dostępność | Ograniczenia | Rola w E3–E4 |
|---|---|---|---|---|
| Stan urządzenia, przyczyny, kolejka, firmware, `printer-up-time` | IPP `Get-Printer-Attributes` | Dostępne; czas odpowiedzi 0,37–0,98 s z NAS/Maca | Brak pola stanu czuwania/uśpienia i czasu zmiany stanu; pojedyncze zapytanie bez zaobserwowanego wybudzenia ekranu/dźwięku (E1.5), bez pomiaru mocy w tym teście | Podstawowy sygnał statusu i zdrowia |
| 12 tuszy + MC | IPP i Remote UI (`prninfo_data.cgi`) | Dostępne, wartości spójne między źródłami | Poziomy zgrubne (klasy 10%), MC w skali 0–80 (80 = ostrzeżenie o zapełnieniu), to nie ml; brak licznika czyszczeń | Trend i alerty, walidacja krzyżowa IPP ↔ Remote UI |
| Ustawienia urządzenia (power save, silent, agitation, dry level) | Remote UI gettery `ut_data.cgi`, `machininfo_data.cgi` | Odczytane jednorazowo | Znaczenie kodów niepotwierdzone; `POWER_SAVE_*` to ustawienia, nie bieżący stan czuwania; wyłącznie odczyt | Snapshot konfiguracji bazowej |
| Historia zadań: czasy, status, media, rozmiar, `TOTAL_INK`, 12 kolorów, `USED_AREA` | Remote UI `job_log_data.cgi` przez `scripts/read_printer.py` | Pełny odczyt: 47 wpisów (37 OK, 10 CANCEL) | Retencja nieznana; estymaty tuszu wg Canona ±15% i bez odprowadzeń przy czyszczeniu; anulowane mają `TOTAL_INK = 0`, ale niezerowe `USED_AREA`; `DOC`/`USER` redagowane | Główne źródło korelacji zużycia z zadaniami i wykrywania przerw |
| Eksport Accounting Manager | Aplikacja lokalna (GUI) | 14/47 wpisów, 43 kolumny; 14/14 koreluje z Remote UI po +1 h | Ręczny eksport, magazyn USB nieaktualny (brak 33 zadań); wymaga ponownego pobrania logów z sieci w aplikacji | Opcjonalna weryfikacja ręczna; nie zależność kolektora |
| SNMP Printer-MIB | Port 161 | Niedostępny (zamknięty/filtrowany) | Brak zmian konfiguracji w E0–E1 | Wykluczony z minimalnego zestawu |
| Liczniki czyszczeń i historia konserwacji | IPP / Remote UI | Niedostępne | Brak jawnego licznika; nie wnioskować z szumu ani samych poziomów tuszu | Poza minimalnym zestawem; ewentualne hipotezy w E5 |
| Pobór mocy / energia | Lokalny miernik: Shelly Plug PM Gen3 (zakupiony 2026-12-22) | Sprzęt posiadany; jeszcze nieinstalowany i nieskonfigurowany | Potwierdzić wariant/ochronę przekaźnika; lokalny odczyt (RPC/MQTT), próbkowanie 1–5 s, tylko monitorowanie bez sterowania przekaźnikiem; [badanie miernika](research-e3-power-meter.md) | Pomiar energii w E4, weryfikacja wpływu odpytywania i ewentualna sygnatura czyszczenia |
| Temperatura i wilgotność | Home Assistant / czujniki | Brak HA obecnie | Nieobecne; nie blokuje prototypu E3 na danych symulowanych | Opcjonalne w E4 po dostarczeniu źródła |
| Stan czuwania / panel / LED | Obserwacja fizyczna właściciela | Tylko ręczna | Nieudostępniane przez IPP/Remote UI | Jednorazowa weryfikacja E1.5 |
| `ut_get_use_record` (liczniki stron/kopii) | Remote UI | Odczytane, ale niespójne (`PRODUCT_TOTAL = 0`, wartości rzędu 10^9) | Nie traktować jako wiarygodnych liczników stron | Wykluczone |

### Rekomendacja minimalnego zestawu źródeł dla E3–E4

1. **Rdzeń kolektora:** deterministyczny skrypt Python 3 (biblioteka standardowa) na NAS, bez LLM w pętli: pojedyncze IPP `Get-Printer-Attributes` + gettery Remote UI `GETINFO=0` + stronicowana historia `job_log_data.cgi` — zgodnie z `scripts/read_printer.py`. NAS ma `python3` i `curl`, brak `ipptool` nie blokuje IPP (własny request IPP z biblioteki standardowej). Tylko operacje odczytowe; sesja Remote UI wylogowywana; identyfikatory redagowane; surowe dane wyłącznie lokalnie poza repozytorium.
2. **Magazyn i format:** w E3 wybrać prosty lokalny format append-only (JSONL/CSV lub lokalne SQLite) po ustaleniu wymagań; bez zewnętrznej bazy i chmury. Brak danych zapisywać jako brak/null, nie zero.
3. **Częstotliwość:** jednorazowe ręczne uruchomienie jest potwierdzone; E1.5 wykonane przez obserwację pojedynczego zapytania. E3 najpierw na danych symulowanych/zarejestrowanych i w trybie dry-run; **A5 (cykliczny odczyt) pozostaje nieuruchomione** do osobnej decyzji właściciela i wykonania poprawek A7–A9. Po instalacji Shelly sprawdzić stabilność odczytu lokalnego (też bez wymuszania cykli drukarki), dopiero potem rozważyć małą częstotliwość odpytywania.
4. **Klasyfikacja zdarzeń:** wychodzić od historii zadań (czasy, status, zużycie, przerwy) i zmian markerów; czyszczenia oznaczać jako kandydatów/hipotezy, a nie potwierdzone zdarzenia, dopóki nie będzie sygnatury (np. z energii). Utrzymywać niepewność i liczbę próbek.
5. **Opcjonalnie poza rdzeniem:** ręczny eksport Accounting Manager do kontroli krzyżowej; miernik energii Shelly (zakupiony, do instalacji/konfiguracji) i Home Assistant po udostępnieniu. SNMP, liczniki czyszczeń i `ut_get_use_record` wykluczone z minimalnego zestawu.
6. **Prywatność:** do repozytorium trafiają kod, testy i zanonimizowane podsumowania; bez adresów IP/MAC, numerów seryjnych, nazw dokumentów i użytkowników.
7. **E4:** baseline 14–30 dni naturalnego użytkowania dopiero po testach prototypu E3 i decyzji o uruchomieniu zbierania; bez wymuszania przerw, wydruków ani czyszczeń, z dostępnymi źródłami (energia/temperatura dopiero po dostarczeniu).

## Wnioski i ograniczenia

- E1.1 dostarcza strukturę menu i odczyty tylko-do-odczytu, w tym historię zadań z rozbiciem na kolory/tusze; nie ujawnia licznika czyszczeń ani częstotliwości system cleaning.
- E1.2 daje stabilny, jednorazowy zestaw pól do kolektora: stan, przyczyny stanu, poziomy markerów, model i firmware.
- `printer-state-reasons` oraz `marker-levels` są spójne między IPP i publicznym Remote UI — dobra podstawa do prostej walidacji krzyżowej.
- Brak SNMP (port 161 zamknięty/filtrowany) i brak liczników konserwacji w IPP oznacza, że do wykrywania czyszczeń nie wystarczy polling IPP; trzeba zaprojektować E1.4/E1.5 wokół Remote UI po zalogowaniu, Accounting Managera i lokalnej obserwacji.
- E1.4: historia Remote UI zawiera 47 wpisów (37 OK, 10 CANCEL) z pełnym rozbiciem na kolory; anulowane wpisy mają `TOTAL_INK = 0`, ale niezerowe `USED_AREA`. Accounting Manager wyeksportował 14 zadań (7 Complete, 7 Canceled), z których 14/14 koreluje z Remote UI po korekcie +1 h; magazyn aplikacji jest niekompletny (USB, brak 33 zadań).
- E1.5 wykonane: pojedyncze zapytanie IPP w naturalnym czuwaniu nie zaobserwowało wybudzenia ekranu ani dźwięku; nie było wtedy pomiaru mocy (Shelly zakupiony później, jeszcze nieinstalowany).
