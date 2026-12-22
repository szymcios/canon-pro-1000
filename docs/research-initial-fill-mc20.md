# Pierwsze napełnienie PRO-1000 i pojemność MC-20 — 2026-12-22

## Wnioski

1. **Pierwsza konfiguracja nie jest równoznaczna z utratą całego atramentu pobranego z wkładów.** Znaczna część pozostaje w przewodach, zbiornikach wewnętrznych i głowicy. Według Canon pierwsze napełnienie zajmuje około 50% dostępnej pojemności kasety konserwacyjnej.
2. **Procenty markerów nie są skalibrowanym pomiarem objętości.** Niezależny pomiar wykazał około 55% pierwotnej masy atramentu w zbiornikach po konfiguracji, podczas gdy LCD pokazywał około 40%. Nie wolno przenosić tej różnicy na inne wskazania jako stałej korekty.
3. Nie znaleziono oficjalnej nominalnej pojemności MC-20 w ml ani gramach. Wielokrotne pomiary użytkownika sugerują roboczo ok. 220 ml użytkowej pojemności, a inne pomiary masy zużytych kaset różnią się istotnie. Na potrzeby projektu parametr ten pozostaje niekalibrowany, nie stanowi limitu bezpieczeństwa.
4. Informacja o pierwszej kasetce MC i jej bieżącym stanie umożliwia niezależne, warunkowe sprawdzenie bilansu, ale skala procentowa MC nie jest zweryfikowana. Najbardziej wartościowy będzie pomiar podczas normalnej wymiany kasety. Nie wywoływać czyszczenia czy opróżniania układu, nie odłączać prądu, nie wyjmować kasety do testów.

## Dowody — źródła i wiarygodność

### Canon (producent)

