#!/usr/bin/env python3
"""
firmware_probe.py — read-only triage firmware payload'u (np. zasobu DATA000
z aktualizatora Canon RomVUp.exe) oraz skanowania bibliotek w plikach PE.

Cel: ustalić, czym jest payload (kompresja / szyfrowanie / kontener), zanim
zacznie się ręczna analiza w Ghidra. Wszystko tylko-do-odczytu, czysta
biblioteka standardowa Pythona 3.8+, bez sieci, bez zapisów poza raportem.

Użycie:
  # triage payloadu (entropia, stringi, sygnatury, XOR):
  python3 firmware_probe.py DATA000.bin --json raport.json

  # odciski kryptografii/kompresji w kodzie aktualizatora:
  python3 firmware_probe.py "Printer Update.exe" --scan-pe --json pe.json

Opcje:
  --block-size N   rozmiar bloku do mapy entropii (domyślnie 1 MiB)
  --min-string N   minimalna długość stringa (domyślnie 10)
  --max-strings N  ile stringów zapisać w raporcie (domyślnie 200)
  --json PLIK      zapisz pełny raport JSON do pliku
"""

import argparse
import bz2
import hashlib
import json
import lzma
import math
import re
import sys
import zlib
from collections import Counter

# ---------------------------------------------------------------- utils

# Shift-JIS: tylko kolejne pary dwubajtowe (wiodący 0x81-0x9F/0xE0-0xEF,
# końcowy 0x40-0xFC bez 0x7F) — ogranicza fałszywe trafienia na danych
# wysokiej entropii; dodatkowo filtr jakościowy KANA_KANJI w kodzie
SJIS_RUN = re.compile(rb"(?:[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]){6,}")
KANA_KANJI = (
    (0x3041, 0x30FF),  # hiragana / katakana
    (0x4E00, 0x9FFF),  # kanji
    (0xFF66, 0xFF9D),  # półszeroka katakana
)

KEYWORDS = [b"Canon", b"CANON", b"PRO-1000", b"cleaning", b"Cleaning",
            b"maintenance", b"Maintenance", b"ROMVUp", b"RomVUp", b"version",
            b"FIRMWARE", b"Firmware", b"DATA000", b"head", b"Head"]

# rozpoznane nagłówki formatów: nazwa -> (offset, magic)
MAGICS = [
    ("zip", b"PK\x03\x04"), ("zip-empty", b"PK\x05\x06"),
    ("gzip", b"\x1f\x8b\x08"), ("bzip2", b"BZh"),
    ("xz", b"\xfd7zXZ\x00"), ("7z", b"7z\xbc\xaf\x27\x1c"),
    ("rar4", b"Rar!\x1a\x07\x00"), ("rar5", b"Rar!\x1a\x07\x01\x00"),
    ("squashfs-hsqs", b"hsqs"), ("squashfs-sqsh", b"sqsh"),
    ("cramfs", b"\x45\x3d\xcd\x28"), ("jffs2", b"\x19\x85"),
    ("u-boot-legacy", b"\x27\x05\x19\x56"), ("uimage", b"\x27\x05\x19\x56"),
    ("dni", b"\x00\x01\x02\x03"), ("elf", b"\x7fELF"),
    ("mz", b"MZ"), ("dlob", b"\xd0\x0b\x0b\x0b"),
    ("bmp", b"BM"), ("png", b"\x89PNG"), ("jpeg", b"\xff\xd8\xff"),
    ("iso9660", b"CD001"), ("vhd", b"conectix"),
    ("tar-ustar", b"ustar"), ("lzw-gif", b"GIF8"),
]

