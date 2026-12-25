# E0–E1 — plan wykonawczy: dostęp i inwentaryzacja danych

Data: 2026-12-22  
Status: **E0.3 wykonane (2026-12-22) — NAS osiąga panel HTTP 200 i IPP successful-ok; E0 w toku; E1.1, E1.2, E1.4, E1.5, E1.6 i E1.7 wykonane; E1.3 zablokowane (SNMP niedostępny); E1.5 wykonane przez obserwację pojedynczego zapytania (15:46:33); A7–A9 wykonane (38 testów OK); A5 nieuruchomione (decyzja właściciela); Shelly Plug PM Gen3 podłączony do sieci i zweryfikowany lokalnym odczytem PM1 2026-12-25 (tylko monitoring, bez przekaźnika; E4/Faza 0 nieuruchomione); E2: metadane pakietu wykonane, dekodowanie payloadu DATA000 = otwarte zadanie (GO dla analizy offline plików; STOP tylko dla flashowania urządzenia); E3 prototyp offline wykonany**
Dokument nadrzędny: [plan projektu](../README.md) · [inwentaryzacja E1.1–E1.6](inventory-e1.md) · [prototyp E3](e3-prototype.md) · [analiza E2](e2-firmware-analysis.md) · [badanie miernika](research-e3-power-meter.md) · [audyt E0–E1](audit-e0-e1-2026-12-22.md).

## Cel i aktualny stan

Właściciel zgłosił prawdopodobne połączenie drukarki z Wi-Fi. Dostęp z głównej sieci został potwierdzony w ponownej diagnostyce z 2026-12-22: drukarka odpowiada na Remote UI i IPP. Inwentaryzacja E1.1–E1.6 jest w [docs/inventory-e1.md](inventory-e1.md): potwierdzono model `Canon PRO-1000 series` i firmware `3.010`, pełne menu Remote UI z ekranami statusu, ustawień, systemu, LAN, historii zadań i błędów oraz pełny zestaw atrybutów IPP `Get-Printer-Attributes` (stan `idle`, poziomy 12 tuszy i MC, ostrzeżenia). Pełna historia zadań z Remote UI to 47 wpisów (37 `OK`, 10 `CANCEL`, zakres 01/07/2026–24/11/2026, łącznie 27,046 ml dla OK, rozbicie na 12 kolorów). Canon Accounting Manager (wersja 1.6.7) wyeksportował 14 zapisanych zadań (7 Complete, 7 Canceled, lipiec 2026); 14/14 koreluje z Remote UI po korekcie czasu +1 h, ale magazyn aplikacji jest niekompletny (USB, brak 33 zadań). Dostęp z NAS potwierdzono 2026-12-22 (E0.3 — panel HTTP 200 i IPP `successful-ok`). Wpływ odpytywania (E1.5) oceniono: pojedyncze zapytanie IPP w naturalnym czuwaniu (15:46:33 CET, 284 ms, `idle`, firmware `3.010`) nie spowodowało zaobserwowanego wybudzenia ekranu ani dźwięku. Miernik Shelly Plug PM Gen3 (Matter, Wi-Fi, 16A, 3680W) jest podłączony do sieci i zweryfikowany lokalnym odczytem read-only PM1 (2026-12-25, bez chmury); służy wyłącznie do monitorowania, bez sterowania przekaźnikiem. A5 pozostaje nieuruchomione do decyzji właściciela (A7–A9 wykonane). Raport E1.6 z macierzą dostępności danych i rekomendacją minimalnego zestawu źródeł dla E3 jest w [inwentaryzacji](inventory-e1.md). Prototyp E3 offline (symulowane dane IPP/Remote UI i energii, odporność na błędy/utratę zasilania, testy) opisano w [dokumencie E3](e3-prototype.md). Nie ustalono jednoznacznie przyczyny wcześniejszych problemów z Wi-Fi. Żaden test fizyczny nie został wykonany przez agenta. Wcześniejsza diagnostyka z tego samego dnia (poniżej) nie wykryła drukarki z głównej sieci; wskazywała na izolację sieci gościnnej względem głównej lub brak aktywnego połączenia drukarki.

Cel bieżącej pracy: ustalić, jakie rzeczywiste dane można odczytać z PRO-1000 lokalnie, zanim wybierzemy technologię kolektora i sposób wykrywania czyszczeń. To nie jest jeszcze etap optymalizacji konserwacji ani automatycznego drukowania.

