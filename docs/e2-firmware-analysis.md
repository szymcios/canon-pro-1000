# E2 — offline analiza firmware Canon PRO-1000

Data: 2026-12-22<br>
Status: **metadane pakietu rozpoznane — analiza offline kontynuowana**. Dekodowanie payloadu `DATA000` jest otwartym, jawnie zaplanowanym zadaniem E2 (analiza statyczna plików lokalnie posiadanych). Poza zakresem pozostaje wyłącznie flashowanie zmodyfikowanego firmware'u na urządzenie bez wyraźnej decyzji właściciela.

Zakres: publicznie udostępniony pakiet aktualizatora pobrany lokalnie poza repozytorium (`local-data/firmware/`, ignorowany przez Git). Analiza statyczna plików z pakietu (metadane, struktura, dekodowanie payloadu) jest w zakresie projektu — to pliki na naszym dysku, legalnie posiadane, na potrzeby własnego urządzenia. Dotychczas nie uruchamiano plików `.exe` (jeśli kiedykolwiek byłoby potrzebne, wyłącznie w odizolowanej maszynie testowej), nie podłączano drukarki, nie wysyłano firmware do urządzenia i nie publikowano zastrzeżonych danych.

## 1. Źródło publiczne

- Strona: Canon Australia — SIMS Content Page, **Printer Firmware Updater (Windows) for the imagePROGRAF PRO-1000 Ver.2.5**, Content Id `0400252101`.
- Adres strony: <https://canon.com.au/support/sims-content?cid=40F0CC2D12FD48298D2D1DE8527E080D&ctype=fa&pid=b4165744e9464cf58e73227b12bb58f0>
- Plik: `fuu_-win-pro_1000-2_5-ea7.exe`, rozmiar **117 107 584 B**, pobrany 2026-12-22; SHA-256: `aa70f7e8f72ab64c6ed4d22ca81a87594307184981484d8c62ae70d86b386b82`.
- Opis producenta: aktualizator podnosi firmware do **wersji 3.010**; wymaga komputera i kabla USB; nie jest potrzebny, jeżeli firmware jest już w wersji 2.070 lub nowszej.
- Historia aktualizatora z tej strony: Ver.2.5 — dodano Windows 11 i nowe funkcje; Ver.2.4 — zmiana nazwy tacy z tyłu; Ver.2.2 — optymalizacja specyfikacji tuszu Chroma Optimizer w automatycznej konserwacji; Ver.2.1 — poprawka kalibracji z oprogramowania; Ver.2.0 — menu „Head Replacement” i poprawki; Ver.1.0 — poprawki konfiguracji i formuły kosztów w Accounting Manager.

## 2. Struktura pakietu (offline)

- Zewnętrzny plik: PE32 GUI (WinZip Self-Extractor), archiwum ZIP z **66 wpisami**: foldery `How To` w wielu językach (HTML/CSS/GIF) oraz `fuu_-win-pro_1000-2_5-ea7/Printer Update.exe`.
- `Printer Update.exe`: PE32 (x86), rozmiar **292 104 192 B**, SHA-256 `369e3356bbddcb45e1cc3fa538656eb1a6cd774da14a542c4c9d85e1eb3ea88a`; sekcje `.text`, `.rdata`, `.data`, `.rsrc` (~290 MB), `.reloc`; brak danych poza sekcjami (overlay = 0).
- Metadane wersji pliku wewnętrznego (`VS_VERSION_INFO`): `CompanyName = CANON INC.`, `FileDescription = RomVUp`, `FileVersion/ProductVersion = 1.8.2.1`, `InternalName = ROMVUp`, `OriginalFilename = RomVUp.exe`, `LegalCopyright = Copyright CANON INC. 2003-2016.`
- Zasoby niestandardowe w `.rsrc` (typ `BINARY`):

| Zasób | Rozmiar | Wartość / uwagi |
|---|---:|---|
| `DATA000` | 290 319 204 B | główny payload firmware; SHA-256 `4a918e0ab4fccb750aedf0b0feec1cdd5ac391d6cf5768bc42244c4c4fc0c9cb`; MD5 `95003f95bb357584696b6e01eef5c9bd` |
| `MD5000` | 16 B | **równy MD5(`DATA000`)** — `95003f95bb357584696b6e01eef5c9bd` |
| `DLMDL` | 15 B | `PRO-1000 series` |
| `MDL` | 15 B | `PRO-1000 series` |
| `VER000` | 5 B | `3.010` |
| `MODE` | 4 B | `00 00 00 00` |
| `UPTIME` | 4 B | `58 02 00 00` (little-endian 0x258 = 600; znaczenie niepotwierdzone) |
| `COPYRIGHT` | 31 B | `Copyright CANON INC. 2003-2016.` |

