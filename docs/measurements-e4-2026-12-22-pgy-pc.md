# E4 — pierwsze ważenie PGY i PC (2026-12-22)

## Dane od właściciela

Dwa zainstalowane oryginalne zbiorniki zostały kolejno wyjęte, zważone i ponownie osadzone. W obu słyszalny płyn; po ponownym włożeniu właściciel nie zauważył żadnych czynności drukarki. Nie było pomiaru poboru mocy ani masy MC-20; brak obserwowanego zdarzenia nie jest dowodem braku odpadu, poboru do układu ani opóźnionego cyklu. MC-20 nie była wyjmowana; dostawa nowej oczekiwana 2026-12-23. Właściciel nie wymieniał wcześniej tuszy ani MC-20.

| Kolor | Nowy egzemplarz [g] | Używany egzemplarz [g] | Różnica mas [g] | Ostatnie wskazanie E1 (nie bezpośrednio podczas ważenia) |
|---|---:|---:|---:|---:|
| PGY | 116,54 | 57,54 | 59,00 | 10% |
| PC | 114,48 | 57,18 | 57,30 | 20% |
| Suma | 231,02 | 114,72 | 116,30 | — |

Do potwierdzenia: czy oba nowe zbiorniki były ważone bez opakowań (w tej samej konfiguracji co używane, w tym ewentualne osłony), dokładność/powtarzalność wagi, odczyt markerów po eksperymencie. Różnica mas egzemplarzy jest przybliżeniem ubytku zakładając porównywalną konstrukcję i masę napełnienia; nie jest bezpośrednim pomiarem tej samej sztuki przed/po.

## Szacunek poziomu fizycznego

Hipoteza masy obudowy 32 g z badania Chanmasa Studio, z wariantem wrażliwości 33–34 g (bez pomiaru własnej wytarowanej obudowy). Wzór: (masa używanej − tara)/(masa nowej − tara).

| Tara [g] | PGY: pozostała masa [g] | PGY: % masy początkowej | PC: pozostała masa [g] | PC: % masy początkowej |
|---:|---:|---:|---:|---:|
| 32 | 25,54 | 30,21 | 25,18 | 30,53 |
| 33 | 24,54 | 29,38 | 24,18 | 29,68 |
| 34 | 23,54 | 28,52 | 23,18 | 28,80 |

Oba szacunki są zbliżone (~29–31%), mimo różnych zgrubnych markerów E1. Nie dowodzi to, ile atramentu jest użytkowo dostępne ani że wskazanie błędne o stałą liczbę p.p. Zbiorniki wewnętrzne, zapas bezpieczeństwa, progi zaokrąglania, różnice egzemplarzy i inny czas pomiarów stanowią ograniczenia. Nie zastępować zabezpieczeń drukarki estymacją z masy.

## Bilans warunkowy po pierwszej konfiguracji

Źródło porównania: [Chanmasa Studio](https://www.chanmasa-studio.com/canon_pro1000_1/) (inny egzemplarz, firmware 3.020); PGY −38 g i PC −37 g podczas konfiguracji. Zakładając analogiczny setup, późniejszy ubytek PGY wyniósłby ok. 21 g, PC ok. 20,3 g, łącznie 41,3 g. Z repozytoryjnej historii E1 (47 zadań, w tym 10 anulowanych z zerową estymacją zużycia): PGY 1,640 ml, PC 0,849 ml, suma 2,489 ml. Nie odejmować ml bezpośrednio od g; to tylko porównanie rzędu wielkości. Brak własnego pomiaru początkowego, możliwość różnic w masie/grubości obudów, przeliczniku g/ml, zapasie wewnętrznym, kompletności logów oraz odpadzie. Nie ekstrapolować dwóch próbek na 12 kolorów ani podawać jako koszt faktycznego marnotrawstwa.

## Dalsze kroki

- Odczytać markery i MC/ostatnie zadania w trybie read-only w kolejnym zwykłym cyklu zbierania danych; zachować dokładny czas. Nie wymuszać wydruku lub czyszczenia.
- Po dostawie zważyć nową MC-20 bez opakowania, zanotować masę. Obecna MC będzie ważona przy naturalnej wymianie wg instrukcji; nie wymieniać tylko dla testu. Różnica wobec nowej daje przyrost zatrzymanego odpadu (nie całkowitą historyczną masę wypompowaną z uwagi na odparowanie i różnice obudów).
- Po instalacji zweryfikowanego miernika Shelly uchwycić pierwszą naturalną wymianę tuszu i korelację z mocą, stanem i MC. Nie ponawiać nadmiarowych wyjęć eksperymentalnych; Canon zaleca pozostawianie wkładów do następnej wymiany.
- Uzupełnić zapis o potwierdzenie sposobu ważenia i ewentualny rzeczywisty pomiar pustej obudowy w przyszłości; nie otwierać wkładów.

Powiązania: [audyt E0–E1](audit-e0-e1-2026-12-22.md), [inwentaryzacja E1](inventory-e1.md), [badanie setupu/MC-20](research-initial-fill-mc20.md), [protokół E3](research-e3-power-meter.md). Dane właściciela, nie pomiar realizowany bezpośrednio przez agenta.