## Zadania i kolejność

| ID | Zadanie | Odpowiedzialność | Status | Kryterium ukończenia |
|---|---|---|---|---|
| E0.1 | Potwierdzić stan WLAN i IPv4 na LCD | Właściciel | Częściowo — sieć działa, brak odczytu z LCD | Połączenie aktywne i adres IPv4 przydzielony |
| E0.2 | Wejść na Remote UI z Maca lub iPhone'a w głównej sieci | Właściciel | Potwierdzone wstępnie (2026-12-22) — HTTP 200 z głównej sieci | Panel odpowiada; zanotowany wynik bez zmian ustawień |
| E0.3 | Sprawdzić dostęp z docelowego hosta lokalnego (NAS) | Agent lokalny / właściciel | Wykonane (2026-12-22) — z NAS panel HTTP 200 (0,23 s) i pojedyncze IPP `successful-ok` (372 ms): `Canon PRO-1000 series`, firmware `3.010`, stan `idle` | Host osiąga panel lub udokumentowano przyczynę braku dostępu |
| E0.4 | Inwentaryzacja egzemplarza i stanu początkowego | Właściciel + agent | Częściowo — model `Canon PRO-1000 series`, firmware `3.010` i podstawowe ustawienia/stan odczytane; brak jawnych ustawień konserwacji | Model, firmware, stan zasilania, dostępne ustawienia konserwacji odczytane lub oznaczone jako niedostępne |
| E0.5 | Porównać widoczność drukarki z sieci głównej i gościnnej | Właściciel + agent | Wykonane (2026-12-22) — drukarka widoczna i osiągalna z głównej sieci; most niepotrzebny | Jednoznaczny wynik: brak połączenia drukarki, izolacja sieci albo działający dostęp; bez zmian konfiguracji routera |
| E1.1 | Inwentaryzacja Remote UI | Agent lokalny / właściciel | Wykonane (2026-12-22) — pełne menu i odczyty tylko-do-odczytu (status, system, LAN, historia zadań i błędów, ustawienia); sesja wylogowana | Lista ekranów, pól i rzeczywistych odczytów |
| E1.2 | Test odczytu atrybutów IPP | Agent lokalny | Wykonane (2026-12-22) — pojedynczy pełny Get-Printer-Attributes zwrócił successful-ok; brak zadania druku | Zidentyfikowany URI usługi i wynik Get-Printer-Attributes; brak zadania druku |
| E1.3 | Test standardowej Printer-MIB SNMP | Agent lokalny | Zablokowane (2026-12-22) — port SNMP zamknięty/filtrowany; bez zmian konfiguracji | Wąski, odczytowy test za zgodą właściciela, jeśli usługa już dostępna; brak zmian w drukarce |
| E1.4 | Historia zadań, Canon Accounting Manager | Agent lokalny / właściciel | Wykonane (2026-12-22, z zastrzeżeniem) — pełna historia Remote UI (47 wpisów) i eksport Accounting Manager (14 zapisanych zadań, 43 kolumny) przeanalizowane; 14/14 koreluje po +1 h; magazyn aplikacji niekompletny (USB, brak 33 zadań) | Ustalenie pól, retencji, eksportu i możliwości korelacji rzeczywistych zadań |
| E1.5 | Ocena wpływu zapytań | Agent lokalny / właściciel | Wykonane (2026-12-22) — dwa pojedyncze odczyty IPP; test z obserwacją właściciela 15:46:33 (284 ms, `successful-ok`, HTTP 200, `idle`, firmware `3.010`, kolejka 0, `marker-supply-low-warning`): ekran się nie załączył, brak dźwięków; pomiar mocy w tym teście nie wykonany (Shelly zakupiony później); A5 nieuruchomione | Obserwacja naturalnego czuwania i pojedynczego odczytu; brak nieuzasadnionego wzbudzania urządzenia |
| E1.6 | Raport i wybór minimalnego zestawu źródeł | Koordynator | Wykonane (2026-12-22) — macierz dostępności danych i rekomendacja minimalnego zestawu dla E3–E4 w [inwentaryzacji](inventory-e1.md) | Macierz dostępności danych, ograniczenia i rekomendacja E3 |
| E1.7 | Lokalny skrypt odczytu wszystkich potwierdzonych źródeł bez LLM (oszczędność tokenów) | Agent lokalny | Wykonane (2026-12-22) — `scripts/read_printer.py` i `tests/test_read_printer.py`; test ręczny na drukarce OK (47 zadań); wyniki lokalnie poza repo | Jedna komenda zapisuje zanonimizowany JSON/CSV; brak setterów; sesja wylogowana; testy przechodzą |