[Instrukcja PRO-1000 – Ink](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/BG/bg-037.html): początkowa konfiguracja zużywa część atramentu i mniej pozostaje na wydruki. Do MC-20 jest odprowadzany atrament podczas uruchomienia, co zużywa ok. 50% jej pojemności. MC otrzymuje także atrament z przygotowania do druku, usuwania pęcherzyków i czyszczenia. Nie znajduje się tu bezwzględna pojemność MC-20.
[Canon – karta techniczna PRO-1000](https://downloads.canon.com/nw/printer/products/printers-and-multifunction/pixma-pro-series/imageprograf-pro-1000/specifications/imagePROGRAF_PRO-1000_Setup_Sheet.pdf): wymienne zbiorniki PFI-1000 mają nominalnie 80 ml.
[Canon – produkt MC-20](https://www.canon.pl/store/canon-kaseta-konserwacyjna-canon-mc-20/0628C002/): potwierdza funkcję i zgodność, nie publikuje objętości.
[Canon – stan MC na LCD](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/BG/bg-048.html): zajęta przestrzeń jest szacowana; komunikat niemal pełnej kasety oznacza przygotowanie zamiennika.
[Canon – wymiana MC-20](https://ij.manual.canon/ij/webmanual/Manual/All/PRO-1000%20series/EN/BG/bg-047.html): normalna bezpieczna wymiana zgodnie z zaleceniami producenta.

### Zważone pierwsze uruchomienie – Chanmasa Studio, 2022

[Opis i zdjęcia pomiarów (japoński)](https://www.chanmasa-studio.com/canon_pro1000_1/), PRO-1000 firmware 3.020 (badany egzemplarz projektu: 3.010). Jedno urządzenie; gramatury przed/po są bardziej użyteczne niż interpretacja autora w ml.

| Miara | Wynik |
|---|---:|
| Ubytek masy 12 zbiorników podczas setupu | 456 g |
| Ubytek pojedynczego zbiornika | 36–40 g |
| Szacunek masy tuszu pozostającego w 12 zbiornikach | 554 g |
| MC-20 przed setupem | 275 g |
| MC-20 po setupie | 388 g |
| Przyrost masy MC-20 | 113 g |
| Różnica pomiędzy ubytkiem zbiorników i przyrostem MC (wnioskowana masa w układzie, nie bezpośrednio ważona) | 343 g |

Przybliżony początkowy zapas masy atramentu 1010 g według oszacowania autora (uwzględnia niezweryfikowaną masę pustych zbiorników 32 g), 554/1010 ≈ 54,9% w zbiornikach po konfiguracji; LCD wskazywał około 40% atramentu, a sterownik ok. 40% wolnej pojemności MC (czyli 60% wykorzystanej). Produkcja/firmware, gęstość, dokładność wagi, resztki i stan początkowy innego egzemplarza nie są tożsame z naszym. 456 g to nie 456 ml; nie utożsamiać przyrostu masy z całkowitym wprowadzonym płynem bez uwzględnienia zmian masy w czasie.

### Pozostałe źródła niezależne

- [Digital Camera World – recenzja](https://www.digitalcameraworld.com/reviews/canon-imageprograf-pro-1000): ok. 42 ml na wkład, 504 ml łącznie pobrane na setup; metodologia nie tak dobrze udokumentowana jak ważenie i nie rozdziela bezpośrednio odpadu i pozostałości w układzie.
- [Luminous Landscape – Maintenance Printing and waste (2019)](https://forum.luminous-landscape.com/index.php?topic=132498.0): uczestnik deklaruje średnio ok. 220 ml odprowadzonego atramentu na 8 wymienionych MC-20; metoda przeliczenia/warunki są nieznane. To przybliżona pojemność użytkowa, nie specyfikacja Canon.
- [Luminous Landscape – CO Usage (2017)](https://forum.luminous-landscape.com/index.php?topic=117644.20): przyrost pierwszej zużytej MC ok. 229 g, po 308 dniach eksploatacji.
- [Reddit – pomiary 2024](https://www.reddit.com/r/canon/comments/1dj6grj): nowa ok. 274 g, wymieniona 431 g (+157 g); inny użytkownik podał 552 g (+278 g względem 274 g) przy komunikacie uniemożliwiającym dalszą pracę. Nieznane warunki, tare drugiej kasety, odparowanie i rzeczywiste napełnienie.
- [B&H – pytania użytkowników](https://www.bhphotovideo.com/c/product/1192445-REG/canon_0628c002_mc_20_maintenance_cartridge.html/specs): szacunek 250 ml oparty na różnicy 250 g, przy przyjętej gęstości wody. Niska wiarygodność liczby ml.

**Wniosek z porównania:** orientacyjnie rząd wielkości to około 200–250 ml odpadu w cyklu eksploatacyjnym kasety według deklaracji użytkowników i kompatybilnego szacunku 113 g / 50% ≈ 226 g (g nie równa się ml!). Nie jest to potwierdzony zakres pojemności fizycznej. Istnieją obserwacje spoza niego, a masa zależy od parowania, sposobu wymiany, składu i sposobu szacowania zapełnienia. Nie przeliczać procentów na ml w automatycznych decyzjach.

## Alternatywny warunkowy bilans dla egzemplarza projektu

Właściciel nie wymieniał MC-20; bieżący stan raportowany w Remote UI i IPP: 80, ostrzeżenie o niemal pełnej kasecie; IPP marker-high-levels=80 jest progiem, nie kalibracją fizycznej pojemności. Start MC po konfiguracji wg Canon ok. 50% wykorzystania, pomiar zewnętrzny raportuje ok. 60% wykorzystania. Nie znamy wskazania z rzeczywistej konfiguracji naszego egzemplarza.

Dwa ilustrujące scenariusze przy założeniu 220 ml pojemności użytkowej oraz liniowej i porównywalnej skali procentowej:

| Wariant | Początkowa zajętość | Bieżące wskazanie | Przyrost wskazania | Hipotetyczny ekwiwalent |
|---|---:|---:|---:|---:|
| Canon | 50% | 80% | 30 pp | 66 ml |
| Zewnętrzny pomiar | 60% | 80% | 20 pp | 44 ml |

Przy cenie 235 PLN / 80 ml odpowiada to ok. 129–194 PLN, bez MC-20, ale nie jest zmierzoną stratą ani przedziałem ufności. Przy skali masowej 113 g po konfiguracji i założeniu liniowego powiązania 50–60% ze stanem 80% wychodzi nominalnie ok. 38–68 g dodatkowo zatrzymanej masy. Nie łączyć obu jednostek bez pomiaru gęstości. Odparowanie, zmienny zapas tuszu wewnętrznego, przyjęte progi, różne definicje miary i czas eksploatacji czynią porównanie tylko kontrolą rzędu wielkości. MC obejmuje również inne odpady niż automatyczne czyszczenie — nie klasyfikować całości jako możliwego do uniknięcia marnotrawstwa.

Wcześniejszy bilans z procentów zbiorników 157–253 ml niewyjaśnionego ubytku (461–743 zł) jest **wyłącznie ćwiczeniem rachunkowym**, nie bieżącą estymacją zużycia konserwacyjnego, niepewność znacznie większa niż założono. Pomiar 55% rzeczywistej masy przy wskazaniu ok. 40% wykazuje brak zweryfikowanej liniowości; MC daje inną skalę. Nie należy przenosić korzyści ani miesięcznych kosztów na przyszłość przed kalibracją.

## Weryfikacja fizyczna bez dodatkowych czynności serwisowych (E4)

- Przygotować nową oryginalną MC-20 i wagę z rozdzielczością 1 g lub lepszą. Nie instalować jej tylko dla testu. Zważyć nową kasetę przed normalną instalacją (bez opakowania, w stabilnej poziomej pozycji). Zapis: gramatura, data, model.
- Gdy pojawi się zwykła potrzeba wymiany, zanotować stan MC i markerów tuż przed wymianą, wymienić wg instrukcji Canona, zważyć wyjętą kasetę możliwie szybko i bez przechylania, użyć zabezpieczenia przed wyciekiem zgodnie z instrukcją (tarować opakowanie/worki, jeśli używane). Nie otwierać kasety; nie reużywać ani nie resetować.
- Dla obecnej pierwszej MC nie mamy jej własnej masy pustej; różnica względem nowej tego samego modelu jest przybliżeniem. Można zestawić z zewnętrznym 274–275 g (nie gwarantowana masa wszystkich egzemplarzy) oraz 113 g na setup (inny egzemplarz). Nie odjąć 113 g jako pewnej wartości ani interpretować masy zalegającej jako całkowitej historycznej masy wypompowanej (parowanie).
- Dla przyszłej MC zważonej przed instalacją obliczyć rzeczywisty przyrost masy po naturalnej wymianie; prowadzić osobne okresy obserwacji. Notować zużycie materiałów, daty i temperaturę/wilgotność.
- Przy normalnych wymianach PFI-1000 również można zważyć nowy i wyjęty egzemplarz tego samego koloru przed/po, bez wielokrotnego wyjmowania czy otwierania. Wartości w mg/g oraz raportowany poziom pomaga kalibrować dopiero seria danych. Nie zakładać kalibracji g→ml bez potwierdzenia gęstości.
- Niezależnie prowadzić rejestr energii i zadań, aby identyfikować kandydatów na czyszczenie. Nie odcinać zasilania; żadna zmiana konfiguracji ani czyszczenie nie jest częścią badania.

Wszystkie powyższe wyniki to badanie źródeł publicznych, nie fizyczny pomiar egzemplarza projektu. Utrzymać zasadę najpierw obserwacja, następnie optymalizacja.