- Instrukcja `How To/English/fut_upgrade.html` potwierdza przebieg przez **USB**: aktualizator łączy się z drukarką przewodem USB, pokazuje bieżącą i dostępną wersję, a po zakończeniu drukarka wyłącza się automatycznie; nie wolno odłączać zasilania ani kabla w trakcie. Nie wykonywano żadnego z tych kroków.

## 3. Czego nie udało się bezpiecznie odczytać z payloadu

- `DATA000` nie zawiera czytelnych stringów ASCII ≥12 znaków (0 trafień), nie ma sygnatur typowych archiwów/kompresji (`PK`, gzip, bzip2, xz, 7z, RAR, zlib) ani rozpoznawalnych nagłówków tekstowych.
- Entropia próbek 4 KiB jest w przybliżeniu 6,0–6,7 (nie jest to czysty tekst ani typowy maksymalnie skompresowany strumień); struktura wygląda na własny, zakodowany lub skompresowany format producenta.
- Dotychczasowe kroki nie objęły dekodowania formatu `DATA000` — to **następne zadanie E2**, nie przekroczenie zakresu. Aktualizator `RomVUp.exe` musi sam umieć rozpakować `DATA000` przed flashowaniem, więc logika dekodowania istnieje w kodzie aktualizatora i można ją odtworzyć analizą statyczną (disassembly, śledzenie odczytu zasobu `DATA000`, identyfikacja użytej biblioteki kompresji/szyfrowania). Analizujemy plik legalnie posiadany; żaden fragment payloadu nie jest wysyłany na urządzenie.
- Nie znaleziono też dowodu na nieudokumentowany interfejs sieciowy w tym pakiecie; aktualizator opisany jest jako narzędzie USB (`RomVUp`, `MpUsbMon`, komendy USB).

## 4. Porównanie opublikowanych wersji

- Oficjalna strona Canon wskazuje aktualizator Ver.2.5 → firmware **3.010**; badany egzemplarz ma już **3.010** (IPP/Remote UI), więc ten pakiet nie zmieniłby wersji.
- W publicznych dyskusjach użytkowników pojawiają się doniesienia o firmware **4.000** oferowanym przez panel drukarki / aktualizację sieciową, ale w materiale źródłowym nie znaleziono oficjalnych release notes dla 4.000 na stronach wsparcia Canona. Traktować jako niepotwierdzone; nie instalować i nie wywoływać aktualizacji.
- Pakiet jest przeznaczony na Windows (PE32); nie uruchamiano go na macOS ani w emulatorze.

## 5. Wynik go/no-go

- **GO — dalsza analiza offline:** pakiet jest legalnie posiadany, metadane potwierdzone (model, wersja 3.010, skrót payloadu, struktura zasobów). Następne kroki E2: mapa entropii `DATA000` (które regiony są skompresowane, a które surowe), analiza statyczna `RomVUp.exe` (śledzenie odczytu zasobu `DATA000` i wywołań dekompresji), odtworzenie formatu payloadu i poszukiwanie w nim liczników, parametrów konserwacji i ustawień.
- **STOP — wyłącznie operacje na urządzeniu:** nie flashujemy zmodyfikowanego firmware'u na drukarkę i nie uruchamiamy aktualizatora na sprzęcie produkcyjnym bez wyraźnej decyzji właściciela (realne ryzyko trwałego uszkodzenia). Ten stop dotyczy tylko urządzenia — nie ogranicza analizy plików na dysku.
- Kolejne kroki projektu: dekodowanie payloadu (offline) + jawne interfejsy odczytowe (IPP/Remote UI, ograniczone tempo) + pomiar energii po instalacji Shelly.

## 6. Plan następnej sesji — E2: analiza procesów czyszczenia

Data zapisania planu: 2026-12-22. Status: **do wykonania w kolejnej sesji**; poniższe kroki są wyłącznie analizą offline plików lokalnych, bez interakcji z drukarką.

### Ustalenia wejściowe (2026-12-22)

