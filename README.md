# Canon PRO-1000 — Print Guardian

**Status:** E0–E1 w toku — E1.5, E1.6, A7–A9, E2 offline i E3 offline wykonane; A5 nieuruchomione (decyzja właściciela); Shelly Plug PM Gen3 podłączony do sieci i zweryfikowany lokalnym odczytem read-only PM1 (2026-12-25, bez chmury i bez sterowania przekaźnikiem), E4/Faza 0 nieuruchomione · 2026-12-25<br>
**Cel:** zmniejszyć całkowite zużycie oryginalnego atramentu LUCIA PRO podczas konserwacji, zachowując drożność głowicy PF-10, jakość wydruku i niezawodność drukarki Canon imagePROGRAF PRO-1000.

## 1. Zasady projektu

- Najpierw obserwacja i pomiar, następnie optymalizacja; żadna hipoteza nie jest regułą produkcyjną przed walidacją.
- Preferujemy wydruki użyteczne nad pustymi wydrukami podtrzymującymi. Dodatkowy wydruk ma sens tylko wtedy, gdy jego całkowity koszt jest niższy od unikniętego zużycia.
- Pierwsze etapy są wyłącznie odczytowe: nie zmieniamy konfiguracji, nie wysyłamy zadań druku, nie inicjujemy czyszczeń, nie wyłączamy zabezpieczeń i nie modyfikujemy firmware.
- **Wyjątek właściciela (2026-12-22, jawny):** agent rekonesansu sieciowego (N) upoważniony do testów kontroli dostępu **well-formed** (odczyt endpointów bez logowania, BJNP/PIPS/IPP/IVEC GetStatus w tym `servicetype="counter"`). Nadal zakazane: exploity/fuzzing/malformed, brute-force/zgadywanie poświadczeń, zmiany konfiguracji/zadań druku/czyszczeń/zapisy EEPROM/firmware. Warunek: bez awarii i bez trwałej zmiany firmware. Szczegóły: [plan §0/§11](docs/plan-cleaning-research.md), [SESSION-HANDOFF](docs/SESSION-HANDOFF.md).
- Nie sterujemy odcinaniem zasilania. Ewentualny miernik energii służy wyłącznie monitorowaniu; blokada/ochrona funkcji przekaźnika przed przypadkowym użyciem.
- Automatyczne mieszanie pigmentu i test dysz pozostają włączone zgodnie z dotychczasową konfiguracją i rekomendacjami producenta; nie przestawiamy częstotliwości czyszczenia systemowego bez osobnej oceny bezpieczeństwa.
- Nie publikujemy IP, adresów MAC, numerów seryjnych, haseł, danych o sieci domowej, nazw dokumentów, oryginalnych zrzutów komunikacji ani binariów firmware w repozytorium. Do GitHub trafiają zanonimizowane metadane, kod i obliczenia.
- Agenci nie potrzebują stale działającego LLM; zbieranie danych, reguły sterowania, alarmy i zabezpieczenia powinny działać deterministycznie i lokalnie. Eksperymenty wymagające ingerencji w fizyczne urządzenie wyłącznie po świadomej decyzji właściciela.
- Nie są to oficjalne zalecenia serwisowe producenta; projekt nie gwarantuje oszczędności.

## 2. Stan wiedzy i dowody

### Udokumentowane przez Canona

PRO-1000 ma zwykłe czyszczenie, deep cleaning, system cleaning, automatyczny test dysz i wyświetlanie jego błędów, regulację częstotliwości system cleaning oraz automatyczne mieszanie atramentu w zbiornikach. Czyszczenie może zużywać wszystkie kolory, również Chroma Optimizer. Automatyczna konserwacja obejmuje także przygotowanie do druku i usuwanie pęcherzyków w układzie. Canon zaleca regularne mieszanie pigmentu mniej więcej raz w tygodniu. System Cleaning zużywa szczególnie dużo atramentu i pojemności MC-20; nie wywołujemy go dla samego eksperymentu. W razie problemu działamy według właściwej procedury diagnostyki dysz producenta.

