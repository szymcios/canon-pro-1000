# E3 — lokalny prototyp kolektora i pomiaru energii (offline)

Data: 2026-12-22<br>
Status: **prototyp offline wykonany** — testy na danych symulowanych, odporność na błędy i utratę zasilania, wyłącznie odczyt; bez sieci, bez podłączonego miernika fizycznego i bez cyklicznego odpytywania (A5 nieuruchomione).

Dokument nadrzędny: [plan projektu](../README.md) · [plan E0–E1](plan-e0-e1.md) · [inwentaryzacja E1.1–E1.6](inventory-e1.md).

## Zakres i pliki

- `scripts/collector.py` — deterministyczny prototyp kolektora (Python 3, biblioteka standardowa + stałe/redakcja z `scripts/read_printer.py`). Brak klienta sieciowego, brak opcji `--host`, brak setterów, zadań druku, czyszczenia i zmian konfiguracji.
- `tests/test_collector.py` — 13 testów E3: normalizacja, redakcja, energia, idempotencja, konflikt danych, odzysk po niepełnym zapisie, uszkodzona linia, atomowość podsumowania, CLI i kontrola braku importów sieciowych.
- `tests/fixtures/e3_simulated.json` — syntetyczna, zanonimizowana migawka wejściowa (bez danych prywatnych).
- Katalog danych domyślny: `local-data/collector/` (poza repozytorium, wpisany w `.gitignore`).

## Wejście symulowane (schema_version 1)

```json
{
  "schema_version": 1,
  "run_id": "sim-2026-12-22T15-30-00Z",
  "captured_at": "2026-12-22T15:30:00Z",
  "printer": {
    "ipp": {"status_code": "successful-ok", "attributes": {}},
    "remote_ui": {"system": {}, "status": {}, "job_history": {"jobs": []}},
    "jobs": []
  },
  "energy": {
    "source": "simulated",
    "samples": [
      {"timestamp": "2026-12-22T15:30:00Z", "power_w": 1.1}
    ]
  }
}
```

- `printer` jest opcjonalny i może zawierać sekcje zgodne z kształtem wyniku `scripts/read_printer.py` (`ipp`, `remote_ui` z `job_history.jobs`); dodatkowo akceptuje `printer.jobs`.
- `energy` jest opcjonalne; obsługiwane są też skróty `energy_samples` i `energy_source`. To symulacja danych przyszłego miernika, nie odczyt sprzętu.
- Brak danych jest zapisywany jako `null`, nie zero. Wartości liczbowe nieliczbowe trafiają jako `null` z ostrzeżeniem.
- Znane klucze wrażliwe XML/IPP (`SERIAL_NUM`, `MAC_ADD*`, `SSID`, `IPV4_*`, `USER`, `DOC`, `printer-uri-supported`, `printer-device-id` i in.) są redagowane; `DOC`/`USER` nie trafiają do znormalizowanych zadań.

## Model zdarzeń i magazyn

- Zdarzenia: `printer_snapshot` i `energy_window`. Każde ma `schema_version`, `event_id`, `event_type`, `timestamp_utc`, `run_id`, listę ostrzeżeń (do 50 zapisanych + licznik) i `data`.
- `event_id` jest deterministyczny: skrót SHA-256 z `schema_version|run_id|event_type`. Ponowne uruchomienie tego samego `run_id` jest idempotentne (duplikaty pomijane). Ten sam `event_id` z inną treścią kończy się błędem konfliktu bez dopisywania danych.
- Log `events.jsonl` jest append-only, otwierany z uprawnieniami `0600` przy tworzeniu, z `fsync` po partii i po katalogu.
- Podsumowanie `summary.json` jest zapisywane atomowo: plik tymczasowy w tym samym katalogu, `fsync`, `os.replace`, `fsync` katalogu; przy błędzie stary plik zostaje nietknięty, a pliki tymczasowe są sprzątane. Podsumowanie można odtworzyć z samego logu.
- Brak zewnętrznej bazy, chmury i zależności od LLM.

## Odporność na błędy i utratę zasilania

- **Urwana końcowa linia po utracie zasilania:** `recover_log` najpierw waliduje wszystkie kompletne linie, następnie obcina wyłącznie niepełny końcowy fragment bez znaku nowej linii i raportuje liczbę usuniętych bajtów. Ponowne uruchomienie dopisuje brakujące zdarzenia (test: `test_power_loss_truncated_tail_is_recovered_and_rerun_completes`).
- **Uszkodzona kompletna linia:** kolektor kończy się błędem i nie modyfikuje pliku (fail-closed; test: `test_corrupt_complete_line_fails_closed_without_modifying_file`).
- **Awaria zapisu podsumowania:** stary `summary.json` pozostaje nienaruszony, pliki tymczasowe są usuwane (test: `test_atomic_summary_preserves_old_file_on_failure_and_cleans_temp`).
- **Błędy wejścia:** niepoprawny JSON, zła wersja schematu, brak strefy w czasie, brak sekcji danych — czytelny błąd i kod wyjścia 1 bez zapisu.
- **Błędy sekcji:** złe kształty sekcji lub pojedyncze błędne wiersze zadań/próbek energii są pomijane z ostrzeżeniami; brakujące pola nie zmieniają się w zero.