Zadania E1.1–E1.4 początkowo realizować sekwencyjnie na fizycznym urządzeniu; równoległa analiza dokumentacji i kodu jest dopuszczalna bez wysyłania zapytań. Nie uruchamiać jednocześnie kilku kolektorów testowych.

## Instrukcja dla właściciela — pierwszy krok

1. Na LCD otworzyć **Różne ustawienia → Ustawienia urządzenia → Ustawienia sieci LAN → Potwierdź ustawienia sieci LAN → Lista ustawień WLAN**.
2. Sprawdzić stan połączenia i odczytać IPv4, bez wydrukowania ustawień sieciowych.
3. Na Macu lub iPhonie połączonym z główną siecią otworzyć adres drukarki w przeglądarce (np. `http://ADRES_DRUKARKI`, gdzie należy podstawić lokalny IPv4).
4. Potwierdzić, czy wyświetla się Remote UI. Zrzut ekranu można przekazać prywatnie, po zasłonięciu adresów, nazw sieci, numerów seryjnych, nazw dokumentów i innych identyfikatorów. Nie przekazywać hasła.
5. Na tym etapie niczego nie zmieniać i nie otwierać funkcji wykonujących konserwację. Jeżeli wystąpi logowanie lub ostrzeżenie certyfikatu, zanotować sytuację; nie wyłączać zabezpieczeń w celu uzyskania dostępu.

Brak odpowiedzi: sprawdzić, czy urządzenia są w tej samej podsieci lub czy istnieje dozwolona trasa między nimi, czy nie działa izolacja klientów, oraz czy adres został przydzielony. Nie wystawiać panelu do internetu. Brak odpowiedzi nie jest dowodem awarii drukarki.

## Ustalenia diagnostyki sieciowej (2026-12-22)

Diagnostyka wykonana lokalnie z komputera w głównej sieci, wyłącznie odczytowo:

- Drukarka nie została wykryta z głównej sieci: brak odpowiedzi na ping, brak ogłoszeń Bonjour/IPP, brak wpisu ARP dla jej adresu sprzętowego i brak otwartych portów drukarki na aktywnych hostach. Istniejąca kolejka CUPS ma status Offline. Nie uzyskano adresu IP ani połączenia z urządzeniem.
- Dedykowana sieć gościnna 2,4 GHz jest skonfigurowana zgodnie z wymaganiami PRO-1000: WPA2-PSK, PMF Capable (nie Required), tryb 802.11 obejmujący b/g/n. Aktywny scenariusz gościa pozwala klientom tej samej sieci gościnnej komunikować się między sobą. Ustawienia nie wyglądają na uszkodzone.
- Komputer diagnostyczny pracował w głównej sieci (5 GHz, WPA2/WPA3), a nie w sieci gościnnej. Sieci gościnne są zwykle celowo odseparowane od głównej; router może też filtrować multicast/Bonjour między SSID. To wyjaśnia brak widoczności bez zakładania awarii drukarki.
- Najbardziej prawdopodobne przyczyny: (a) drukarka nie jest aktualnie połączona z siecią gościnną lub jest wyłączona, (b) izolacja sieci gościnnej względem głównej. Nie rozstrzygnięto, która z nich zachodzi. Nie zmieniano ustawień routera ani drukarki.

Opcje docelowe (od najprostszej, do decyzji właściciela):

