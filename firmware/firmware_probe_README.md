# firmware_probe.py — triage firmware payload'u Canon PRO-1000

Narzędzie diagnostyczne **tylko-do-odczytu** (czysta biblioteka standardowa
Pythona 3.8+, bez sieci, bez zapisów poza raportem JSON). Dwa tryby:

## 1. Triage payloadu (np. wyekstrahowany zasób DATA000)

```bash
python3 firmware_probe.py DATA000.bin --json raport.json
```

Robi: mapę entropii per blok, wykrywanie regionów stałych (zera/0xFF),
skan nagłówków znanych formatów (zip/gzip/xz/squashfs/elf/jffs2/...),
próby rozpakowania strumieni zlib/deflate/xz/bzip2 w pliku, test pojedynczego
bajtu XOR, pomiar okresowości (ECB/RLE/rekordy) i ekstrakcję stringów
(ASCII / UTF-16LE / **Shift-JIS** — firmware Canona często ma japońskie
teksty; ranking ze słowami kluczowymi: cleaning, maintenance, Canon...).

## 2. Odciski kodu w aktualizatorze (RomVUp.exe / Printer Update.exe)

```bash
python3 firmware_probe.py "Printer Update.exe" --scan-pe --json pe.json
```

Szuka w pliku stałych kryptograficznych i kompresyjnych: S-box AES,
stałe SHA-256/SHA-1/MD5, CRC32, delta TEA/XTEA, Blowfish, „expand 32-byte k"
i inne. Wynik podpowiada, **czego szukać w Ghidrze**.

## Jak czytać wynik (drzewo decyzyjne)

| Obserwacja | Wniosek | Następny krok |
|---|---|---|
| `zlib/deflate` rozpakowane | payload = strumień deflate | rozpakuj cały, analizuj zawartość |
| entropia śr. ~6.0–6.7 + bloki <3.0 | kontener: mix skompresowanych i surowych sekcji | mapa entropii wyznacza granice sekcji |
| bloki >7.9 + trafienie AES/TEA w `--scan-pe` | payload szyfrowany | Ghidra: szukaj klucza w kodzie aktualizatora |
| brak trafień kodowych, okresowość niska | własna kompresja (LZSS/RLE) | Ghidra: znajdź pętlę dekodującą zasób |
| okresowość wysoka przy okresie 16 | blokowy szyfr w trybie ECB | Ghidra + analiza klucza |
| stringi Shift-JIS | surowe dane/eksporty do odczytu | filtruj po słowach クリーニング (czyszczenie), メンテナンス (konserwacja) |

## Ekstrakcja DATA000 (przypomnienie)

```bash
# Printer Update.exe to PE; zasób BINARY/DATA000 wyciągnij np. w Ghidrze
# (Window > Resource) albo resourcehackerem; zweryfikuj:
python3 firmware_probe.py DATA000.bin   # MD5 powinno być
# 95003f95bb357584696b6e01eef5c9bd
```

Wszystko offline, na plikach lokalnie posiadanych; nic nie jest wysyłane
na urządzenie.
