# E3 — dobór miernika i protokół weryfikacji (2026-12-22)

Status: rekomendacja do pilotażu; **2026-12-22 właściciel zakupił Shelly Plug PM Gen3 (opis: inteligentne gniazdko pomiaru energii, Matter, Wi-Fi, 16A, 3680W)** — sprzęt podłączony do sieci i zweryfikowany lokalnym odczytem read-only PM1 (2026-12-25, bez chmury i bez sterowania przekaźnikiem); szczegóły [plan §10.11](plan-cleaning-research.md). Uzupełnia README i audyt E0–E1, nie zmienia kodu ani planu aktywnego agenta E3.

Aktualizacja po zakupie: przed instalacją potwierdzić dokładny wariant urządzenia i czy występuje funkcja przekaźnika (opis sprzedawcy bywa mylący). Zgodnie z zasadami projektu miernik służy wyłącznie do monitorowania; nie używać sterowania przekaźnikiem ani odcinania zasilania drukarki. Odczyt lokalny (RPC/MQTT), bez wymogu chmury; po podłączeniu sprawdzić stabilność próbkowania i zgodność całki mocy z `aenergy` bez wymuszania cykli drukarki.

**Status na 2026-12-22:** instalacja miernika zaplanowana na **2026-12-23**; do tego czasu temat miernika jest zamknięty — bez dalszej konfiguracji, testów i zapytań do urządzenia.

## 1. Dobór sprzętu

Kandydat: **Shelly Plug PM Gen3 (EU, bez przekaźnika)**. Nie mylić z Plug S/M Gen3 z funkcją przełączania. Wi-Fi, lokalny RPC, MQTT, odczyt mocy czynnej i energii; integracja z HA opcjonalnie do wizualizacji. Cena zaobserwowana 2026-12-22: ok. 90 PLN brutto (zmienna). Producent potwierdza brak przekaźnika; opis niektórych sprzedawców może być mylący. Przed zakupem sprawdzić właściwy model i zgodność gniazda z instalacją.

Canon podaje maks. 34 W podczas druku, 1,1 W w minimalnym stanie gotowości, 2,5 W przy wszystkich portach oraz 0,3 W przy wyłączeniu. Ważny jest zakres małych mocy oraz opóźnienie raportowania, nie maksymalne obciążenie miernika. Nie potwierdzono dokładności i wewnętrznego interwału aktualizacji kandydata w interesującym zakresie; wybór warunkowy. Odróżnić rozdzielczość wskazania, dokładność, częstotliwość wewnętrznych pomiarów i interwał odpytywania.

## 2. Kolektor E3

- Lokalny GET do miernika (nie do drukarki): `/rpc/PM1.GetStatus?id=0`. Sprawdzić dostępność komponentu na konkretnym egzemplarzu.
- Odczyt wstępnie co 1 s, konfigurowalny w zakresie 1–5 s. Zapis surowego `apower` [W], `aenergy.total` [Wh], opcjonalnie `aenergy.by_minute` [mWh], `minute_ts`, `voltage`, `current`, ewentualnie `pf` i błędów. Bez zmian konfiguracji oraz zerowania licznika. Webhook zmian mocy ma w dokumentacji próg ≥1 W i ≥5%, więc nie polegać wyłącznie na nim.
- Czas UTC/NTP i zegar monotoniczny; zapisywać czas wysłania i odbioru, opóźnienie, status odczytu. Brak danych nie jest zerem mocy. Rozróżniać luki, restart i reset licznika; bez ukrytej interpolacji. Identyczne wartości nie dowodzą świeżości próbek. Proste pliki lub SQLite na NAS, HA jako warstwa wizualizacji. Bez adresów prywatnych i sekretów w repo.
- Odseparować odpytywanie miernika od odczytów IPP/Remote UI drukarki (te pozostają ograniczone, żeby nie zaburzać stanu drukarki). Dane drukarki i kolejkę druku korelować po wspólnym czasie.
- Pomiar energii do wykrywania zdarzeń, nie do przeliczania W/Wh na ml. Nie zakładać, że wszystkie cykle dają rozróżnialną sygnaturę.

## 3. Bramki pilotażu (najpierw bez drukarki)

1. Prototyp bez sprzętu: symulacja przebiegów, opóźnień, timeoutów, braków, resetów, duplikacji danych; testy jednostek.
2. Po zakupie: sprawdzić odczyt lokalny i stabilność przez co najmniej dobę. Próba na innych bezpiecznych, standardowych odbiornikach o małej mocy (zakres ok. 1–30 W), nie wymuszać cykli drukarki. Jeśli potrzebna dokładność bezwzględna, porównać z odpowiednim zweryfikowanym miernikiem referencyjnym. Nie traktować nominalnej mocy urządzenia jako wzorca.
3. Rejestrować momenty zmiany obciążenia i obserwowane opóźnienie wykrycia, częstotliwość rzeczywistej aktualizacji, luki i rozrzut odczytów. Docelowo stabilne 1–5 s; jeżeli kryterium niespełnione, zmniejszyć oczekiwaną rozdzielczość albo rozważyć inny sprzęt. Porównać całkę W po czasie z przyrostem Wh i dostępnymi minutowymi agregatami. Zgodność potwierdza spójność, a nie kalibrację bezwzględną.
4. Instalacja po zgodzie właściciela: wyłączyć drukarkę przyciskiem, poczekać aż lampka POWER zgaśnie, dopiero odłączyć przewód i podłączyć za pośrednictwem miernika; włączyć zwyczajnie. Zaznaczyć zdarzenie instalacji w logach. Nie wymuszać wielokrotnych odłączeń lub czyszczeń. Włączenie może powodować konserwację.
5. E4: 14–30 dni naturalnej pracy; audyt klasyfikowalności zdarzeń, wpływu luk i niepewności.