1. **Ethernet do głównej sieci** — najlepsza i preferowana w README: kabel do routera/LAN, wyłączenie Wi-Fi w drukarce (tryby nie mogą działać jednocześnie), rezerwacja DHCP. Drukarka staje się natywnym urządzeniem sieci głównej.
2. **Drukarka w głównej sieci przez Wi-Fi 2,4 GHz** — jeśli główna sieć oferuje kompatybilny tryb WPA2/AES i PMF Capable; zmiana dotyczy tylko drukarki.
3. **Reguła w routerze** — sprawdzić, czy panel udostępnia wyjątek dostępu gościa do LAN/ACL dla jednego urządzenia. Wiele firmware'ów stock tego nie przewiduje; nie wyłączać izolacji gości globalnie.
4. **Wąski most/proxy na hoście z dwoma interfejsami** (np. Raspberry Pi/mini PC): Ethernet w sieci głównej + Wi-Fi jako klient sieci gościnnej, forwarding/NAT i firewall tylko dla adresu IP drukarki i portów 631/9100/80/443/161, opcjonalnie reflektor mDNS; w CUPS drukarka po stałym IP. Albo prostszy wariant: kolektor w sieci gościnnej wysyła dane do głównej sieci, jeśli nie jest potrzebny wydruk z sieci głównej.

Następny krok: E0.1 (stan WLAN i IPv4 z LCD) oraz E0.5 (skan z sieci gościnnej i porównanie z główną). Jeśli drukarka pojawi się tylko w sieci gościnnej, izolacja zostanie potwierdzona.

### Aktualizacja po ponownym skanie (2026-12-22)

Po zmianie po stronie otoczenia sieciowego drukarka stała się widoczna z głównej sieci. Poniższe ustalenia są wyłącznie z odczytu; nie zmieniano ustawień routera ani drukarki i nie wysłano żadnego zadania druku:

- Drukarka pojawiła się w tablicy ARP komputera diagnostycznego (adres sprzętowy zgodny z identyfikatorem urządzenia) oraz w ogłoszeniu Bonjour `_canon-bjnp1._tcp` jako `Canon PRO-1000 series`.
- Remote UI odpowiada z głównej sieci: `HTTP 200 OK` na porcie 80 (nagłówek serwera Canona), port 443 również otwarty.
- Otwarte porty: 80 (HTTP), 443 (HTTPS), 631 (IPP), 515 (LPD), 9100 (RAW). Port 161 (SNMP) jest zamknięty lub filtrowany; nie próbowano go otwierać.
- Pojedyncze zapytanie `Get-Printer-Attributes` na `ipp://<adres>/ipp/print` zwróciło `successful-ok`: model `Canon PRO-1000 series`, nazwa `PRO-1000 series`, stan `idle`, przyczyny stanu `marker-supply-low-warning` i `marker-waste-almost-full-warning` (ostrzeżenie o niskim poziomie materiału eksploatacyjnego i prawie pełnej kasecie odpadowej).
- ICMP (ping) nie odpowiada, mimo że HTTP/IPP działają — prawdopodobnie jest blokowany przez drukarkę; nie jest to błąd sieci.
- Istniejąca kolejka CUPS skonfigurowana przez Bonjour `_ipps._tcp` nadal pokazuje `Offline`; bezpośredni IPP po IPv4 działa. Do decyzji później: przełączyć kolejkę na stały adres IPP albo poczekać na poprawę ogłoszeń Bonjour.

Wniosek: główna przyczyna braku widoczności (izolacja gości lub brak połączenia) już nie występuje w bieżącym stanie. Warianty mostu/proxy z poprzedniej sekcji pozostają planem awaryjnym i nie są potrzebne, dopóki drukarka jest osiągalna z głównej sieci. Ryzyko: adres IPv4 może się zmienić po restarcie DHCP — warto rozważyć rezerwację DHCP, ale to zmiana konfiguracji po decyzji właściciela.

## E0.3 — dostęp z docelowego hosta lokalnego (NAS)

Data: 2026-12-22. Testy wykonane z NAS (połączenie SSH), wyłącznie odczytowo, bez zmian konfiguracji i bez zadań druku:

| Test z NAS | Wynik |
|---|---|
| Panel Remote UI (`HTTP GET /`, limit 8 s) | `HTTP 200`, czas 0,233 s |
| IPP `Get-Printer-Attributes` (jedno zapytanie HTTP POST na port 631, `/ipp/print`, limit 8 s) | HTTP 200, status IPP `successful-ok`, czas 372 ms |
| Odpowiedź urządzenia | `Canon PRO-1000 series`, firmware `3.010`, stan `idle` (enum 3), `marker-supply-low-warning`, kolejka 0 |
| Narzędzia dostępne na NAS | `curl` 8.5.0, `python3`, `nc`; brak `ipptool` |