- `DATA000` ma 290 319 204 B = **4 B + 18 144 950 bloków po 16 B**.
- Po odcięciu pierwszych 4 B, w większości obszaru każda z 16 kolumn bloku ma prawie dokładnie **16 wartości** (>99,98% pokrycia) — to wskazuje na własne kodowanie/transpozycję producenta, nie na losowe szyfrowanie ani zwykłą kompresję; potencjalnie ok. 145 MB danych po 4 bitach na bajt.
- Anomalie/regiony o innej strukturze: okolice **~8,7–9,0 MB** oraz **~141,95 MB** — kandydaci na nagłówki, tabele lub osobne sekcje.
- `Printer Update.exe` ładuje zasoby `DATA%03d` (do 10 slotów; w pakiecie tylko `DATA000`) i sprawdza ich 16-bajtowe skróty. Nie ustalono jeszcze, czy aktualizator transformuje `DATA000` przed wysłaniem przez USB, czy wysyła surowe dane.
- W importach brak zewnętrznej biblioteki kompresji/szyfrowania poza funkcjami MD5; ewentualna logika formatu jest własna.
- Dostępne lokalnie narzędzia: `objdump`, Python 3; brak Ghidry/radare2/capstone/binwalk.

### Zadania (w kolejności)

1. **Prześledzić ścieżkę `DATA000` w `Printer Update.exe`** (statycznie, `objdump`/Python):
   - znaleźć konsumentów tablicy wskaźników/rozmiarów zasobów `DATA%03d` (w kodzie m.in. okolice `0x402452`/`0x4025d4` i `0x4049f0`),
   - ustalić, czy dane są transformowane, dzielone czy wysyłane surowo przez USB,
   - **kryterium:** raport z adresami funkcji i wnioskiem: dekoder w aktualizatorze / w bootloaderze drukarki / brak transformacji.
2. **Jeśli dekoder jest w aktualizatorze:** odtworzyć algorytm na małej próbce i zdekodować `DATA000` offline do `local-data/firmware/` (poza Git). Zweryfikować strukturę i entropię wyniku; nie publikować zastrzeżonych danych.
3. **Analiza zdekodowanego obrazu pod kątem czyszczenia:** stringi i tabele związane z konserwacją (`cleaning`, `purge`, `agitation`, System Cleaning), progi czasowe, odniesienia do 12 kanałów kolorów, liczniki; porównanie z oficjalnymi pakietami innych wersji, jeśli legalnie dostępne.
4. **Statyczna analiza protokołu USB aktualizatora** pod kątem komend/statusów odczytowych dotyczących konserwacji — tylko odczyt kodu, bez podłączania drukarki i bez wysyłania czegokolwiek.
5. **Statyczna analiza zasobów Remote UI** pod kątem pól/getterów konserwacji (offline); ewentualne testy nowych odczytów wyłącznie read-only i po zgodzie właściciela.
6. **Walidacja obserwacyjna po instalacji Shelly (2026-12-23):** baseline E4 i korelacja E5 — sygnatury energii, markerów i MC-20 dla naturalnych zdarzeń; nie wywoływać czyszczeń ani wydruków.

### Ograniczenia i bezpieczeństwo

- Brak flashowania, modyfikacji firmware, uruchamiania aktualizatora na produkcyjnej drukarce, SNMP SET, zmiany ustawień i wymuszania czyszczeń.
- Pliki `.exe` uruchamiać wyłącznie w odizolowanej maszynie testowej, jeśli kiedykolwiek będzie to potrzebne i po decyzji właściciela; na razie analiza statyczna.
- Narzędzia dodatkowe (np. Ghidra/radare2/capstone/pefile) instalować tylko po zgodzie; na start wystarczą `objdump` i Python.
- Wyniki i zanonimizowane wnioski aktualizować w tym dokumencie i w [planie E0–E1](plan-e0-e1.md); surowe dane i obrazy zostają lokalnie poza Git.

### Rekomendowana kolejność

Najpierw zadanie 1 (szybko rozstrzyga wykonalność dekodowania offline). Równolegle, po instalacji miernika, rozpocząć baseline E4/E5 jako niezależne źródło dowodów behawioralnych. Plan nie zobowiązuje do uruchamiania żadnych akcji na drukarce.

## Źródła

- [Canon Australia — Printer Firmware Updater (Windows) for PRO-1000 Ver.2.5](https://canon.com.au/support/sims-content?cid=40F0CC2D12FD48298D2D1DE8527E080D&ctype=fa&pid=b4165744e9464cf58e73227b12bb58f0)
- [Canon USA — imagePROGRAF PRO-1000 support](https://www.usa.canon.com/support/p/imageprograf-pro-1000)
- [Canon Europe — PRO-1000 Firmware Update](https://canon-europe.com/pro/news/pro-1000-firmware-update)
- Dyskusje użytkowników o 4.000 (nieoficjalne, niepotwierdzone): [Canon Community](https://community.usa.canon.com/t5/Professional-Photo-Printers/imagePROGRAF-PRO-1000-Firmware-4-000-Where-find-release-notes/td-p/484674), [DPReview](https://www.dpreview.com/forums/threads/canon-pro-1000-firmware-4-000.4761574/)