## 4. Ważenie tuszu bez dodatkowych cykli (uzupełnienie wcześniejszego audytu)

Canon wyraźnie zaleca pozostawienie włożonego zbiornika do następnej wymiany. W procedurze wymiany po zamknięciu pokrywy jest ładowanie atramentu (ok. 1–2 min) oraz, zależnie od ustawień, mieszanie. Instrukcja nie rozstrzyga konsekwencji natychmiastowego ponownego włożenia tej samej kasety; nie podejmować takiej próby na potrzeby ważenia. Nie wyjmować MC-20 eksperymentalnie.

- Posiadane pełne kasety zważyć w oryginalnym opakowaniu i zapisać osobną masę brutto; nie otwierać tylko dla ważenia.
- W zwykłej procedurze wymiany zważyć nowy zbiornik po rozpakowaniu, tuż przed włożeniem, i stary bezpośrednio po wyjęciu. Przestrzegać instrukcji, wymieniać pojedynczo, nie dotykać złącza ani styków, nie przedłużać przerwy z wyjętym zbiornikiem.
- Zalecana rozdzielczość wagi 0,1 g; weryfikować powtarzalność. Pole: data, kolor, typ/partia, masa g, opakowanie tak/nie, stan wskaźników, warunki pomiaru. Nie porównywać mas z opakowaniem i bez. Różnice egzemplarzy oraz gęstość atramentów ograniczają konwersję g na ml; wynik pierwszej wymiany obejmuje również napełnienie początkowe układu, a nie wyłącznie druk i konserwację.
- MC-20 ważyć nową i zużytą przy normalnej wymianie; parowanie i różnica masy obudów ograniczają interpretację. Wartości procentowe nie są skalą liniową ml.

### Uzupełnienie: niezależne obserwacje wyjmowania/wymiany PFI-1000

- [DivinePictures](https://divinepictures.eu/2020/10/06/canon-imageprograf-pro-1000-maintenance-ink-wastage/): na firmware 2.040 autor mierzył przede wszystkim masę MC-20; przy dwóch wymianach zbiorników atramentu nie zaobserwował dodatkowego odpadu. W późniejszej obserwacji po czterech wydrukach A3 i wymianie GY w trakcie serii, z długim mieszaniem, odnotował ok. 5 g odpadu, lecz nie wyodrębnił przyczyny. Brak odpadu w dwóch przypadkach nie potwierdza braku poboru atramentu do układu ani bezpieczeństwa ponownego montażu tego samego zbiornika.
- [Chanmasa Studio](https://www.chanmasa-studio.com/canon_pro1000_1/): ważenie 12 zbiorników przed pierwszą konfiguracją i po niej, firmware 3.020; nie opisano problemów z ponownym montażem ani osobnego pomiaru odpadu wywołanego przez sam demontaż.
- [Precision Colors](https://www.precisioncolors.com/Pro-1000-FAQ.html): opis okresowego ważenia zbiorników w kontekście napełnianych wkładów, nie jest to potwierdzenie producenta ani kontrolowany test bezpieczeństwa oryginalnych wkładów.
- [Luminous Landscape](https://forum.luminous-landscape.com/index.php?topic=115399.0): uczestnik opisuje badanie z ważeniem zbiorników i MC-20 dla serii wydruków oraz korelacją z księgowaniem Canon; wyraźnie zaznacza niezgodność wyjmowania przed opróżnieniem z zaleceniami producenta.

Wniosek: hipoteza, że każda wymiana bezwarunkowo powoduje czyszczenie, nie jest poparta tymi obserwacjami. Nie ma jednak podstaw do zagwarantowania zerowego odpadu czy braku innych skutków przy ponownym włożeniu używanego PFI-1000, zwłaszcza we własnym egzemplarzu. W E4 nadal preferujemy pomiary przy normalnej wymianie, z rejestracją mocy i czasu; ewentualne dodatkowe eksperymenty niezatwierdzone. Nie traktować obserwacji z innego firmware jako gwarancji.

## Źródła

- Canon PRO-1000, specyfikacja: https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/PL/BG/bg-076.html
- Canon PRO-1000, wymiana atramentu: https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/BG/bg-038.html
- Canon PRO-1000, odłączanie przewodu: https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/BG/Bg-Sm_Page5.html
- Shelly, dokumentacja produktu: https://www.shelly.com/blogs/documentation/shelly-plug-pm-gen3
- Shelly, porównanie i FAQ (brak przekaźnika): https://www.shelly.com/pl/pages/shelly-smart-plugs
- Shelly PM1 RPC: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/PM1/