Wniosek: docelowy host lokalny (NAS) ma działający dostęp do panelu i IPP drukarki w głównej sieci; most/proxy z wcześniejszych wariantów awaryjnych nie są potrzebne. Brak `ipptool` na NAS nie blokuje kolektora — IPP można wysłać z `python3` (biblioteka standardowa), a Remote UI przez `curl`/`python3`. Nie testowano z NAS pełnego skryptu historii zadań ani cyklicznego odpytywania (A5 nieuruchomione — E1.5 wykonane; wymaga decyzji właściciela).

## Zakres inwentaryzacji danych E1

| Dane | Potencjalne źródło (do weryfikacji) | Co ustalić |
|---|---|---|
| Model, wersja firmware | LCD / Remote UI | Rzeczywista wersja, dostępność |
| Stan urządzenia i błędy | Remote UI / IPP / SNMP | Wartości, rozróżnienie stanów, opóźnienie |
| 12 tuszy (MBK, PBK, C, M, Y, PC, PM, GY, PGY, R, B, CO) | Remote UI / IPP / SNMP | Osobne kanały, jednostki, poziomy i rozdzielczość |
| Kaseta MC-20 | Remote UI / IPP / SNMP | Pozostała pojemność lub zapełnienie, jednostki, reakcja na normalne użytkowanie |
| Historia zadań | Remote UI / Accounting Manager | Czasy, fizyczne zakończenie, typ i format pracy, dostępność estymat tuszu |
| Informacje o czyszczeniu | Remote UI / IPP / SNMP | Czy istnieje jawny status/licznik; brak danych nie oznacza braku czyszczenia |
| Stan automatycznej konserwacji | LCD / Remote UI | Odczyt aktualnych ustawień, bez zmiany |
| Interfejsy i zachowanie w czuwaniu | Lokalne pojedyncze odczyty | Dostępność, wpływ na stan i ewentualne wybudzenie |

Dla każdego pola zapisać źródło, metodę odczytu, datę/czas, przykładową zanonimizowaną wartość lub brak, jednostkę, rozdzielczość, wiarygodność, ograniczenia i możliwy wpływ odpytywania. Nie traktować deklarowanej dostępności interfejsu jako dowodu dostępności konkretnego pola.

## Zasady testowania i bezpieczeństwo

- Tylko autoryzowany, lokalny dostęp do jednego urządzenia; hasła i rzeczywiste adresy pozostają poza GitHubem. Agent działający w chmurze nie ma założonego dostępu do sieci domowej.
- Dostęp **sieciowy do drukarki** jest odczytowy: bez wydruków testowych, poleceń drukujących, SNMP SET, zmian ustawień urządzenia, aktualizacji firmware i wymuszonego czyszczenia. Te zasady regulują interakcję z urządzeniem — **nie** ograniczają analizy plików leżących lokalnie na dysku (obrazy firmware, logi, eksporty): analiza statyczna, rozpakowanie i dekodowanie własnych plików są w zakresie projektu.
- Nie wykonywać masowego skanowania sieci, agresywnych SNMP walk ani seryjnych prób haseł. Najpierw oficjalne interfejsy, później ewentualne alternatywy w osobnym zadaniu.
- Pojedyncze zapytania z limitem czasu; błędy i odmowy odnotować, nie ponawiać w pętli. Wszelkie cykliczne odpytywanie dopiero po ocenie wpływu na czuwanie i osobnej decyzji o uruchomieniu kolektora.
- Gdy pojawi się niespodziewana aktywność, komunikat błędu lub konserwacja, przerwać testy, odnotować i nie wymuszać ponownego zdarzenia. Nie zmieniać aktualnego sposobu używania drukarki dla potrzeb E0–E1.
- Nie przechowywać w repozytorium prywatnych danych ani surowych zrzutów sieciowych.

## Przejście do E3 i E4

Po zakończeniu E1 wybrać najmniejszy zestaw źródeł. Preferowane rozwiązanie: deterministyczny, lekki kolektor pracujący lokalnie na NAS; Home Assistant jako źródło środowiskowe, pomiar energii bez sterowania i wizualizacja. Mac może obsługiwać narzędzia Canon, jeśli są potrzebne. Agenci AI służą do badań i implementacji, a nie ciągłego monitorowania.

