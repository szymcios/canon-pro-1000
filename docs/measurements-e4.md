# E4 — Rejestr pomiarów fizycznych Canon PRO-1000

**Cel:** jeden bieżący rejestr wagowych pomiarów atramentu PFI-1000 i kaset konserwacyjnych MC-20, służący do późniejszej kalibracji liczników drukarki i bilansu konserwacji. Dopisywać kolejne sesje chronologicznie, nie nadpisywać wyników historycznych.

## 1. Sesja bazowa E4-W001 — 2026-12-22/23

Źródło: pomiary właściciela, komplet przekazany 2026-12-23. PGY i PC zostały zmierzone i zapisane już 2026-12-22 ([pierwotny zapis](measurements-e4-2026-12-22-pgy-pc.md)); są częścią tego kompletu, nie osobnymi dodatkowymi pomiarami. Pozostałe wartości przekazano 2026-12-23; dokładna godzina ważenia niepodana. Firmware według ostatniej inwentaryzacji: 3.010. Dokładność i powtarzalność wagi, równoczesny odczyt IVEC oraz stan po wymianie MC-20 niepotwierdzone.

### Atrament PFI-1000 — wszystkie 12 kolorów

| Kolor | Nowy wkład [g] | Dotychczas używany wkład [g] | Różnica mas [g] |
|---|---:|---:|---:|
| PGY | 116,54 | 57,54 | 59,00 |
| PC | 114,48 | 57,18 | 57,30 |
| GY | 116,54 | 57,36 | 59,18 |
| PBK | 116,38 | 52,59 | 63,79 |
| C | 115,52 | 54,72 | 60,80 |
| CO | 115,25 | 55,25 | 60,00 |
| B | 116,46 | 55,79 | 60,67 |
| M | 116,46 | 60,15 | 56,31 |
| Y | 116,07 | 54,73 | 61,34 |
| PM | 116,07 | 57,66 | 58,41 |
| MBK | 117,43 | 54,94 | 62,49 |
| R | 116,62 | 57,09 | 59,53 |
| **Suma** | **1393,82** | **675,00** | **718,82** |
| Średnia na wkład | 116,15 | 56,25 | 59,90 |

Różnica = masa nowego egzemplarza – masa dotychczas używanego egzemplarza tego samego koloru. Jest to porównanie dwóch sztuk, a nie rzeczywisty pomiar tej samej sztuki przed i po zużyciu. Nie jest równoznaczna z ilością atramentu zużytego przez drukowanie ani przez konserwację. Ubytek może obejmować pierwsze napełnianie układu, atrament w układzie wewnętrznym, wydruki i konserwację; wpływ mają także różnice mas pustych obudów i fabrycznego napełnienia. Nie przeliczać g na ml bez kalibracji. Dla wcześniejszych dwóch pomiarów właściciel potwierdził porównywalne ważenie bez opakowań i osłon; sposób ważenia pozostałych wkładów warto doprecyzować.

### MC-20 — kaseta konserwacyjna

| Egzemplarz | Stan | Masa [g] |
|---|---|---:|
| Zamiennik MC-20 | Nowy | 242 |
| Oryginalny Canon MC-20 | Dotychczas używany | 450 |
| **Różnica mas** | Używany oryginał minus nowy zamiennik | **208** |

Właściciel: obie kasety wyglądają niemal identycznie, ale ich masa własna może się różnić. **208 g to różnica między różnymi egzemplarzami i producentami, a nie potwierdzona masa odpadu.** Nie znamy tary nowej oryginalnej MC-20 ani wpływu odparowania. Nie należy odejmować tej wartości od 718,82 g w celu wyliczenia ilości tuszu zużytego na wydruki. Nie potwierdzono, czy i kiedy zamiennik zainstalowano; brak oceny jego kompatybilności i bezpieczeństwa. Odczyt MC-20 = 80% pochodzi z wcześniejszej inwentaryzacji, nie z chwili ważenia.

### Wnioski robocze i następne pomiary

- Największa różnica mas wkładu: PBK 63,79 g; najmniejsza: M 56,31 g. Nie oznacza to automatycznie różnicy w zużyciu na konserwację.
- Zapis 12 kolorów stanowi punkt odniesienia do przyszłych pomiarów tych samych sztuk przy naturalnych wymianach; nowe sztuki są wzorcem masy konkretnego egzemplarza, nie pomiarem początkowym używanych wkładów.
- Przy normalnej wymianie zanotować masę wyjętej i wkładanej sztuki, czas, typ materiału, wskazanie panelu oraz (jeżeli dostępne, odczytowo) IVEC przed/po i stan MC-20. Nie wykonywać nadmiarowych wyjęć ani wymuszać czyszczenia.
- Gdy pojawi się nowa oryginalna MC-20, zważyć ją przed instalacją jako punkt porównawczy tej samej marki. Dla zamiennika 242 g może być indywidualnym punktem odniesienia, jeżeli to ta sama sztuka zostanie użyta i później zważona przy naturalnej wymianie.
- Brak danych zapisywać jako „brak”, nie jako zero. Obserwacje i hipotezy oddzielać od danych pomiarowych.

## 2. Kolejne sesje pomiarowe — dopisywać poniżej

### Szablon sesji

- ID: E4-W002, E4-W003, ...
- Data i godzina (Europe/Warsaw):
- Powód (normalna wymiana, pomiar nowej sztuki, inny):
- Firmware / stan drukarki:
- Waga (model, rozdzielczość, powtarzalność, opakowania/osłony):
- Ostatni wydruk / czas od wydruku:
- IVEC przed/po (surowe wartości wraz z czasem):
- Stan MC-20 przed/po (odczyt ze znacznikiem czasu):
- Zdarzenia Shelly / konserwacja (potwierdzona, podejrzewana, brak danych):

| Materiał / kolor | Typ (oryginał/zamiennik) | Lokalny identyfikator sztuki | Stan | Masa [g] | Wskazanie drukarki | Uwagi |
|---|---|---|---|---:|---|---|

W przypadku powtórnego ważenia tej samej sztuki zapisać odniesienie do jej poprzedniego pomiaru, różnicę mas i przedział czasowy. Nie zapisywać numerów seryjnych, adresów sieciowych ani danych prywatnych.

Powiązane: [plan E0–E1/E4](plan-e0-e1.md), [plan badań konserwacji](plan-cleaning-research.md), [stan sesji](SESSION-HANDOFF.md).
