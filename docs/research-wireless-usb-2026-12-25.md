# Bezprzewodowy transport USB — rekonesans 2026-12-25

Kontekst: pytanie właściciela o zastąpienie przewodu USB łączem bezprzewodowym. README, plan badań i SESSION-HANDOFF wskazują, że zwykłe sieciowe odczyty nie udostępniają potwierdzonych liczników czyszczeń; transport USB jest potencjalnie przydatny do dalszych badań, nie rozwiązuje jednak szyfrowania protokołu ani ryzyka trybu serwisowego.

## Kandydaci
- VirtualHere USB Server na istniejącym hoście Linux/NAS (jeżeli fizycznie blisko drukarki) lub małym komputerze Wi-Fi, np. Raspberry Pi Zero 2 W z adapterem OTG w trybie hosta. Klient Windows/Linux/macOS 12+ (Apple Silicon). Generyczna wersja próbna serwera Linux udostępnia jedno urządzenie bez limitu czasu zgodnie z dokumentacją. Lokalny TCP 7575, bez potrzeby internetu; nie wystawiać na WAN. Źródła: https://www.virtualhere.com/usb_server_software oraz https://www.virtualhere.com/usb_client_software i https://www.virtualhere.com/ .
- Silex DS-700AC: sprzętowy serwer USB z Wi-Fi oraz SX Virtual Link; nie zakładać zgodności współczesnego macOS (FAQ producenta ostrzega o braku wsparcia po 10.14, Catalina beta). https://www.silextechnology.com/connectivity-solutions/usb-network-connectivity/ds-700ac ; https://www.silextechnology.com/support/box-resources/faq .
- Icron WiRanger: para sprzętowa, transparentny hub bez dodatkowego sterownika, stara generacja 802.11g/WEP — niezalecana. https://scanmagnetics.com/documents/manual_icron_WiRanger.pdf ; https://www.usproelectronics.com/product/icron-wiranger-wireless-usb-2-0-hub-96484/ (dostępność niepotwierdzona). Nowsza koncepcja Icron 60 GHz wymaga bezpośredniej widoczności i nie ma potwierdzonej oferty detalicznej: https://www.icron.com/assets/wireless-usb-2_0-extension.pdf .

## Wniosek i proponowana walidacja (nieuruchomiona)
1. Bez zakupów sprawdzić w normalnym trybie na bezpiecznym urządzeniu USB, czy VirtualHere na dostępnym hoście współpracuje z klientem na Macu lub Windows. Następnie, za zgodą właściciela, porównać normalny odczyt deskryptorów USB PRO-1000 przez przewód i tunel, bez drukowania i czyszczenia; kontrolować ewentualne wybudzenie.
2. Nie zakładać zgodności z trybem serwisowym, zmianą PID, kontrolnymi transferami vendorowymi lub narzędziem Windows. Nie uruchamiać narzędzia serwisowego, aktualizacji ani operacji EEPROM przez Wi-Fi na podstawie tego rekonesansu. Bezpośredni przewód pozostaje preferowany do wrażliwych operacji; bezprzewodowy most może przerwać sesję.
3. Nie zastępować działających odczytów IPP/IVEC/Remote UI bez dowodu dodatkowej wartości. USB/IP jest transportem, nie metodą pozyskania niedostępnych liczników. Do dalszej oceny dopiero po decyzji właściciela.

Nie dokonano zmian ustawień drukarki, testów sprzętowych ani zakupów. Zgodność specyficzna dla PRO-1000 niepotwierdzona.