Źródła:
- [Ustawienia automatycznej konserwacji](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/PL/UG/ug_changing_settings5700.html)
- [Zużycie atramentu i czyszczenie](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/BG/bg-037.html)
- [Procedura konserwacji](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/BG/bg-035.html)
- [System Cleaning](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/BG/bg-045.html)
- [Wydruk testu dysz](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/BG/bg-041.html)

### Niezależny eksperyment (hipotezy do sprawdzenia)

[DivinePictures, badanie zużycia atramentu](https://divinepictures.eu/2020/10/06/canon-imageprograf-pro-1000-maintenance-ink-wastage/) — autor ważył kasetę konserwacyjną precyzyjną wagą, przede wszystkim na firmware 2.040. Poniżej masy odpadu przypisywanego przygotowaniu do wydruku po różnych przerwach; wyniki nie obejmują niewielkiego odpadu po samym wydruku.

| Przerwa | Zmierzona masa odpadu |
|---|---:|
| do 6 h | 0 g |
| ok. 6 h lub dłużej | 0,9 g |
| ok. 12 h lub dłużej | 1 g |
| 24 h | 2 g |
| 2 dni | 2 g |
| 3 dni | 3,17 g |
| 11 dni | 3,3 g |

Autor zaobserwował osobne zdarzenia związane z włączeniem urządzenia oraz pierwszym wydrukiem, ok. 8,2 g odpadu przy zwykłym czyszczeniu (w opisanym pomiarze) i jednostkowy cykl ok. 58 g przy firmware 2.050 po wcześniejszej utracie zasilania oraz wymianie MC-20. Przyczynę ostatniego zdarzenia pozostawił niewyjaśnioną. Wyniki dotyczą pojedynczej drukarki, określonych wersji firmware i warunków; nie są uniwersalnymi progami, nie są pomiarami ml i nie uzasadniają wyłączania zabezpieczeń. Odparowywanie wpływa na wyniki ważenia.

### Dłuższy postój: stan zasilania

Hipoteza H-PWR: pozostawienie włączonego urządzenia może uniknąć części czynności związanych z ponownym uruchomieniem, ale nie jest dowodem niższego łącznego zużycia konserwacyjnego. Rozróżniamy trzy stany: włączona/czuwanie, wyłączona przyciskiem z podłączonym zasilaniem oraz wyłączona i fizycznie odłączona. Nie mieszamy ich w analizie.

- Canon wymaga użycia przycisku ON do wyłączenia, odczekania aż kontrolka POWER zgaśnie, dopiero potem można odłączyć kabel. Nie odłączamy zasilania w trakcie pracy, czyszczenia lub migania kontrolki.
- Według dokumentacji pobór w minimalnym stanie czuwania to maks. 1,1 W, a po wyłączeniu do 0,3 W. Dla 14 dni w tych stanach to odpowiednio ok. 0,37 i 0,10 kWh (bez aktywnej konserwacji). Nie ma uzasadnienia energetycznego dla agresywnego odcinania zasilania w celu oszczędzania tuszu.
- Kanon roboczy: podczas regularnego używania pozostawić dostępność drukarki; podczas planowanej dłuższej nieobecności dopuszczalne jest prawidłowe wyłączenie przyciskiem i pozostawienie wtyczki. Jeśli trzeba odłączyć prąd ze względów bezpieczeństwa, zrobić to zgodnie z instrukcją. Nie mamy jeszcze dowodu, który stan daje mniejsze łączne zużycie atramentu po 14 dniach.
- Nie prowokujemy awarii zasilania ani nie powtarzamy cykli włączania w celu testowania. Porównujemy naturalnie występujące przerwy, warunki środowiskowe, stan dysz, energię i koszt konserwacji przed/po wznowieniu pracy. Jeśli wyniki są niejednoznaczne, pozostają niejednoznaczne.
- Metryka porównawcza: całe okno czasowe od ostatniego zakończonego wydruku do następnego użytecznego wydruku włącznie; uwzględnia wszystkie koszty, nie tylko zdarzenia podczas postoju.

Źródła:
- [Canon: zasady odłączania zasilania](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/BG/Bg-Sm_Page5.html)
- [Canon: włączenie/wyłączenie](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/PL/BG/bg-025.html)
- [Canon: specyfikacja zasilania](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/SL/BG/bg-076.html)
- [Canon: zarządzanie zasilaniem w sterowniku](https://ij.manual.canon/ij/webmanual/PrinterDriver/W/PRO-1000%20series/1.0/PL/PPG/dg-c_power.html), w szczególności ograniczenie automatycznego wyłączania przy użytkowaniu w sieci.

## 3. Architektura i ścieżki badawcze

```mermaid
flowchart TD
    P[Canon PRO-1000] --> I[IPP / SNMP / Remote UI - odczyt]
    P --> A[Canon Accounting Manager - historia]
    P --> E[Miernik energii - pomiar bez sterowania]
    H[Temperatura i wilgotność] --> D[Local collector / baza zdarzeń]
    I --> D
    A --> D
    E --> D
    D --> R[Deterministyczna klasyfikacja zdarzeń i raport]
    R --> S[Rekomendowany termin użytecznego wydruku]
    R --> Q[Alarmy i kontrola jakości]
```

**Sieć:** Canon dokumentuje HTTP/HTTPS, SNMP, IPP/IPPS, Bonjour i RAW. Najpierw odczytujemy dostępne atrybuty IPP, standardowe obiekty Printer-MIB SNMP i dane Remote UI w autoryzowanym trybie. Nie zakładamy, że każdy licznik lub status jest dostępny ani że poziomy są dokładne. Nie wykonujemy SNMP SET ani nie włączamy dodatkowych usług na drukarce.

- [Canon — udokumentowane porty](https://faq.canon.jp/app/answers/detail/a_id/102337/)
- [Canon — funkcje Remote UI](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/AFG/afg_remoteui_0102.html)
- [Home Assistant IPP](https://www.home-assistant.io/integrations/ipp/)
- [CUPS ipptool](https://www.cups.org/doc/man-ipptool.html)
- [Prometheus SNMP Exporter — printer_mib](https://github.com/prometheus/snmp_exporter/blob/main/generator/generator.yml)
- [Libinklevel](https://libinklevel.sourceforge.net/) — zgodność z PRO-1000 niepotwierdzona; test dopiero jeśli IPP/SNMP nie wystarczą.

**Accounting Manager:** oficjalny program pozwala gromadzić i eksportować historię zadań oraz szacunkowe użycie atramentu na wydruk. Według Canona średni błąd w jego warunkach pomiarowych to ±15%, a wymuszone odprowadzenia atramentu podczas czyszczenia nie są uwzględniane. Nie odejmujemy zatem bezkrytycznie szacunków z różnych źródeł. Sprawdzić dostępność logu fizycznie zakończonych zadań, w tym testów dysz. Status CUPS niekoniecznie oznacza fizyczne zakończenie druku.
- [Accounting Manager — funkcje](https://ij.manual.canon/ij/webmanual/AccountingManager/W/1.0/EN/ACM/tp183002.html)
- [Eksport logów z macOS](https://ij.manual.canon/ij/webmanual/AccountingManager/M/CO/EN/ACM/tp183525.html)
- [Accounting Manager macOS](https://my.canon/en/support/0200770109) — przed instalacją potwierdzić właściwą wersję systemu.

**Pomiar energii:** lokalny miernik o możliwie częstym i stabilnym próbkowaniu (docelowo 1–5 sekund, jeśli możliwe); odczyt mocy i energii bez sterowania przekaźnikiem. Najpierw zarejestrować bez etykiet, następnie korelować zdarzenia z kolejką druku i oficjalnymi komunikatami. Sprawdzić czy okresowe zapytania do drukarki same zmieniają jej stan; częstotliwość odczytów ograniczyć do minimum koniecznego. Nie traktować mocy ani dźwięku jako pomiaru ml tuszu; służą klasyfikacji.

**Pomiar odpadu:** rejestrować szacowaną pojemność MC-20 raportowaną przez drukarkę, zważyć nową kasetę przed instalacją i zużytą przy normalnej wymianie, z zachowaniem instrukcji i uwzględnieniem odparowywania. Nie wyjmować kasety wielokrotnie do eksperymentów bez potwierdzenia bezpieczeństwa przez producenta. [Instrukcja wymiany MC-20](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/PL/BG/bg-047.html).

**Firmware:** osobny tor eksperymentalny. Producent publikuje pakiety aktualizacji; w historii aktualizacji znajduje się optymalizacja zużycia CO podczas konserwacji. Agent ma offline rozpoznać strukturę legalnie dostępnego pakietu, jego metadane i dostępne parametry, oraz porównać opublikowane informacje o wersjach. Nie instalujemy aktualizacji, nie próbujemy uzyskać powłoki systemowej drukarki, nie obchodzimy zabezpieczeń, nie modyfikujemy firmware ani układu. Nie publikujemy zastrzeżonych plików. Jeśli dane są niedostępne, zamykamy tor jako niepotwierdzony i kontynuujemy analizę zewnętrzną. [Historia aktualizacji Canon](https://www.canon.com.au/support/sims-content?cid=08EAEFFC669248839740FD89D7F8904A&ctype=fa&pid=b4165744e9464cf58e73227b12bb58f0).

## 4. Model danych i ocena wyników

Zdarzenia: timestamp UTC i strefa, typ, źródło, wiarygodność, wersja firmware, stan zasilania, czas od ostatniego potwierdzonego wydruku, stan i czas zadania, rozmiar/powierzchnia, media, szacunkowe zużycie wg kolorów (jeśli dostępne), stan MC-20, poziomy tuszu, moc/energia, temperatura/wilgotność, wynik testu dysz, wymiany materiałów, zaniki zasilania, adnotacja operatora. Brak danych zapisujemy jako brak, nie zero. Surowe dane lokalnie; repozytorium tylko anonimizowane próbki, kod i wyniki.

Klasy zdarzeń: idle, startup, print_preparation, print, print_finished, maintenance_candidate, confirmed_cleaning (jeśli potwierdzony), ink_agitation_candidate, consumable_change, power_loss, error, unknown. Nie wymuszać klasyfikacji niejednoznacznego sygnału.

Ocena: koszt tuszu zużytego na konserwację + koszt materiałów dodatkowych, koszt eksploatacji MC-20 i energii, znormalizowane do porównywalnego użytkowania (np. tydzień, liczba wydruków i ich powierzchnia). Stosować cenę za ml, nie utożsamiać masy odpadu z objętością bez kalibracji gęstości. Raportować niepewność, liczbę próbek i zakłócenia; minimum kilka powtórzeń naturalnych warunków przed wyciąganiem wniosków.

Bramka jakości: brak wzrostu defektów dysz, liczby awaryjnych czyszczeń i błędów, brak pogorszenia wydruków kontrolnych, dodatnia oszczędność netto. Jeśli nie można wiarygodnie wykazać poprawy, nie wdrażać automatyzacji.

## 5. Etapy i definicje ukończenia

| Etap | Zakres | Kryterium ukończenia |
|---|---|---|
| E0 | Inwentaryzacja modelu, firmware, połączenia i ustawień | Zapis stanu bazowego, bez zmian |
| E1 | Weryfikacja odczytów IPP/SNMP/Remote UI | Mapa udokumentowanych danych, jednostek i rozdzielczości; lista niedostępnych pól |
| E2 | Analiza firmware offline | Raport z dowodami, ograniczeniami i wynikiem go/no-go |
| E3 | Lokalny prototyp kolektora i pomiaru energii | Testy na przykładowych danych, odporność na błędy i brak zasilania, odczyt-only |
| E4 | Baseline 14–30 dni | Naturalne użytkowanie; zsynchronizowane pomiary, logi i kontrola jakości |
| E5 | Klasyfikacja i audyt hipotez | Macierz sygnatur, oznaczenie niepewności (w tym wpływ 24/48/72 h i postojów 14 dni) |
| E6 | Kontrolowane porównanie strategii | Jedna zmienna naraz, bez wymuszania czyszczenia; wymierny koszt całkowity i bramka jakości |
| E7 | Tryb rekomendacji | Propozycje momentów użytecznych wydruków, brak druku automatycznego, dziennik decyzji |
| E8 | Opcjonalna automatyzacja | Dopiero po akceptacji właściciela i potwierdzonych oszczędnościach; właściwy papier, poprawny stan, brak błędów, weryfikacja fizycznego zakończenia i limit prób |

W E6 odróżniać częstotliwość, łączną powierzchnię, typ papieru, temperaturę, wilgotność, wymiany atramentów i kasety, stan zasilania, firmware i czas od ostatniego wydruku. Nie wywoływać długich przerw dla produkowania danych kosztem zdrowia głowicy. Porównywać obserwacje naturalnych przerw oraz ostrożnie planowane sesje o normalnej częstotliwości w bezpiecznych warunkach.

## 6. Przygotowanie pracy agentów

- **Agent A (E0–E1):** zinwentaryzować dane i oficjalne interfejsy urządzenia. Opracować odczytowy PoC (jedna wskazana drukarka, ograniczony polling, brak zmian). Raport: identyfikator pola, źródło, jednostka, rozdzielczość, realny przykładowy odczyt lub brak, potencjalne skutki polling.
- **Agent B (E2):** zbadać publiczne informacje, pakiety aktualizacji i dostępne otwarte biblioteki. Raport: źródła, wersje, zakres obserwowalności i ograniczenia, żadnych eksperymentów na fizycznej drukarce.
- **Agent C (E3–E4):** zaprojektować rejestrację pomiarów i model danych, zaproponować prostą integrację z istniejącym Home Assistant, prototyp najpierw na danych symulowanych. Raport: format logów, próbkowanie, identyfikacja zdarzeń, testy i bezpieczna procedura baseline.

Koordynator scala wyniki; nie mnoży osobnych globalnych instrukcji projektu. Powyższe etapy są wstępne, żaden nie jest jeszcze wykonany. Nie wprowadzamy zależności od konkretnego stosu bazodanowego przed weryfikacją interfejsów oraz faktycznych wymagań.

## 7. Otwarte pytania

1. Jaką wersję firmware posiada badany egzemplarz? Jakie opcje konserwacji są skonfigurowane?
2. Czy IPP/SNMP/Remote UI pozwalają odczytać szczegółowe poziomy, MC-20, przyczynę stanu i fizycznie ukończone zadania?
3. Czy odpytywanie budzi urządzenie, wpływa na jego zachowanie lub utrudnia druk?
4. Czy zdarzenia startup, preparation i system maintenance mają rozróżnialną sygnaturę?
5. Czy przerwa od wydruku, łączna powierzchnia, stan zasilania, wymiana atramentu lub kasety, temperatura/wilgotność i firmware rzeczywiście przewidują koszt czyszczenia?
6. Czy użyteczny lub mały wydruk rzeczywiście zmienia obserwowane wyzwalacze i korzysta z właściwych kanałów? Czy jest korzystniejszy od pozostawienia drukarki w spoczynku?
7. Jak nieinwazyjnie weryfikować szacunki konserwacji, gdy wskaźnik MC-20 jest zbyt zgrubny?

## 8. Najbliższy krok

**Bieżąca lista wykonawcza:** [Plan E0–E1 — dostęp i inwentaryzacja danych](docs/plan-e0-e1.md). Status szczegółowych zadań i kryteria ukończenia utrzymujemy w tym dokumencie. Wyniki odczytu i raport E1.6: [Inwentaryzacja E1.1–E1.6 — Remote UI, IPP i wybór źródeł](docs/inventory-e1.md). Plan przekrojowy wiedzy o czyszczeniach (research + firmware offline + sterownik + sieć read-only + service mode + pomiary): [Plan badań nad czyszczeniami](docs/plan-cleaning-research.md). Baza wiedzy o zużyciu tuszu w czyszczeniach (znalezisko, niezweryfikowane na sprzęcie — baza do czasu walidacji): [Zużycie tuszu w czyszczeniach](docs/ink-consumption-cleaning.md). **Handoff sesji (stan/next steps dla nowej sesji): [SESSION-HANDOFF](docs/SESSION-HANDOFF.md).**

**Sesja wznowiona 2026-12-22 (wieczór):** firmware w pełni zdekodowany (98 MB) + słownik NVRAM konserwacji (tor F); manual przeszukany bez tokenów (fitz + Vision OCR), glossary PC/CT definitywnie brak, transkrypcje 12–15 (tory T/M); dostępność Service Tool rozstrzygnięta (tor ST); **głęboki rekonesans sieciowy N zakończony** — SNMP otwarty + cache IVEC bez auth, **IVEC counter = skumulowane zużycie** (nowy element bilansu), **liczniki czyszczenia tylko EEPROM/service mode**, eksport historii 1 żądaniem, sesja RUI bez hasła (nota bezpieczeństwa). Ustalenia: [plan §11](docs/plan-cleaning-research.md), [baza zużycia §8e–8h](docs/ink-consumption-cleaning.md), [SESSION-HANDOFF](docs/SESSION-HANDOFF.md).

Etapy E0–E1 są w toku: E1.5 wykonane (obserwacja właściciela przy pojedynczym zapytaniu IPP: ekran się nie załączył, brak dźwięków), E1.6 wykonane, prototyp E3 offline wykonany: [E3 — prototyp kolektora i pomiaru energii](docs/e3-prototype.md). Shelly Plug PM Gen3 podłączony do sieci (mDNS `_shelly._tcp`) i zweryfikowany lokalnym odczytem read-only PM1 (2026-12-25): model `S3PL-30116EU`, gen 3, fw `1.7.99` (dostępna aktualizacja `2.1.1`), `auth_en=false`, chmura rozłączona, Matter nieskonfigurowany, RSSI ok. -64 dBm; z podłączoną drukarką w spoczynku `apower` ok. 9–13 W (229,5 V, 0,086 A), `aenergy.total` 1,063 Wh przy pierwszym odczycie. Szczegóły i dowód: [plan §10.11](docs/plan-cleaning-research.md). Następny krok: E2 offline (analiza publicznego firmware) i E0.4/E0.6; przygotowanie E4 (baseline 14–30 dni) i Faza 0 — po decyzji właściciela, bez sterowania przekaźnikiem. Cykliczne odpytywanie drukarki (A5) pozostaje nieuruchomione do decyzji właściciela. Nie podejmować żadnej automatycznej akcji wydrukowania lub zmiany konfiguracji.


### E0 — dostęp do sieci (diagnostyka wstępna)

Canon dokumentuje Wi-Fi wyłącznie w paśmie 2,4 GHz (802.11b/g/n), WPA2-PSK/AES oraz przewodowy Ethernet 10/100 Mb/s. Brak WPA3 w specyfikacji. Nie można jednocześnie używać trybu przewodowego i bezprzewodowego. W razie problemu z Wi-Fi: sprawdzić widoczność sieci, zgodność zabezpieczeń, hasło, DHCP, filtr MAC oraz aktualny stan połączenia i uzyskanie adresu na LCD. Dedykowany kompatybilny SSID (2,4 GHz, WPA2/AES, kanał 1/6/11, 20 MHz) jest propozycją diagnostyczną, nie zweryfikowaną konfiguracją konkretnego routera; nie obniżać zabezpieczeń głównej sieci. Preferowany Ethernet, o ile dostępny fizycznie, dla stabilnych pomiarów. Po połączeniu należy sprawdzić dostęp z hosta kolektora (nieizolowana sieć lub odpowiednie reguły dostępu) bez wystawiania drukarki do internetu.

- [Specyfikacja sieciowa Canon](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/BG/bg-076.html)
- [Menu ustawień i odczytu LAN](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/PL/UG/ug_changing_settings0300.html)
- [Diagnostyka WPA/WPA2](https://ij.manual.canon/ij/webmanual/Tutorial/PRO-1000%20series/RO/TRL/trl-t5024-b.html)
- [Ograniczenia połączeń](https://ij.manual.canon/ij/webmanual/Tutorial/PRO-1000%20series/EN/TRL/trl-a0002.html)

Dalsza diagnostyka: gdy SSID jest widoczny, sprawdzić przede wszystkim WPA2-only zamiast trybu mieszanego WPA2/WPA3 oraz PMF opcjonalne (Capable), a nie wymagane (Required). Preferować dodatkowy niezablokowany SSID z silnym hasłem i AES, bez zmiany głównej sieci. Tryb gościnny ograniczony do internetu nie nadaje się do lokalnego kolektora. Jeżeli problem utrzymuje się, sprawdzić zgodność 802.11b/g/n oraz logi uwierzytelnienia i DHCP routera. Parametry konkretnej sieci pozostają prywatne.

Stan (2026-12-22): po ponownej diagnostyce drukarka jest widoczna i osiągalna z głównej sieci. Odpowiada Remote UI (HTTP 200) i ogłasza się przez Bonjour; otwarte są porty HTTP/HTTPS, IPP, LPD i RAW. Pojedyncze zapytanie IPP `Get-Printer-Attributes` zwróciło `successful-ok`: model `Canon PRO-1000 series`, firmware `3.010`, stan `idle` oraz ostrzeżenia `marker-supply-low-warning` i `marker-waste-almost-full-warning`. Remote UI (odczyt tylko-do-odczytu) potwierdził pełne menu i ekrany: status `Ready to print.`, 11 tuszy na 10%, PC na 20%, MC na 80%, system `3.010`, połączenie bezprzewodowe WPA2-AES (sygnał 59%, jakość łącza 66%), 5 wpisów historii błędów oraz pełną historię zadań: 47 wpisów (37 `OK`, 10 `CANCEL`, zakres 01/07/2026–24/11/2026; dla OK łącznie 27,046 ml, rozbicie na 12 kolorów). Anulowane wpisy mają `TOTAL_INK = 0`, ale niezerowe `USED_AREA`. Canon Accounting Manager (1.6.7) wyeksportował 14 zapisanych zadań z lipca 2026 (7 Complete, 7 Canceled, 43 kolumny); wszystkie 14/14 korelują z Remote UI po korekcie czasu +1 h, ale magazyn aplikacji jest niekompletny (USB, brak 33 zadań z Remote UI). IPP nie udostępnia liczników czyszczenia ani historii zadań; Remote UI również nie pokazuje licznika czyszczeń ani częstotliwości system cleaning. Liczniki `ut_get_use_record` zwracają niespójne wartości — wymagają weryfikacji. Port SNMP jest zamknięty lub filtrowany, a ICMP nie odpowiada. Kolejka CUPS przez Bonjour `_ipps._tcp` nadal pokazuje `Offline`, choć bezpośredni IPP po IPv4 działa. Dostęp z hosta kolektora (NAS) potwierdzony (2026-12-22, E0.3): panel `HTTP 200` i pojedyncze IPP `successful-ok` z NAS. E1.5 wykonane: pojedyncze zapytanie IPP 15:46:33 (284 ms, `successful-ok`, `idle`, firmware `3.010`) nie wybudziło ekranu ani nie wywołało dźwięku. Właściciel zakupił miernik Shelly Plug PM Gen3 (Matter, Wi-Fi, 16A, 3680W); sprzęt jeszcze nieinstalowany — wyłącznie monitorowanie, bez sterowania przekaźnikiem. Agent nie zmieniał konfiguracji routera ani urządzenia, nie wysłał zadania druku ani nie uruchomił czyszczenia. W planie E0–E1 na końcu dopisano zadania A1–A6: lokalne skrypty automatyzujące odczyt bez udziału LLM/tokenów. E3 prototyp offline wykonany (2026-12-22, `scripts/collector.py`, 21 testów OK, odporność na błędy i utratę zasilania, bez sieci); E1.6 wykonane (macierz dostępności danych i minimalny zestaw źródeł w inwentaryzacji). Następny krok: E0.4/E0.6 (dane właściciela/stan początkowy); po instalacji Shelly test odczytu energii i przygotowanie E4. A5 (cykliczny odczyt) pozostaje nieuruchomione. Pełny eksport z Accounting Manager wymaga ponownego pobrania logów z sieciowej drukarki w aplikacji (obecnie magazyn USB ma tylko 14 zadań). Szczegóły: [inwentaryzacja E1.1–E1.6](docs/inventory-e1.md), [plan E0–E1](docs/plan-e0-e1.md), [badanie miernika](docs/research-e3-power-meter.md), [audyt E0–E1](docs/audit-e0-e1-2026-12-22.md).

**Odczyt bez LLM (oszczędność tokenów):** `python3 scripts/read_printer.py --host <adres-drukarki>` (opcjonalnie `PRINTER_HOST`) wykonuje deterministyczny odczyt IPP i getterów Remote UI, zapisuje zanonimizowane `local-data/readout-*.json` i `local-data/jobs-*.csv` (katalog ignorowany przez Git) oraz wylogowuje sesję. Skrypt nie wykonuje żadnych setterów ani zadań druku; testy: `python3 -m unittest discover -s tests -v`. Domyślnie dolicza do każdego zadania koszt tuszu brutto według stawki **235 zł / 80 ml** (`COST_PLN_GROSS`; można nadpisać `--ink-price-gross-pln` i `--ink-tank-ml`); dla 37 zadań OK daje to 79,4475 zł brutto (tylko tusz). Szczegóły w [planie E0–E1](docs/plan-e0-e1.md).

**Stan faktyczny po audycie (2026-12-22):** lokalny agent wykonał odczyty sieciowe na rzeczywistej drukarce i przetestował ręczny skrypt; nie przeprowadzono kontrolowanych eksperymentów zużycia konserwacyjnego, nie uruchomiano czyszczeń ani zadań druku. Niezależny audyt kodu (commit `23649d5`): 8/8 istniejących testów przechodzi, ale stwierdzono ryzyka jakości danych i prywatności (A7–A9); skrypt `read_printer.py` nie jest zatwierdzony do cyklicznego monitoringu. Szczegóły, warunkowy bilans historyczny i priorytety: [audyt E0–E1 z 2026-12-22](docs/audit-e0-e1-2026-12-22.md). Stan po dalszych pracach: E0.3 wykonane (NAS osiąga panel i IPP), E1.5 wykonane (obserwacja właściciela przy pojedynczym zapytaniu IPP 15:46:33: ekran się nie załączył, brak dźwięków; IPP `successful-ok` 284 ms, stan `idle`, firmware `3.010`), E1.6 wykonane, A7–A9 wykonane (38 testów OK), E2 offline wykonane (metadane pakietu; payload nieczytelny, no-go dla modyfikacji), prototyp E3 offline wykonany (`scripts/collector.py`, 21 testów OK). Zakupiono miernik Shelly Plug PM Gen3 (Matter, Wi-Fi, 16A) — jeszcze nieinstalowany; używać wyłącznie do monitorowania, bez sterowania przekaźnikiem. A5 pozostaje nieuruchomione do decyzji właściciela.

**A7–A9 (poprawki audytu, 2026-12-22):** `scripts/read_printer.py` ma allowlisty pól IPP/zadań/getterów, fail-closed TLS Remote UI (`--tls-pin-sha256` lub `--tls-ca-file`), redakcję błędów, jawne flagi kompletności historii, tryby `--mode full|status|history`, `--dry-run` i `--total-timeout`. Testy: `python3 -m unittest discover -s tests -v` → **38 OK**. Szczegóły w [planie E0–E1](docs/plan-e0-e1.md).

**E2 — firmware offline (2026-12-22):** przeanalizowano oficjalny pakiet Canon AU Printer Firmware Updater Ver.2.5 (`fuu_-win-pro_1000-2_5-ea7.exe`): zasób `BINARY/DATA000` 290 319 204 B, metadane `PRO-1000 series` / `VER000=3.010` / `MD5000=MD5(DATA000)`; payload bez czytelnych stringów, wynik go/no-go: metadane tak, modyfikacja/instalacja/nieoficjalny dostęp sieciowy nie. Szczegóły: [E2 — analiza firmware](docs/e2-firmware-analysis.md).

**Prototyp kolektora E3 (offline):** `python3 scripts/collector.py --input tests/fixtures/e3_simulated.json --dry-run` waliduje symulowane dane IPP/Remote UI i próbki energii bez zapisu i bez sieci; zapis trafia do `local-data/collector/` (poza repo) w append-only `events.jsonl` i atomowe `summary.json`. Testy: `python3 -m unittest discover -s tests -v`. Szczegóły i ograniczenia: [E3 — prototyp kolektora i pomiaru energii](docs/e3-prototype.md).