# odciski kodu (PE/.text): nazwa -> bytes
CODE_SIGNATURES = {
    "AES S-box (szyfrowanie AES)": bytes.fromhex(
        "637c777bf26b6fc53001672bfed7ab76"),
    "AES odwr. S-box": bytes.fromhex(
        "52096ad53036a538bf40a39e81f3d7fb"),
    "SHA-256 K[0..3]": bytes.fromhex("428a2f98d728ae22713a5789"),
    "SHA-1 h0": bytes.fromhex("0123456789abcdeffedcba98"),
    "MD5/RIPEMD init": bytes.fromhex("0123456789abcdef"),
    "CRC32 poly (EDB88320)": bytes.fromhex("20 83 b8 ed".replace(" ", "")),
    "TEA/XTEA delta (9E3779B9)": bytes.fromhex("b979379e"),
    "TEA/XTEA delta BE": bytes.fromhex("9e3779b9"),
    "Blowfish P[0]": bytes.fromhex("243f6a8885a308d3"),
    "RC6/Salsa chacha 'expand 32-byte k'": b"expand 32-byte k",
    "DES PC1/permutacja (typowo tablica 0x0E...)": bytes.fromhex(
        "0e040d0105030602"),
    "gzip/zlib window+LZ77 init (deflate synth)": bytes.fromhex(
        "0203040506070809"),
}

# ---------------------------------------------------------------- obliczenia


def shannon(data: bytes) -> float:
    if not data:
        return 0.0
    counts = Counter(data)
    n = len(data)
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