- E3: prototyp na danych symulowanych, testy odporności i bezpieczeństwa, dopiero potem ostrożnie zaplanowane odczyty.
- E4: baseline naturalnego użytkowania przez 14–30 dni zgodnie z README. Wykrywanie zdarzeń czyszczenia na podstawie potwierdzonych danych lub oznaczonych hipotez, nie samego szacowanego poziomu tuszu.
- Nie wdrażać automatyzacji wydruków i konserwacji w tych etapach.

## Źródła

- [Canon – informacje sieciowe](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/NTR/ntr_trouble1000.html)
- [Canon – ustawienia LAN](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/PL/UG/ug_changing_settings0300.html)
- [Canon – dostęp do Remote UI](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/AFG/afg_remoteui_0101.html)
- [Canon – funkcje Remote UI](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/AFG/afg_remoteui_0102.html)
- [Home Assistant – integracja IPP](https://www.home-assistant.io/integrations/ipp/)
- [CUPS – ipptool](https://www.cups.org/doc/man-ipptool.html)
- [Canon Accounting Manager – funkcje](https://ij.manual.canon/ij/webmanual/AccountingManager/W/1.0/EN/ACM/tp183002.html)

Aktualizować statusy w tym dokumencie wyłącznie na podstawie potwierdzonych wyników. Główny README zachowuje plan przekrojowy; niniejszy dokument stanowi bieżącą listę wykonawczą E0–E1.

## Automatyzacja odczytu — skrypty lokalne (bez zużywania tokenów LLM)

Cel: wszystkie powtarzalne odczyty (IPP, gettery Remote UI, historia zadań, ewentualnie SNMP jeśli w przyszłości dostępny) wykonują deterministyczne skrypty lokalne. LLM nie jest w pętli odczytu ani monitorowania i nie zużywa tokenów na rutynowe zbieranie danych. Skrypty są wyłącznie do odczytu (GET/`GETINFO=0`; bez setterów, zadań druku, czyszczenia i zmian konfiguracji), z limitami czasu, logowaniem błędów i bez sekretów w plikach.

Zadania (status: do zaplanowania po zakończeniu E1; szczegóły techniczne ustalić przed E3):

| ID | Zadanie | Kryterium ukończenia |
|---|---|---|
| A1 | Skrypt IPP: odczyt `Get-Printer-Attributes` → JSON/CSV (stan, przyczyny, markery, firmware, możliwości) | Powtarzalny wynik bez zadania druku; obsługa błędów i timeoutów |
| A2 | Skrypt Remote UI: standardowa sesja, wyłącznie gettery `GETINFO=0` (status, system, LAN, ustawienia, historia błędów), automatyczne wylogowanie, redakcja identyfikatorów | Zebranie potwierdzonych pól bez setterów; brak sekretów i identyfikatorów w wynikach repo |
| A3 | Skrypt historii zadań: stronicowany odczyt `job_log_data.cgi` → CSV/JSON (czas, status, medium, `TOTAL_INK`, 12 kolorów; `DOC`/`USER` pomijane lub anonimizowane) | Pełna historia z agregacjami dziennymi/tygodniowymi; zgodność z E1.4 |
| A4 | Testy na zanonimizowanych próbkach i tryb dry-run bez sieci; wykrywanie zmian schematu odpowiedzi | Testy jednostkowe parserów XML/JSON i scenariuszy błędów |
| A5 | Cykliczne uruchamianie (launchd/cron) — **nieuruchomione**; E1.5 i A7–A9 wykonane, wymaga decyzji właściciela | Do decyzji wyłącznie ręczne, jednorazowe uruchomienia |
| A6 | Wyniki lokalnie poza repozytorium; do repo trafiają kod, testy i zanonimizowane podsumowania | Brak prywatnych danych w historii Git |

Kryterium ukończenia całego bloku: jeden zestaw skryptów CLI odczytujących wszystkie potwierdzone źródła bez udziału LLM, z testami, logami, redakcją danych wrażliwych i udokumentowanym sposobem uruchamiania.

Realizacja (2026-12-22): dodano `scripts/read_printer.py` (Python 3, biblioteka standardowa + systemowy `ipptool`) oraz testy `tests/test_read_printer.py` (8 testów, wszystkie przechodzą). Skrypt czyta IPP `Get-Printer-Attributes` oraz wyłącznie gettery Remote UI (`GETINFO=0`), pobiera wszystkie strony historii zadań, redaguje identyfikatory, pomija `DOC`/`USER`, wylogowuje sesję i zapisuje `local-data/readout-*.json` oraz `local-data/jobs-*.csv` (katalog `local-data/` jest w `.gitignore`). Domyślnie dolicza koszt tuszu brutto 235 zł / 80 ml = 2,9375 zł/ml do każdego zadania (`COST_PLN_GROSS`) i podsumowań; dla 37 zadań `OK` (27,046 ml) to 79,4475 zł brutto (tylko tusz). Test ręczny na drukarce: `rc=0`, 47 zadań, 37 `OK` / 10 `CANCEL`, 27,046 ml, 79,4475 zł brutto. Uruchomienie: `python3 scripts/read_printer.py --host <adres-drukarki>` (opcje `--ink-price-gross-pln`, `--ink-tank-ml`). A1–A4 i A6 mają implementację prototypową; niezależny audyt ujawnił braki realizacji kryteriów jakości i redakcji, które poprawiono w A7–A9 (38 testów OK). A5 (cykliczne uruchamianie) pozostaje nieuruchomione — wymaga decyzji właściciela; E1.5 wykonane.

## Aktualizacja po niezależnym audycie

Szczegóły: [audyt E0–E1 z 2026-12-22](audit-e0-e1-2026-12-22.md). Dodatkowe zadania przed uruchomieniem kolektora:

| ID | Zadanie | Status |
|---|---|---|
| E0.6 | Zebrać stan początkowy, wymiany wkładów i MC-20 oraz ustalić kompletność historii do hipotetycznego bilansu historycznego | Częściowo: brak wymian, po konfiguracji ok. 30–40% tuszu, ok. 50 wydruków wg pamięci; start około 01.07, przeważnie stale włączona, zanik zasilania niepotwierdzony; dokładny stan MC po konfiguracji i kompletność historii niepotwierdzone |
| E4.1 | Zważyć MC-20 przy zwykłej wymianie i nową przed instalacją; analogicznie PFI-1000 przy normalnych wymianach | Częściowo (2026-12-22): [pierwsze pomiary PGY/PC](measurements-e4-2026-12-22-pgy-pc.md); MC-20 oczekuje na dostawę i ważenie przy naturalnej wymianie; [metoda i ograniczenia](research-initial-fill-mc20.md) |
| A7 | Poprawić brak danych vs zero, kompletność historii i deduplikację; dodać testy przypadków brzegowych | Wykonane (2026-12-22) — null/invalid zamiast zera, flagi kompletności i dedupe pozycyjne; testy |
| A8 | Wymusić allowlistę pól i parametrów read-only, zabezpieczyć TLS i redakcję błędów; rozszerzyć testy | Wykonane (2026-12-22) — allowlisty IPP/zadań/getterów, TLS fail-closed (pin lub CA), redirect tylko na ten sam HTTPS host, redakcja błędów; testy |
| A9 | Rozdzielić lekki odczyt stanu od pełnej historii, dodać tryb bez sieci i testy awarii; zweryfikować zależności NAS | Wykonane (2026-12-22) — tryby `full`/`status`/`history`, `--dry-run`, `--total-timeout`, częściowe wyniki per źródło; testy. Uwaga NAS: brak `ipptool` (prototyp E3 offline nie ma klienta sieciowego; `read_printer.py` na NAS wymaga `ipptool` lub osobnego odczytowego adaptera IPP) |

## Realizacja A7–A9 (2026-12-22)

- **A7:** `TOTAL_INK=unavailable`/brak/invalid daje `None`, nie zero; `COST_PLN_GROSS` jest `None`; podsumowania mają `ok_unknown_ink_jobs`, `ok_cost_complete`, `ok_missing_color_fields` i nie wliczają braków jako zera. Historia ma `complete`, `stop_reason`, `missing_count`, `warnings`; deduplikacja używa pozycji logicznej `(JOBLOG_START_NUM, indeks)`, zachowuje dwa identyczne prawidłowe wpisy i wykrywa zmianę łącznej liczby wpisów, pustą stronę, brak postępu i limit stron. Wykryto zmianę schematu (brak pól rdzeniowych) i allowlistę pól zadania.
- **A8:** allowlista atrybutów IPP odrzuca m.in. `printer-location`, `printer-uuid`, `printer-uri-supported`; zadania eksportują tylko `JOB_FIELDS` (nieoczekiwane `SERIAL_NUM`/`DOC`/`USER` są usuwane); klient Remote UI jest fail-closed TLS: wymaga pinu SHA-256 (`--tls-pin-sha256`) albo pliku CA (`--tls-ca-file`), odrzuca przekierowania poza ten sam HTTPS host; `GETINFO=0` i `SBID` nie mogą być nadpisane przez `extra`, endpointy i parametry getterów mają allowlistę; komunikaty błędów są redagowane (bez hosta/IP).
- **A9:** `--mode full|status|history`: `status` wykonuje lekki odczyt IPP z `scripts/ipptool-status.test` (tylko wybrane atrybuty, bez logowania), `history` pomija IPP i pobiera Remote UI + historię na żądanie; `--dry-run` nie wykonuje sieci ani zapisu; `--total-timeout` ogranicza całą operację; błędy pojedynczych getterów/historii zwracają częściowe wyniki i wpisy w `errors` zamiast gubić całą sekcję. Testy: `python3 -m unittest discover -s tests -v` → **38 OK** (25 read_printer + 13 collector). Przykłady: `python3 scripts/read_printer.py --host <adres> --mode status --dry-run`; `--mode full --tls-pin-sha256 <64 hex>` dla Remote UI (pin uzyskać lokalnie z certyfikatu drukarki, poza repo); `--mode history --tls-ca-file <plik>`.

Preferowany następny krok: E0.4/E0.6 (stan początkowy i informacje właściciela); E2 w toku ([raport E2](e2-firmware-analysis.md): metadane pakietu Ver.2.5 → firmware 3.010 potwierdzone; payload `DATA000` do zdekodowania offline — GO dla analizy plików na dysku, STOP wyłącznie dla flashowania urządzenia); Shelly Plug PM Gen3: lokalny odczyt PM1 zweryfikowany 2026-12-25; do wykonania review adaptera, Faza 0 (stabilność pomiaru, 24–48 h) i przygotowanie E4 bez sterowania przekaźnikiem. Nie blokować prac z powodu niedostępnego SNMP; nie uruchamiać A5 przed decyzją właściciela. Miarą sukcesu jest wiarygodny bilans i nienaruszona jakość druku, nie tylko odczyt stanów tuszu.


### Przegląd gotowości do E4 (2026-12-22)

- E0 częściowo domknięte: dostęp z NAS potwierdzony; dokładny historyczny stan początkowy nieodzyskiwalny na podstawie obecnych danych. E1: źródła zasadniczo zinwentaryzowane; SNMP niewymagany. E2 zakończone w zakresie offline (no-go modyfikacji). E3 offline zakończone; E4 rozpoczęte w zakresie pomiarów fizycznych PGY/PC, bez uruchomionej ciągłej rejestracji.
- Niezależny test kodu z migawki `ebebda3`: 13/13 testów kolektora, 37/38 całego zestawu bez `ipptool` (błąd `test_status_mode_uses_local_status_test_file`, brak binarki); po zamockowaniu wyłącznie detekcji `ipptool` 38/38; test już mockuje wywołanie subprocess. Smoke-test offline: 2 zdarzenia, 0 ostrzeżeń. Nie wykonywano zapytań do urządzenia. Test nie jest niezależny od środowiska; należy zamockować także wykrycie zależności w teście, a nie ukrywać brak realnej binarki w produkcji.
- Rekomendowany następny pakiet prac przed dostawą miernika: przygotować odseparowany adapter live (bez uruchamiania na drukarce): odczyt Shelly RPC, bezpieczna ścieżka IPP na NAS (instalacja zależności dopiero po uzgodnieniu lub odczytowy klient Python z testami), konwersja do formatu kolektora, czas UTC i monotoniczny, jawne luki, rotacja/retencja, testy na fiksturach. Nie włączać harmonogramu A5. Obecny `collector.py` wyłącznie przetwarza dane wejściowe; nie ma wbudowanego klienta IPP/Shelly.
- Po dostawie: weryfikacja miernika i jego rzeczywistej częstotliwości aktualizacji, odczyt stanu drukarki z oceną wpływu zapytań na moc, ważenie nowej MC-20 i obecnej przy zwykłej wymianie. Po akceptacji właściciela uruchomić E4 (14–30 dni naturalnego użytkowania). E5–E8 oczekują na wyniki.