## Energia (symulacja)

- Walidacja: znacznik czasu ISO z strefą, `power_w` skończone i >= 0; ujemne, brakujące i nieliczbowe próbki są pomijane z ostrzeżeniem.
- Porządkowanie: próbki sortowane rosnąco; duplikaty znacznika czasu są pomijane (zachowywana pierwsza próbka); licznik duplikatów i informacja o kolejności w podsumowaniu.
- Całkowanie: metoda trapezów dla kolejnych próbek; przerwa większa niż `--max-energy-gap-s` (domyślnie 300 s) nie jest całkowana i trafia do listy `gaps`.
- Wynik: `energy_wh`/`energy_kwh`, min/max/średnia moc, czas trwania, liczba próbek pominiętych/duplikatów i luki.

## CLI

```sh
# walidacja i podsumowanie bez zapisu
python3 scripts/collector.py --input tests/fixtures/e3_simulated.json --dry-run

# zapis do lokalnego katalogu poza repo
python3 scripts/collector.py --input tests/fixtures/e3_simulated.json --data-dir local-data/collector

# własny próg luki energii (sekundy)
python3 scripts/collector.py --input tests/fixtures/e3_simulated.json --max-energy-gap-s 60 --dry-run
```

Wynik smoke-testu na fiksturze: `Tryb: dry-run`, 2 przygotowane zdarzenia, snapshot `idle`/`3.010`/2 zadania, próbki energii 3, `energia_Wh = 0.003333333`. Test CLI zapisu i powtórnego uruchomienia: 2 zdarzenia, drugi przebieg `duplikaty=2`, log nadal ma 2 linie.

## Dowody testowe

- `python3 -m unittest discover -s tests -v` → **21 testów OK** (13 E3 + 8 istniejących `read_printer`).
- Smoke-test offline na rzeczywistym kształcie lokalnego odczytu `read_printer` (opakowanym w schemat E3, bez sieci): 1 zdarzenie snapshot, stan `idle`, firmware `3.010`, 47 zadań, 0 ostrzeżeń; w zserializowanych zdarzeniach 0 adresów prywatnych, 0 MAC i brak danych `SECRET` (redakcja działa).
- Statyczny test AST potwierdza brak importów sieciowych/procesowych w `collector.py` (`socket`, `urllib`, `http`, `subprocess`, `ssl`, `requests`, `ftplib`, `telnetlib`).

## Ograniczenia i czego E3 nie obejmuje

- Prototyp nie wykonuje żadnych zapytań sieciowych; rzeczywisty odczyt nadal realizuje `scripts/read_printer.py`. Podłączenie adaptera live do kolektora i decyzja o cyklicznym uruchomieniu (A5) są osobne — E1.5 wykonane, ale A5 nieuruchomione: wymaga decyzji właściciela (A7–A9 wykonane).
- Miernik Shelly Plug PM Gen3 został zakupiony (2026-12-22), podłączony do sieci i zweryfikowany lokalnym odczytem read-only PM1 (2026-12-25), ale nie jest jeszcze zintegrowany z prototypem; pomiar energii w E3 jest wyłącznie na danych symulowanych. Wymogi i protokół weryfikacji: [badanie miernika](research-e3-power-meter.md), [plan §10.11](plan-cleaning-research.md) oraz E1.5 w inwentaryzacji.
- Przechowywanie to lokalny JSONL + JSON; brak retencji, rotacji i szyfrowania — do ustalenia przed E4. Uprawnienia `0600` dotyczą nowo tworzonego logu; katalog zależy od systemu.
- Brak klasyfikacji czyszczeń i brak automatycznego generowania rekomendacji wydruków — to E5/E7, nie E3.
- Brak testu na fizycznym braku zasilania urządzenia; symulowano uszkodzenie pliku i awarię zapisu podsumowania.

## Następny krok

E3 w zakresie prototypu offline jest zamknięte; E1.5 wykonane przez obserwację pojedynczego zapytania. Następne kroki: E2 offline (analiza publicznego firmware) oraz E0.4/E0.6; Shelly Plug PM Gen3 — lokalny odczyt PM1 zweryfikowany 2026-12-25 (wyłącznie monitorowanie, bez sterowania przekaźnikiem), do wykonania review adaptera, Faza 0 i przygotowanie E4 (baseline 14–30 dni) bez wymuszania zdarzeń na drukarce.
