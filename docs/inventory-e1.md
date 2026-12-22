# E1 — wstępna inwentaryzacja danych: Remote UI i IPP

Data: 2026-12-22  
Status: **E1.1 częściowo wykonane (ekran publiczny); E1.2 wykonane (pojedynczy pełny odczyt IPP); E1.3 zablokowane (SNMP niedostępny)**  
Dokument nadrzędny: [plan projektu](../README.md) · [plan wykonawczy E0–E1](plan-e0-e1.md).

Zakres: wyłącznie odczyt z głównej sieci. Nie logowano się do trybu administratora, nie próbowano haseł, nie zmieniano ustawień drukarki, nie wysłano zadania druku ani nie uruchomiono czyszczenia. Surowe odpowiedzi (zawierające adresy i identyfikatory) pozostały lokalnie poza repozytorium; poniżej wyłącznie zanonimizowane metadane i odczyty.

## E1.1 — Remote UI

### Dostępność

- `http://<adres>/` przekierowuje na `index.html`; publiczny ekran statusu odpowiada `HTTP 200 OK` (serwer `KS_HTTP/1.0`, nagłówek Canona).
- Brama logowania (`rui/logon_manager.html`) jest dostępna przez HTTPS i przekierowuje do sesji logowania. Nie podejmowano próby uwierzytelnienia ani nie przeglądano ekranów administracyjnych.
- Wersja zasobów Remote UI w adresach skryptów: `3.010-10ED-016` (spójna z firmware `3.010` z IPP).

### Wykryte ekrany i pola

| Ekran / element | Dostępność | Pola i przyciski | Stan obecny |
|---|---|---|---|
| Printer status (ekran główny, `Screen_1000`) | Publiczny | Stan drukarki, szacunkowe poziomy 12 tuszy, użycie kasety konserwacyjnej MC, siła sygnału, jakość łącza, przyciski: `Ink number`, `Order my ink now`, `Details...`, `Manual (Online)`, `Log on` | Odczytany |
| Ekran logowania / Menu (`Screen_1020`, logon_manager) | Wymaga sesji HTTPS | `Menu`, `Standard user mode`, `Administrator mode`, ewentualne hasło, `Log on`, `Manual (Online)`, ekran certyfikatu | Widoczna brama; treść po zalogowaniu nieinwentaryzowana |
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

## Wnioski i ograniczenia

- E1.2 daje stabilny, jednorazowy zestaw pól do kolektora: stan, przyczyny stanu, poziomy markerów, model i firmware.
- `printer-state-reasons` oraz `marker-levels` są spójne między IPP i publicznym Remote UI — dobra podstawa do prostej walidacji krzyżowej.
- Brak SNMP (port 161 zamknięty/filtrowany) i brak liczników konserwacji w IPP oznacza, że do wykrywania czyszczeń nie wystarczy polling IPP; trzeba zaprojektować E1.4/E1.5 wokół Remote UI po zalogowaniu, Accounting Managera i lokalnej obserwacji.
- Odczyt wykonano raz; wpływ pojedynczego zapytania na stan czuwania i ewentualne wybudzenie drukarki wymaga osobnej obserwacji (E1.5).