def entropy_map(path: str, block: int):
    """(indeks, offset, entropia, top-bajt) per blok + lista regionów stałych."""
    blocks, flat_regions = [], []
    repeated = None  # (bajt, start)
    with open(path, "rb") as f:
        i, offset = 0, 0
        while True:
            chunk = f.read(block)
            if not chunk:
                break
            ent = shannon(chunk)
            top_byte, _top_cnt = Counter(chunk).most_common(1)[0]
            blocks.append({"i": i, "offset": offset, "entropy": round(ent, 3) + 0.0,
                           "top_byte": top_byte})
            # wykr. regionów powtarzającego się bajtu >= 64 KiB
            step = max(1, len(chunk) // 4096)
            sample = chunk[::step]
            if len(set(sample)) == 1:
                b = sample[0]
                if repeated is not None and repeated[0] == b and \
                        repeated[2] == i - 1:
                    repeated = (b, repeated[1], i, repeated[3] + 1)
                else:
                    if repeated is not None and repeated[2] - repeated[1] + 1 >= 1:
                        flat_regions.append(repeated)
                    repeated = (b, i, i, 1)
            i += 1
            offset += len(chunk)
        if repeated is not None:
            flat_regions.append(repeated)
    return blocks, flat_regions


def find_magics(path: str):
    """Mocne magics (>=3 B): offsety z całego pliku. Słabe (2 B): tylko zliczenia."""
    strong = [(n, m) for n, m in MAGICS if len(m) >= 3]
    weak = [(n, m) for n, m in MAGICS if len(m) < 3]
    hits, counts = [], {n: 0 for n, _ in weak}
    CH = 64 * 1024 * 1024
    overlap = 64
    with open(path, "rb") as f:
        pos, prev = 0, b""
        while True:
            chunk = f.read(CH)
            if not chunk:
                break
            buf = prev + chunk
            base = pos - len(prev)
            for name, magic in strong:
                start, found = 0, 0
                while found < 20:
                    off = buf.find(magic, start)
                    if off < 0:
                        break
                    hits.append({"format": name, "offset": base + off})
                    start = off + 1
                    found += 1
            for name, magic in weak:
                counts[name] += chunk.count(magic)
            prev = chunk[-overlap:]
            pos += len(chunk)
    for name, c in counts.items():
        if c:
            hits.append({"format": name, "count": c})
    return hits


def try_zlib_streams(path: str, limit=64):
    """Spróbuj rozpakować strumienie zlib/deflate na kandydujących offsetach."""
    results = []
    with open(path, "rb") as f:
        data = f.read(64 * 1024 * 1024)
    cands = []
    for off in range(len(data) - 2):
        if data[off] == 0x78:
            b1 = data[off + 1]
            if b1 in (0x01, 0x5E, 0x9C, 0xDA) and \
                    (data[off] * 256 + b1) % 31 == 0:
                cands.append(off)
    ok = 0
    for off in cands:
        if ok >= limit:
            break
        try:
            d = zlib.decompressobj()
            out = d.decompress(data[off:off + 4 * 1024 * 1024], 256 * 1024)
            if len(out) > 1024:
                results.append({"offset": off, "mode": "zlib",
                                "decoded_bytes": len(out),
                                "head_hex": out[:32].hex()})
                ok += 1
        except zlib.error:
            pass
    # surowy deflate (bez nagłówka zlib) — tylko próbkowanie co 4 KiB
    ok = 0
    for off in range(0, len(data) - 65536, 4096):
        if ok >= limit:
            break
        try:
            d = zlib.decompressobj(-15)
            out = d.decompress(data[off:off + 1024 * 1024], 64 * 1024)
            if len(out) > 8192:
                results.append({"offset": off, "mode": "raw-deflate",
                                "decoded_bytes": len(out),
                                "head_hex": out[:32].hex()})
                ok += 1
        except zlib.error:
            pass
    return results


def try_lzma_bz2(path: str):
    results = []
    with open(path, "rb") as f:
        data = f.read(64 * 1024 * 1024)
    for off in [i for i in range(len(data) - 13) if data[i:i + 6] == b"\xfd7zXZ\x00"][:20]:
        try:
            out = lzma.LZMADecompressor().decompress(
                data[off:off + 8 * 1024 * 1024], 128 * 1024)
            results.append({"format": "xz", "offset": off,
                            "decoded_bytes": len(out)})
        except lzma.LZMAError:
            pass
    for off in [i for i in range(len(data) - 10) if data[i:i + 3] == b"BZh"
                and data[i + 3:i + 4].isdigit()] [:20]:
        try:
            out = bz2.BZ2Decompressor().decompress(
                data[off:off + 8 * 1024 * 1024], 128 * 1024)
            results.append({"format": "bzip2", "offset": off,
                            "decoded_bytes": len(out)})
        except (bz2.OSError, ValueError):
            pass
    return results


def xor_scan(path: str, sample_size=64 * 1024):
    """Pojedynczy bajt XOR: szukaj keywordów i czytelności po XOR.
    Próbkujemy 3 regiony (start, 1/3, 2/3) i odrzucamy kandydatów, których
    „czytelność" pochodzi z jednolitego regionu (np. zer)."""
    samples = []
    with open(path, "rb") as f:
        f.seek(0, 2)
        total = f.tell()
        for frac in (0.0, 0.33, 0.66):
            f.seek(int(total * frac))
            samples.append(f.read(sample_size))
    sample = b"".join(samples)
    n = len(sample)
    if n == 0 or len(set(sample)) < 16:
        return []  # próbka zbyt jednolita — ocena XOR bez sensu
    hits = []
    for key in range(1, 256):
        x = bytes(b ^ key for b in sample)
        kw = [k.decode() for k in KEYWORDS if k in x]
        printable = sum(1 for b in x if 0x20 <= b <= 0x7e) / n
        top_ratio = Counter(x).most_common(1)[0][1] / n
        strong = bool(kw) and printable > 0.7
        weak = printable > 0.85 and top_ratio < 0.25
        if strong or weak:
            hits.append({"key": key, "key_hex": f"0x{key:02x}",
                         "printable_ratio": round(printable, 3),
                         "top_byte_ratio": round(top_ratio, 3),
                         "keywords": kw})
    return hits[:20]


def periodicity(path: str, periods=(16, 64, 256, 512, 4096), size=1024 * 1024):
    """Wskaźnik powtarzalności (ECB / RLE / rekordowość)."""
    with open(path, "rb") as f:
        data = f.read(size)
    out = []
    for p in periods:
        if len(data) <= 2 * p:
            continue
        match = sum(1 for i in range(len(data) - p)
                    if data[i] == data[i + p])
        out.append({"period": p, "match_ratio": round(
            match / (len(data) - p), 4)})
    return out


def extract_strings(path: str, min_len=10, max_strings=200):
    pat_ascii = re.compile(rb"[\x20-\x7e]{%d,}" % min_len)
    pat_utf16 = re.compile(rb"(?:[\x20-\x7e]\x00){%d,}" % min_len)
    scan_cap = 200000  # limit roboczy; po rankingu tniemy do max_strings
    ascii_s, utf16_s, sjis_s = [], [], []
    with open(path, "rb") as f:
        while True:
            chunk = f.read(8 * 1024 * 1024)
            if not chunk:
                break
            if len(ascii_s) < scan_cap:
                for m in pat_ascii.finditer(chunk):
                    s = m.group().decode("ascii", "ignore")
                    if len(s) >= min_len:
                        ascii_s.append(s)
                        if len(ascii_s) >= scan_cap:
                            break
            if len(utf16_s) < scan_cap:
                for m in pat_utf16.finditer(chunk):
                    s = m.group().decode("utf-16-le", "ignore")
                    if len(s) >= min_len:
                        utf16_s.append(s)
                        if len(utf16_s) >= scan_cap:
                            break
            if len(sjis_s) < scan_cap:
                for m in SJIS_RUN.finditer(chunk):
                    try:
                        s = m.group().decode("shift-jis")
                    except UnicodeDecodeError:
                        continue
                    jp = sum(1 for c in s
                             if any(a <= ord(c) <= b for a, b in KANA_KANJI))
                    if jp >= 3 and jp >= len(s) // 2:
                        sjis_s.append(s)
                        if len(sjis_s) >= scan_cap:
                            break
    # ranking: najpierw stringi ze słowami kluczowymi, potem najdłuższe
    def rank(seq):
        seq = sorted(set(seq), key=len, reverse=True)
        return sorted(seq,
                      key=lambda s: (0 if any(k.decode() in s for k in KEYWORDS)
                                     else 1, -len(s)))
    return {"ascii": rank(ascii_s)[:max_strings],
            "utf16le": rank(utf16_s)[:max_strings],
            "shift_jis": rank(sjis_s)[:max_strings]}


def scan_code_signatures(path: str):
    hits = []
    with open(path, "rb") as f:
        while True:
            chunk = f.read(16 * 1024 * 1024)
            if not chunk:
                break
            for name, sig in CODE_SIGNATURES.items():
                start = 0
                while True:
                    off = chunk.find(sig, start)
                    if off < 0:
                        break
                    hits.append({"signature": name,
                                 "offset": off, "hex": sig.hex()})
                    start = off + 1
    return hits


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="payload lub plik PE do przebadania")
    ap.add_argument("--scan-pe", action="store_true",
                    help="tryb: szukaj odcisków kryptografii/kompresji w kodzie")
    ap.add_argument("--block-size", type=int, default=1024 * 1024)
    ap.add_argument("--min-string", type=int, default=10)
    ap.add_argument("--max-strings", type=int, default=200)
    ap.add_argument("--json", metavar="PLIK", help="zapisz raport JSON")
    args = ap.parse_args()

    report = {"file": args.file, "mode": "scan-pe" if args.scan_pe else "payload"}

    h_md5, h_sha = hashlib.md5(), hashlib.sha256()
    size = 0
    with open(args.file, "rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h_md5.update(chunk)
            h_sha.update(chunk)
            size += len(chunk)
    report["size"] = size
    report["md5"] = h_md5.hexdigest()
    report["sha256"] = h_sha.hexdigest()

    if args.scan_pe:
        report["code_signatures"] = scan_code_signatures(args.file)
        print("=== ODCISKI KODU ===")
        if not report["code_signatures"]:
            print("  brak rozpoznanych odcisków (możliwy własny format Canona)")
        for h in report["code_signatures"]:
            print(f"  {h['offset']:>12}  {h['signature']}")

    else:
        blocks, flat = entropy_map(args.file, args.block_size)
        ents = [b["entropy"] for b in blocks]
        report["entropy"] = {
            "min": min(ents), "max": max(ents),
            "mean": round(sum(ents) / len(ents), 3),
            "block_size": args.block_size, "blocks": len(blocks)}
        report["flat_regions"] = [
            {"byte": f"0x{b:02x}", "start_block": s, "end_block": e}
            for b, s, e, _c in flat]
        report["magics"] = find_magics(args.file)
        report["zlib_like_streams"] = try_zlib_streams(args.file)
        report["xz_bzip2"] = try_lzma_bz2(args.file)
        report["xor_candidates"] = xor_scan(args.file)
        report["periodicity"] = periodicity(args.file)
        report["strings"] = extract_strings(args.file, args.min_string,
                                            args.max_strings)

        print(f"=== {args.file} ({size:,} B) ===")
        print(f"MD5 {report['md5']}\nSHA-256 {report['sha256']}")
        e = report["entropy"]
        print(f"\nENTROPIA: min {e['min']}  max {e['max']}  śr. {e['mean']}"
              f"  ({e['blocks']} bloków po {args.block_size // 1024} KiB)")
        lo = [b for b in blocks if b["entropy"] < 3.0]
        hi = [b for b in blocks if b["entropy"] > 7.9]
        print(f"  bloki niskoentropowe (<3.0): {len(lo)}"
              f"{': ' + ', '.join(str(b['i']) for b in lo[:10]) if lo else ''}")
        print(f"  bloki ~8.0 (>7.9, sugeruje szyfrowanie): {len(hi)}"
              f"{': ' + ', '.join(str(b['i']) for b in hi[:10]) if hi else ''}")
        if report["flat_regions"]:
            print("  regiony stałego bajtu:",
                  ", ".join(f"{r['byte']} od bloku {r['start_block']}"
                            for r in report["flat_regions"][:8]))
        print("\nSYGNATURY FORMATÓW:")
        if report["magics"]:
            for m in report["magics"][:15]:
                if "count" in m:
                    print(f"  {m['format']:>14}  x{m['count']} (słaba sygnatura — tylko zliczenie)")
                else:
                    print(f"  {m['format']:>14} @ {m['offset']:,}")
        else:
            print("  brak znanych nagłówków")
        if report["zlib_like_streams"]:
            print("\nSTRUMIENIE ZLIB/DEFLATE (rozpakowane pomyślnie):")
            for z in report["zlib_like_streams"][:10]:
                print(f"  {z['mode']} @ {z['offset']:,} -> {z['decoded_bytes']:,} B,"
                      f" head: {z['head_hex']}")
        if report["xz_bzip2"]:
            print("\nXZ/BZIP2:")
            for z in report["xz_bzip2"]:
                print(f"  {z['format']} @ {z['offset']:,} -> {z['decoded_bytes']:,} B")
        if report["xor_candidates"]:
            print("\nXOR (pojedynczy bajt) — kandydaci:")
            for x in report["xor_candidates"][:10]:
                print(f"  klucz {x['key_hex']} czytelność {x['printable_ratio']}"
                      f" {('kw: ' + ','.join(x['keywords'])) if x['keywords'] else ''}")
        print("\nOKRESOWOŚĆ (ECB/RLE/rekordy):")
        for p in report["periodicity"]:
            print(f"  okres {p['period']:>5}: zgodność {p['match_ratio']:.3f}")
        s = report["strings"]
        print(f"\nSTRINGI: ascii {len(s['ascii'])}, utf16 {len(s['utf16le'])},"
              f" shift-jis {len(s['shift_jis'])}")
        for label, arr in (("ASCII", s["ascii"]), ("UTF-16LE", s["utf16le"]),
                           ("Shift-JIS", s["shift_jis"])):
            for t in arr[:12]:
                print(f"  [{label}] {t[:90]}")
            if len(arr) > 12:
                print(f"  [{label}] ... (+{len(arr) - 12}, pełna lista w JSON)")

    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"\nRaport JSON: {args.json}")


if __name__ == "__main__":
    main()
