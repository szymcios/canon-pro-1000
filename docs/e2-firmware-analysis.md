# E2 — offline analiza firmware Canon PRO-1000

Data: 2026-12-22<br>
Status: **analiza offline wykonana w bezpiecznym zakresie** — rozpoznano pakiet i metadane; brak podstaw do modyfikacji, instalacji lub nieoficjalnego dostępu sieciowego do wnętrza urządzenia.

Zakres bezpieczeństwa: wyłącznie publicznie udostępniony pakiet aktualizatora pobrany lokalnie poza repozytorium (`local-data/firmware/`, ignorowany przez Git). Nie uruchamiano plików `.exe`, nie podłączano drukarki, nie wysyłano firmware do urządzenia, nie modyfikowano plików ani zabezpieczeń, nie publikowano zastrzeżonych danych. Poniżej tylko metadane, skróty i struktura.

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
- W bezpiecznym zakresie E2 **nie podejmowano** dekodowania kluczy, inżynierii odwrotnej kodu aktualizatora w celu obejścia formatu ani modyfikacji payloadu. Nie znaleziono więc w pakiecie czytelnych parametrów konserwacji, częstotliwości czyszczenia, liczników ani ukrytych ustawień.
- Nie znaleziono też dowodu na nieudokumentowany interfejs sieciowy w tym pakiecie; aktualizator opisany jest jako narzędzie USB (`RomVUp`, `MpUsbMon`, komendy USB).

## 4. Porównanie opublikowanych wersji

- Oficjalna strona Canon wskazuje aktualizator Ver.2.5 → firmware **3.010**; badany egzemplarz ma już **3.010** (IPP/Remote UI), więc ten pakiet nie zmieniłby wersji.
- W publicznych dyskusjach użytkowników pojawiają się doniesienia o firmware **4.000** oferowanym przez panel drukarki / aktualizację sieciową, ale w materiale źródłowym nie znaleziono oficjalnych release notes dla 4.000 na stronach wsparcia Canona. Traktować jako niepotwierdzone; nie instalować i nie wywoływać aktualizacji.
- Pakiet jest przeznaczony na Windows (PE32); nie uruchamiano go na macOS ani w emulatorze.

## 5. Wynik go/no-go

- **GO (ograniczone):** pakiet jest legalnie dostępny i pozwala potwierdzić metadane firmware (model, wersja 3.010, skrót payloadu, struktura zasobów). To zamyka E2 jako analizę offline i dostarcza dowód porównawczy do wersji z IPP/Remote UI.
- **NO-GO:** brak podstaw do modyfikacji firmware, instalacji pakietu, uzyskania powłoki, obejścia uwierzytelnienia lub nieoficjalnego wejścia sieciowego w urządzenie. Nie ma też z tego pakietu czytelnych parametrów, które można by bezpiecznie wykorzystać do sterowania konserwacją.
- Kolejne kroki projektu pozostają przy jawnych interfejsach odczytowych (IPP/Remote UI, ograniczone tempo) oraz pomiarze energii po instalacji Shelly; E2 nie otwiera drogi do modyfikacji urządzenia.

## Źródła

- [Canon Australia — Printer Firmware Updater (Windows) for PRO-1000 Ver.2.5](https://canon.com.au/support/sims-content?cid=40F0CC2D12FD48298D2D1DE8527E080D&ctype=fa&pid=b4165744e9464cf58e73227b12bb58f0)
- [Canon USA — imagePROGRAF PRO-1000 support](https://www.usa.canon.com/support/p/imageprograf-pro-1000)
- [Canon Europe — PRO-1000 Firmware Update](https://canon-europe.com/pro/news/pro-1000-firmware-update)
- Dyskusje użytkowników o 4.000 (nieoficjalne, niepotwierdzone): [Canon Community](https://community.usa.canon.com/t5/Professional-Photo-Printers/imagePROGRAF-PRO-1000-Firmware-4-000-Where-find-release-notes/td-p/484674), [DPReview](https://www.dpreview.com/forums/threads/canon-pro-1000-firmware-4-000.4761574/)
